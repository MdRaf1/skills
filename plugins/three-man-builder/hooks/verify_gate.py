#!/usr/bin/env python3
"""three-man-builder verify gate (Stop hook).

Armed only in a project whose .three-man/verify names a command. When the builder ends a
turn that claims completion, the gate runs that command. If it fails, the turn is sent
back with the output, up to three times in a row; after that the stop is allowed and the
failure is logged, because a report that admits failure is better than an endless loop.

Not gated: turns whose report says Status: PARTIAL, BLOCKED, QUESTION, SPIKE or EVAL (they
admit the work isn't done, or aren't build work), turns that claim nothing, read-only
sessions in plan mode, and a working tree identical to the last one that passed.

Skip, set by the human when starting Claude Code: THREE_MAN_SKIP_VERIFY=1
Log of the last run: .three-man/.state/last-verify.log
Ideas adapted from joaoariedi/hefesto (MIT); see THIRD_PARTY_NOTICES.md.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib as g  # noqa: E402

MAX_BLOCKS = 3
DEFAULT_TIMEOUT = 600
MAX_TIMEOUT = 1500  # keep under the Stop hook's own timeout in hooks.json
TAIL_LINES = 40

NOT_DONE = re.compile(r"status\s*[:=]\s*[*_`]*\s*(partial|blocked|question|spike|eval)\b", re.I)
DONE = re.compile(r"status\s*[:=]\s*[*_`]*\s*done\b", re.I)
CLAIM = re.compile(
    r"\b(all (the )?(tests|checks) (now )?pass(ed|ing)?|tests? (are |now )?(passing|green)"
    r"|(task|tasks|work|implementation|feature|everything|it) (is |are )?(now )?(done|complete|completed|finished)"
    r"|ready for review|successfully implemented|implementation complete)\b",
    re.I,
)


def read_verify(root):
    path = os.path.join(root, g.GATE_DIR, "verify")
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln.rstrip("\n") for ln in f]
    except OSError:
        return None, DEFAULT_TIMEOUT
    cmd, timeout = None, DEFAULT_TIMEOUT
    for ln in lines:
        s = ln.strip()
        m = re.match(r"#\s*timeout\s*:\s*(\d+)", s, re.I)
        if m:
            timeout = min(int(m.group(1)), MAX_TIMEOUT)
            continue
        if s and not s.startswith("#") and cmd is None:
            cmd = s
    return cmd, timeout


def claims_done(message):
    if message is None:
        return True  # older Claude Code without last_assistant_message: gate to be safe
    if NOT_DONE.search(message):
        return False
    return bool(DONE.search(message) or CLAIM.search(message))


def state_dir(root):
    d = os.path.join(root, g.GATE_DIR, ".state")
    os.makedirs(d, exist_ok=True)
    gi = os.path.join(d, ".gitignore")
    if not os.path.exists(gi):
        with open(gi, "w") as f:
            f.write("*\n")
    return d


def tree_key(root):
    """Hash of the whole working tree (tracked and untracked, minus ignored files), or None."""
    def git(*args, env=None):
        return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True,
                              timeout=60, env=env, check=True).stdout.strip()
    try:
        gitdir = git("rev-parse", "--absolute-git-dir")
        with tempfile.TemporaryDirectory() as td:
            idx = os.path.join(td, "index")
            src = os.path.join(gitdir, "index")
            if os.path.exists(src):
                shutil.copy2(src, idx)
            env = dict(os.environ, GIT_INDEX_FILE=idx)
            git("add", "-A", "--", ".", env=env)
            return git("write-tree", env=env)
    except Exception:
        return None


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)


def write_log(sd, cmd, code, output, note):
    with open(os.path.join(sd, "last-verify.log"), "w", encoding="utf-8") as f:
        f.write(f"time: {time.strftime('%Y-%m-%d %H:%M:%S %z')}\n")
        f.write(f"command: {cmd}\nexit: {code}\nnote: {note}\n\n")
        f.write(output[-200_000:])


def block(reason):
    print(json.dumps({"decision": "block", "reason": reason}))
    sys.exit(0)


def main():
    payload = g.read_payload()
    if not payload or os.environ.get("THREE_MAN_SKIP_VERIFY") == "1":
        return
    if payload.get("permission_mode") == "plan":
        return  # a read-only session (critic seat, planning) claims nothing about the build
    root = g.find_root(payload)
    if not root:
        return
    cmd, timeout = read_verify(root)
    if not cmd:
        return
    if not claims_done(payload.get("last_assistant_message")):
        return

    sd = state_dir(root)
    session = payload.get("session_id") or "unknown"
    streaks = load_json(os.path.join(sd, "blocks.json"), {})
    if not payload.get("stop_hook_active"):
        streaks[session] = 0  # a new turn: the send-back count starts again
    key = tree_key(root)
    green = load_json(os.path.join(sd, "last-green.json"), {})
    if key and green.get("key") == key and green.get("cmd") == cmd:
        return

    try:
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True,
                              timeout=timeout, executable="/bin/bash")
        code, output = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        code, timed_out = None, True
        out = exc.stdout or b""
        output = out.decode("utf-8", "replace") if isinstance(out, bytes) else out

    if code == 127:
        write_log(sd, cmd, code, output, "verify command not found; gate skipped")
        print("three-man verify gate: the verify command could not run (exit 127); not gating.", file=sys.stderr)
        return

    if code == 0:
        if key:
            save_json(os.path.join(sd, "last-green.json"), {"key": key, "cmd": cmd})
        streaks.pop(session, None)
        save_json(os.path.join(sd, "blocks.json"), streaks)
        write_log(sd, cmd, code, output, "pass")
        return

    count = int(streaks.get(session, 0)) + 1
    streaks[session] = count
    save_json(os.path.join(sd, "blocks.json"), streaks)
    if count > MAX_BLOCKS:
        write_log(sd, cmd, code, output, f"UNVERIFIED STOP: failing after {MAX_BLOCKS} send-backs")
        return
    write_log(sd, cmd, code, output, f"fail, send-back {count} of {MAX_BLOCKS}")
    tail = "\n".join(output.strip().splitlines()[-TAIL_LINES:])
    what = f"timed out after {timeout}s" if timed_out else f"failed (exit {code})"
    block(
        f"three-man verify gate: you ended the turn as if the work is done, but `{cmd}` {what}.\n"
        f"Last lines of its output:\n{tail}\n\n"
        "Fix the cause and run it again. Don't weaken, skip or delete tests. If you can't fix it now, "
        "end with a report whose Status is PARTIAL or BLOCKED and paste this output into it. "
        "Full log: .three-man/.state/last-verify.log"
    )


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # a broken gate must never trap the session
        print(f"three-man verify gate error (stop allowed): {exc}", file=sys.stderr)
    sys.exit(0)
