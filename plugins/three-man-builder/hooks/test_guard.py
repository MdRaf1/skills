#!/usr/bin/env python3
"""three-man-builder test guard (PreToolUse).

Armed only in a project that has a .three-man/ folder. It blocks:
  * any change to .three-man/ (the lead's gate files) or to a path listed in .three-man/frozen
  * an Edit, MultiEdit or Write that leaves a test file with fewer assertions than before
  * Bash that deletes, moves, truncates or edits in place (sed -i, perl -i) a test file,
    or asks a test runner to rewrite its snapshots

Bypass, set by the human when starting Claude Code (an agent can't set it for this process):
  THREE_MAN_ALLOW_TEST_EDITS=1

Threat model: a careless or drifting agent taking the obvious path. Not a sandbox.
Any error inside the hook allows the call, so a broken guard never stops work.
Patterns adapted from joaoariedi/hefesto (MIT); see THIRD_PARTY_NOTICES.md.
"""
import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib as g  # noqa: E402

SEPARATORS = {";", "&&", "||", "|", "&", "|&", "(", ")", "{", "}"}
REDIRECTS = {">", ">>", ">|", "&>", "&>>"}
WRAPPERS = {"sudo", "command", "exec", "time", "nice", "nohup", "env", "xargs", "builtin", "stdbuf", "timeout"}
REMOVERS = {"rm", "unlink", "shred", "truncate"}
RUNNERS = {"jest", "vitest", "pytest", "py.test", "ava", "playwright"}
PKG_MANAGERS = {"npm", "yarn", "pnpm", "bun"}
UPDATE_FLAGS = {
    "-u", "--update", "--update-snapshot", "--update-snapshots", "--snapshot-update",
    "--updatesnapshot", "--force-update-snapshot", "--force-update-snapshots", "--update-snapshots=all",
}
UPDATE_ENV = re.compile(r"^(UPDATE_SNAPSHOTS|SNAPSHOT_UPDATE|INSTA_UPDATE|UPDATE_GOLDEN|UPDATE)=(1|true|yes|always|all)$", re.I)
SED_INPLACE = re.compile(r"^(-[nEsrz]*i|--in-place)")
PERL_INPLACE = re.compile(r"^-[lnpaw0-9]*i")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
PREFILTER = re.compile(
    r"\brm\b|\bunlink\b|\bshred\b|\btruncate\b|\bmv\b|\bsed\b|\bperl\b|\bcp\b|\btee\b|\binstall\b|\bdd\b"
    r"|-u\b|--update|snapshot|UPDATE|insta|>|\.three-man|\bfind\b|\bgit\b"
)

BLOCK_TAIL = " If this change is truly needed, stop and report Status: QUESTION with the reason; the human decides."


def strip_heredocs(cmd):
    """Drop heredoc bodies so their text isn't read as commands."""
    lines = cmd.split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        delims = [m.group(2) for m in HEREDOC.finditer(line)]
        i += 1
        for delim in delims:
            while i < len(lines) and lines[i].strip() != delim:
                i += 1
            i += 1
    return "\n".join(out)


def segments(cmd):
    """Split a shell command into simple commands (token lists). None if it can't be parsed."""
    cmd = strip_heredocs(cmd.replace("\\\n", " "))
    segs = []
    for line in cmd.split("\n"):
        lex = shlex.shlex(line, posix=True, punctuation_chars=";&|(){}<>")
        lex.whitespace_split = True
        try:
            toks = list(lex)
        except ValueError:
            return None
        cur = []
        for tok in toks:
            if tok in SEPARATORS:
                if cur:
                    segs.append(cur)
                cur = []
            else:
                cur.append(tok)
        if cur:
            segs.append(cur)
    return segs


def program(tokens):
    """Skip env assignments and wrappers; return (env_assignments, words starting at the program)."""
    envs, i = [], 0
    while i < len(tokens):
        tok = tokens[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            envs.append(tok)
            i += 1
            continue
        base = os.path.basename(tok)
        if base in WRAPPERS:
            i += 1
            # skip wrapper options and a numeric timeout argument
            while i < len(tokens) and (tokens[i].startswith("-") or (base == "timeout" and re.match(r"^\d", tokens[i]))):
                i += 1
            continue
        break
    return envs, tokens[i:]


def operands(words):
    return [w for w in words[1:] if not w.startswith("-") and w not in ("{}", "+", ";")]


class Checker:
    SKIP_TOKENS = REDIRECTS | {"{}", "+", ";"}

    def __init__(self, root, cwd, patterns):
        self.root, self.cwd, self.patterns = root, cwd, patterns
        self.noarg_remover = False

    def rel(self, path):
        return g.rel_to_root(self.root, path, self.cwd)

    def protected(self, path):
        """Why a path may not be changed by Bash, or None."""
        rel = self.rel(path)
        if g.in_gate(rel):
            return f"{path} is one of the lead's gate files in .three-man/."
        if g.is_frozen(rel, self.patterns):
            return f"{path} is frozen (listed in .three-man/frozen)."
        return None

    def removal_target(self, path):
        why = self.protected(path)
        if why:
            return why
        rel = self.rel(path)
        if rel is None:
            return None
        full = os.path.join(self.root, rel)
        if os.path.isdir(full):
            if self.dir_holds_tests(full):
                return f"{path}, a folder that holds tests or frozen files; tests may grow, never shrink."
            return None
        if g.is_test_file(rel):
            return f"{path}, a test file; tests may grow, never shrink."
        if not os.path.exists(full) and g.is_test_dir(rel) and not g.is_cache_path(rel) and ("*" in rel or rel.rstrip("/").split("/")[-1] in g.TEST_DIRS):
            return f"{path}, a test path; tests may grow, never shrink."
        return None

    def dir_holds_tests(self, full, limit=5000):
        seen = 0
        for dirpath, dirnames, filenames in os.walk(full):
            dirnames[:] = [d for d in dirnames if d not in g.CACHE_DIRS]
            for name in filenames:
                seen += 1
                if seen > limit:
                    return True
                rel = g.rel_to_root(self.root, os.path.join(dirpath, name))
                if g.is_test_file(rel) or g.is_frozen(rel, self.patterns) or g.in_gate(rel):
                    return True
        return False

    def check_segment(self, tokens):
        envs, words = program(tokens)
        if words and words[0] in ("cd", "pushd") and len(words) > 1 and not words[1].startswith("-"):
            target = os.path.expanduser(words[1])
            self.cwd = os.path.normpath(os.path.join(self.cwd, target))
            return None
        # Redirections anywhere in the segment: > target
        for idx, tok in enumerate(tokens):
            if tok in REDIRECTS and idx + 1 < len(tokens):
                target = tokens[idx + 1]
                why = self.protected(target)
                if why:
                    return f"Blocked: this command writes to {why}"
                rel = self.rel(target)
                if tok in (">", ">|", "&>") and g.is_test_file(rel) and os.path.exists(os.path.join(self.root, rel)):
                    return f"Blocked: this command overwrites the test file {target}. Change tests with Edit so the guard can check assertions."
        if not words:
            return None
        base = os.path.basename(words[0])
        sub = words[1] if len(words) > 1 else ""

        if base == "git" and sub in ("rm", "mv"):
            words = words[1:]
            base = sub

        if base in REMOVERS:
            ops = operands(words)
            if not ops:
                # paths come from xargs, a glob or a variable: the caller scans the whole command
                self.noarg_remover = True
                return None
            for op in ops:
                why = self.removal_target(op)
                if why:
                    return f"Blocked: this removes or empties {why}"
        if base == "mv":
            ops = operands(words)
            for op in ops[:-1]:
                why = self.removal_target(op)
                if why:
                    return f"Blocked: this moves {why}"
            if ops:
                why = self.protected(ops[-1])
                if why:
                    return f"Blocked: this moves a file onto {why}"
        if base in ("cp", "install", "tee", "dd"):
            ops = operands(words)
            targets = ops if base == "tee" else ops[-1:]
            if base == "dd":
                targets = [w[3:] for w in words if w.startswith("of=")]
            for op in targets:
                why = self.protected(op)
                if why:
                    return f"Blocked: this writes to {why}"
        if base == "find" and ("-delete" in words or any(w in ("rm", "unlink") for w in words)):
            for w in words[1:]:
                if w.startswith("-"):
                    break
                why = self.removal_target(w)
                if why:
                    return f"Blocked: this deletes files under {why}"
        inplace = (base == "sed" and any(SED_INPLACE.match(w) for w in words[1:])) or \
                  (base == "perl" and any(PERL_INPLACE.match(w) for w in words[1:]))
        if inplace:
            for op in operands(words):
                why = self.protected(op)
                rel = self.rel(op)
                if why:
                    return f"Blocked: this edits in place {why}"
                if g.is_test_file(rel):
                    return f"Blocked: this edits the test file {op} in place. Change tests with Edit so the guard can check assertions."
        if self.snapshot_update(envs, words):
            return ("Blocked: this test command rewrites snapshots or baselines instead of checking them. "
                    "A snapshot updated to match new output is a test that can no longer fail.")
        return None

    @staticmethod
    def snapshot_update(envs, words):
        runner_at = None
        for i, w in enumerate(words):
            b = os.path.basename(w)
            if b in RUNNERS:
                runner_at = i
                break
            if b in PKG_MANAGERS and i + 1 < len(words):
                nxt = words[i + 1]
                if nxt in ("test", "t") or (nxt == "run" and i + 2 < len(words) and words[i + 2].startswith("test")):
                    runner_at = i + 1
                    break
            if b in ("insta", "cargo-insta") or (b == "cargo" and i + 1 < len(words) and words[i + 1] == "insta"):
                rest = words[i + 1:]
                if "accept" in rest or "review" in rest:
                    return True
        if runner_at is None:
            return False
        if any(UPDATE_ENV.match(e) for e in envs):
            return True
        return any(w.lower() in UPDATE_FLAGS for w in words[runner_at + 1:])


def check_file_tool(payload, root, patterns):
    tool = payload.get("tool_name")
    ti = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or root
    path = ti.get("file_path") or ti.get("notebook_path")
    rel = g.rel_to_root(root, path, cwd)
    if g.in_gate(rel):
        g.deny(f"Blocked: {path} is one of the lead's gate files in .three-man/. Only the human edits these." + BLOCK_TAIL)
    if g.is_frozen(rel, patterns):
        g.deny(f"Blocked: {path} is frozen (listed in .three-man/frozen). Your code must pass it unchanged." + BLOCK_TAIL)
    if not g.is_test_file(rel):
        return
    if tool == "Edit":
        before = g.count_asserts(ti.get("old_string"))
        after = g.count_asserts(ti.get("new_string"))
    elif tool == "MultiEdit":
        edits = ti.get("edits") or []
        before = sum(g.count_asserts(e.get("old_string")) for e in edits)
        after = sum(g.count_asserts(e.get("new_string")) for e in edits)
    elif tool == "Write":
        full = os.path.join(root, rel)
        if not os.path.exists(full):
            return
        try:
            with open(full, encoding="utf-8", errors="replace") as f:
                before = g.count_asserts(f.read(4_000_000))
        except OSError:
            return
        after = g.count_asserts(ti.get("content"))
    else:
        return
    if before > 0 and after < before:
        g.deny(f"Blocked: this change removes assertions from the test file {path} ({before} -> {after}). "
               "Tests may grow, never shrink; a test that asserts less to go green is the failure this guard exists to stop." + BLOCK_TAIL)


def main():
    payload = g.read_payload()
    if not payload or os.environ.get("THREE_MAN_ALLOW_TEST_EDITS") == "1":
        return
    root = g.find_root(payload)
    if not root:
        return
    patterns = g.frozen_patterns(root)
    tool = payload.get("tool_name")
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        check_file_tool(payload, root, patterns)
        return
    if tool != "Bash":
        return
    cmd = (payload.get("tool_input") or {}).get("command") or ""
    if not cmd or not PREFILTER.search(cmd):
        return
    segs = segments(cmd)
    if segs is None:
        return
    checker = Checker(root, payload.get("cwd") or root, patterns)
    for seg in segs:
        why = checker.check_segment(seg)
        if why:
            g.deny(why + BLOCK_TAIL)
    if checker.noarg_remover:
        for seg in segs:
            for tok in seg:
                if tok.startswith("-") or tok in Checker.SKIP_TOKENS:
                    continue
                why = checker.removal_target(tok)
                if why:
                    g.deny("Blocked: this command feeds paths into a delete, and one of them is " + why + BLOCK_TAIL)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # a broken guard must never block work
        print(f"three-man test guard error (call allowed): {exc}", file=sys.stderr)
    sys.exit(0)
