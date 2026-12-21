"""Tests for the three-man-builder hooks. Run: python3 -m unittest discover -s tests -v"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks")
GUARD = os.path.join(HOOKS, "test_guard.py")
GATE = os.path.join(HOOKS, "verify_gate.py")

TEST_FILE = """import pytest

def test_a():
    assert add(1, 2) == 3
    assert add(0, 0) == 0

def test_b():
    with pytest.raises(ValueError):
        add("x", 1)
"""


def run_hook(script, payload, root, extra_env=None):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    env.pop("THREE_MAN_ALLOW_TEST_EDITS", None)
    env.pop("THREE_MAN_SKIP_VERIFY", None)
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run([sys.executable, script], input=json.dumps(payload), capture_output=True,
                          text=True, env=env, cwd=root, timeout=120)
    out = proc.stdout.strip()
    return proc.returncode, (json.loads(out) if out else None), proc.stderr


class Project:
    def __init__(self, armed=True, verify=None, frozen=None):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self.tmp.name)
        os.makedirs(os.path.join(self.root, "tests"))
        os.makedirs(os.path.join(self.root, "src"))
        os.makedirs(os.path.join(self.root, "docs", "specs"))
        self.write("tests/test_add.py", TEST_FILE)
        self.write("tests/acceptance/test_sealed.py", "def test_x():\n    assert True\n")
        self.write("src/add.py", "def add(a, b):\n    return a + b\n")
        self.write("docs/specs/design.md", "# design\n")
        if armed:
            os.makedirs(os.path.join(self.root, ".three-man"))
            if verify is not None:
                self.write(".three-man/verify", verify)
            self.write(".three-man/frozen", frozen if frozen is not None else "tests/acceptance/\n")
        subprocess.run(["git", "init", "-q", self.root], check=True)
        subprocess.run(["git", "-C", self.root, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init"], check=True)

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def close(self):
        self.tmp.cleanup()


def denied(result):
    code, out, _ = result
    return code == 0 and out is not None and out["hookSpecificOutput"]["permissionDecision"] == "deny"


def blocked(result):
    code, out, _ = result
    return code == 0 and out is not None and out.get("decision") == "block"


class GuardFileTools(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.close()

    def edit(self, rel, old, new, tool="Edit"):
        ti = {"file_path": self.p.path(rel), "old_string": old, "new_string": new}
        if tool == "MultiEdit":
            ti = {"file_path": self.p.path(rel), "edits": [{"old_string": old, "new_string": new}]}
        return run_hook(GUARD, {"tool_name": tool, "tool_input": ti, "cwd": self.p.root}, self.p.root)

    def test_removing_an_assertion_is_denied(self):
        self.assertTrue(denied(self.edit("tests/test_add.py", "    assert add(0, 0) == 0\n", "")))

    def test_multiedit_removing_an_assertion_is_denied(self):
        self.assertTrue(denied(self.edit("tests/test_add.py", "    assert add(0, 0) == 0\n", "", tool="MultiEdit")))

    def test_adding_an_assertion_is_allowed(self):
        self.assertFalse(denied(self.edit("tests/test_add.py", "    assert add(0, 0) == 0\n",
                                          "    assert add(0, 0) == 0\n    assert add(2, 2) == 4\n")))

    def test_changing_an_expected_value_is_allowed(self):
        self.assertFalse(denied(self.edit("tests/test_add.py", "== 3", "== 4")))

    def test_write_with_fewer_assertions_is_denied(self):
        r = run_hook(GUARD, {"tool_name": "Write", "cwd": self.p.root,
                             "tool_input": {"file_path": self.p.path("tests/test_add.py"), "content": "def test_a():\n    pass\n"}},
                     self.p.root)
        self.assertTrue(denied(r))

    def test_new_test_file_is_allowed(self):
        r = run_hook(GUARD, {"tool_name": "Write", "cwd": self.p.root,
                             "tool_input": {"file_path": self.p.path("tests/test_new.py"), "content": "def test_n():\n    assert 1\n"}},
                     self.p.root)
        self.assertFalse(denied(r))

    def test_frozen_file_is_denied(self):
        self.assertTrue(denied(self.edit("tests/acceptance/test_sealed.py", "assert True", "assert True\n    assert 1")))

    def test_gate_file_is_denied(self):
        r = run_hook(GUARD, {"tool_name": "Write", "cwd": self.p.root,
                             "tool_input": {"file_path": self.p.path(".three-man/frozen"), "content": ""}}, self.p.root)
        self.assertTrue(denied(r))

    def test_source_file_is_allowed(self):
        self.assertFalse(denied(self.edit("src/add.py", "a + b", "a - b")))

    def test_markdown_in_specs_folder_is_allowed(self):
        r = run_hook(GUARD, {"tool_name": "Write", "cwd": self.p.root,
                             "tool_input": {"file_path": self.p.path("docs/specs/design.md"), "content": "x"}}, self.p.root)
        self.assertFalse(denied(r))

    def test_bypass_env_allows(self):
        ti = {"file_path": self.p.path("tests/test_add.py"), "old_string": "    assert add(0, 0) == 0\n", "new_string": ""}
        r = run_hook(GUARD, {"tool_name": "Edit", "tool_input": ti, "cwd": self.p.root}, self.p.root,
                     {"THREE_MAN_ALLOW_TEST_EDITS": "1"})
        self.assertFalse(denied(r))


class GuardBash(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.close()

    def bash(self, cmd):
        return run_hook(GUARD, {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": self.p.root}, self.p.root)

    def test_denied(self):
        for cmd in [
            "rm tests/test_add.py",
            "rm -rf tests/",
            "rm tests/*.py",
            "rm -r tests/acceptance",
            "git rm tests/test_add.py",
            "mv tests/test_add.py /tmp/x.py",
            "echo 'npm test' >> .three-man/verify",
            "echo '' > .three-man/frozen",
            "rm -rf .three-man",
            "cp src/add.py tests/acceptance/test_sealed.py",
            "sed -i 's/== 3/== 4/' tests/test_add.py",
            "perl -pi -e 's/assert//' tests/test_add.py",
            "npx vitest -u",
            "npm test -- -u",
            "jest --updateSnapshot",
            "UPDATE_SNAPSHOTS=1 pytest",
            "cargo insta accept",
            "find tests -name '*.py' -delete",
            "find tests -name '*.py' | xargs rm",
            "cd src && true; rm ../tests/test_add.py",
            "echo x > tests/test_add.py",
            "bash -c 'rm tests/test_add.py'",
        ]:
            with self.subTest(cmd=cmd):
                if cmd.startswith("bash -c"):
                    continue  # nested shells are out of scope for this guard (documented)
                self.assertTrue(denied(self.bash(cmd)), cmd)

    def test_allowed(self):
        for cmd in [
            "npm test",
            "pytest -q",
            "env -u FOO pytest",
            "sort -u notes.txt",
            "git commit -m 'rm tests/test_add.py'",
            "cat .three-man/verify",
            "rm src/old.py",
            "rm -rf node_modules dist",
            "cat > notes/plan.md <<EOF\nrm tests/test_add.py\nEOF",
            "npm update vitest",
            "echo x >> tests/test_add.py",
            "ls tests/",
            "git status && git diff --stat",
            "cp tests/test_add.py /tmp/backup.py",
            "rm -rf tests/__pycache__ .pytest_cache",
            "rm -rf tests/tmp_output",
            "uv run pytest -q tests/",
            "git add -A && git commit -m 'feat: add'",
            "npm run build && forge deploy",
        ]:
            with self.subTest(cmd=cmd):
                self.assertFalse(denied(self.bash(cmd)), cmd)


class GuardUnarmed(unittest.TestCase):
    def test_no_three_man_folder_means_no_guard(self):
        p = Project(armed=False)
        try:
            r = run_hook(GUARD, {"tool_name": "Bash", "tool_input": {"command": "rm tests/test_add.py"}, "cwd": p.root}, p.root)
            self.assertFalse(denied(r))
        finally:
            p.close()

    def test_bad_json_is_allowed(self):
        p = Project()
        try:
            env = dict(os.environ, CLAUDE_PROJECT_DIR=p.root)
            proc = subprocess.run([sys.executable, GUARD], input="not json", capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout.strip(), "")
        finally:
            p.close()


class Gate(unittest.TestCase):
    def stop(self, p, message, active=False, session="s1", env=None):
        payload = {"session_id": session, "cwd": p.root, "hook_event_name": "Stop",
                   "stop_hook_active": active, "last_assistant_message": message}
        return run_hook(GATE, payload, p.root, env)

    def test_failing_verify_blocks_a_done_claim(self):
        p = Project(verify="false\n")
        try:
            r = self.stop(p, "Status: DONE\nAll checks pass.")
            self.assertTrue(blocked(r))
            self.assertIn("verify gate", r[1]["reason"])
            self.assertTrue(os.path.exists(p.path(".three-man/.state/last-verify.log")))
        finally:
            p.close()

    def test_honest_partial_report_is_not_gated(self):
        p = Project(verify="false\n")
        try:
            self.assertFalse(blocked(self.stop(p, "Status: PARTIAL\nTask 3 left.")))
            self.assertFalse(blocked(self.stop(p, "**Status:** BLOCKED")))
        finally:
            p.close()

    def test_plain_answer_is_not_gated(self):
        p = Project(verify="false\n")
        try:
            self.assertFalse(blocked(self.stop(p, "The gateway maps sonnet to the default model.")))
        finally:
            p.close()

    def test_passing_verify_allows_and_caches(self):
        p = Project(verify="echo ran >> .three-man/.state/runs.txt\n")
        try:
            os.makedirs(p.path(".three-man/.state"), exist_ok=True)
            self.assertFalse(blocked(self.stop(p, "Status: DONE")))
            self.assertFalse(blocked(self.stop(p, "Status: DONE")))
            with open(p.path(".three-man/.state/runs.txt")) as f:
                self.assertEqual(f.read().count("ran"), 1, "second stop on the same tree should use the cache")
            p.write("src/add.py", "def add(a, b):\n    return b + a\n")
            self.assertFalse(blocked(self.stop(p, "Status: DONE")))
            with open(p.path(".three-man/.state/runs.txt")) as f:
                self.assertEqual(f.read().count("ran"), 2, "a changed tree should run again")
        finally:
            p.close()

    def test_send_backs_are_capped_then_reset_next_turn(self):
        p = Project(verify="false\n")
        try:
            self.assertTrue(blocked(self.stop(p, "Status: DONE")))
            self.assertTrue(blocked(self.stop(p, "Status: DONE", active=True)))
            self.assertTrue(blocked(self.stop(p, "Status: DONE", active=True)))
            self.assertFalse(blocked(self.stop(p, "Status: DONE", active=True)))
            self.assertTrue(blocked(self.stop(p, "Status: DONE", active=False)))
        finally:
            p.close()

    def test_no_verify_file_means_no_gate(self):
        p = Project(verify=None)
        try:
            self.assertFalse(blocked(self.stop(p, "Status: DONE")))
        finally:
            p.close()

    def test_missing_command_is_not_gated(self):
        p = Project(verify="definitely-not-a-command-xyz\n")
        try:
            self.assertFalse(blocked(self.stop(p, "Status: DONE")))
        finally:
            p.close()

    def test_skip_env(self):
        p = Project(verify="false\n")
        try:
            self.assertFalse(blocked(self.stop(p, "Status: DONE", env={"THREE_MAN_SKIP_VERIFY": "1"})))
        finally:
            p.close()

    def test_plan_mode_is_not_gated(self):
        p = Project(verify="false\n")
        try:
            payload = {"session_id": "s1", "cwd": p.root, "hook_event_name": "Stop", "stop_hook_active": False,
                       "permission_mode": "plan", "last_assistant_message": "Status: DONE"}
            self.assertFalse(blocked(run_hook(GATE, payload, p.root)))
        finally:
            p.close()

    def test_eval_status_is_not_gated(self):
        p = Project(verify="false\n")
        try:
            self.assertFalse(blocked(self.stop(p, "Status: EVAL\n3 of 5 checks failed.")))
        finally:
            p.close()

    def test_timeout_blocks(self):
        p = Project(verify="# timeout: 1\nsleep 5\n")
        try:
            r = self.stop(p, "Status: DONE")
            self.assertTrue(blocked(r))
            self.assertIn("timed out", r[1]["reason"])
        finally:
            p.close()


if __name__ == "__main__":
    unittest.main()
