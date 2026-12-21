"""Shared helpers for the three-man-builder hooks. Standard library only."""
import fnmatch
import json
import os
import re
import sys

GATE_DIR = ".three-man"

CODE_EXT = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".rb",
    ".java", ".kt", ".kts", ".scala", ".cs", ".php", ".swift", ".ex", ".exs",
    ".bats", ".sh", ".lua", ".dart", ".c", ".cc", ".cpp", ".h", ".hpp", ".vue",
    ".svelte", ".snap",
}
TEST_DIRS = {"test", "tests", "__tests__", "spec", "e2e", "__snapshots__"}
CACHE_DIRS = {"__pycache__", ".pytest_cache", "node_modules", ".cache", "coverage", ".coverage", ".mypy_cache", ".ruff_cache", "dist", "build", ".next"}
TEST_NAME = re.compile(
    r"(^test_.+\.py$)|(_test\.[a-z0-9]+$)|(\.(test|spec)\.[a-z0-9]+$)"
    r"|(_spec\.rb$)|(\.bats$)|(\.snap$)|(^test[^/]*\.(js|ts|jsx|tsx|mjs|cjs)$)",
    re.IGNORECASE,
)
ASSERT_RE = re.compile(
    r"assert[A-Za-z_]*\b|expect\(|\.should\b|\.to(?:Be|Equal|Throw|Have|Match|Contain)[A-Za-z]*\("
    r"|t\.(?:Error|Fatal|Errorf|Fatalf)\(|require\.[A-Za-z]+\(|pytest\.raises\("
)


def read_payload():
    try:
        return json.loads(sys.stdin.read() or "{}")
    except Exception:
        return None


def find_root(payload):
    """The nearest folder, from the project dir or cwd upwards, that holds .three-man/."""
    starts = [os.environ.get("CLAUDE_PROJECT_DIR"), (payload or {}).get("cwd")]
    home = os.path.realpath(os.path.expanduser("~"))
    for start in starts:
        if not start:
            continue
        cur = os.path.realpath(start)
        while True:
            if cur != home and os.path.isdir(os.path.join(cur, GATE_DIR)):
                return cur
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
    return None


def frozen_patterns(root):
    path = os.path.join(root, GATE_DIR, "frozen")
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f]
    except OSError:
        return []
    return [ln for ln in lines if ln and not ln.startswith("#")]


def rel_to_root(root, path, cwd=None):
    if not path:
        return None
    path = os.path.expanduser(path)
    if not os.path.isabs(path):
        path = os.path.join(cwd or root, path)
    absp = os.path.realpath(path)
    rel = os.path.relpath(absp, root)
    if rel == ".." or rel.startswith(".." + os.sep):
        return None
    return rel.replace(os.sep, "/")


def in_gate(rel):
    return rel is not None and (rel == GATE_DIR or rel.startswith(GATE_DIR + "/"))


def is_frozen(rel, patterns):
    if rel is None:
        return False
    for pat in patterns:
        p = pat[2:] if pat.startswith("./") else pat
        p = p.lstrip("/").replace("**", "*")
        if p.endswith("/"):
            if rel.startswith(p) or rel == p.rstrip("/"):
                return True
            continue
        if rel == p or rel.startswith(p + "/") or fnmatch.fnmatch(rel, p):
            return True
    return False


def is_cache_path(rel):
    return rel is not None and any(part in CACHE_DIRS for part in rel.split("/"))


def is_test_file(rel):
    if rel is None or is_cache_path(rel):
        return False
    parts = rel.split("/")
    base = parts[-1]
    ext = os.path.splitext(base)[1].lower()
    if ext not in CODE_EXT:
        return False
    if any(part in TEST_DIRS for part in parts[:-1]):
        return True
    return bool(TEST_NAME.search(base))


def is_test_dir(rel):
    if rel is None:
        return False
    return any(part in TEST_DIRS for part in rel.rstrip("/").split("/"))


def count_asserts(text):
    return len(ASSERT_RE.findall(text or ""))


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))
    sys.exit(0)
