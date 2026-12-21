# three-man-builder

The builder side of the three-man method: one human decides, a lead agent plans and reviews, a builder agent (this plugin's user) builds, and a critic from another model family reviews.

## What's inside

| Part | What it does |
|---|---|
| `builder-protocol` skill | Scope rules, when to stop and ask, and a fixed report format with raw command output, so the lead can check every claim |
| `critic-seat` skill | A read-only review mode for when the builder's model sits in a critic or judge seat |
| Test guard (PreToolUse hook) | Blocks changes to `.three-man/` and frozen paths, edits that remove assertions from test files, deleting or moving tests, in-place `sed`/`perl` edits of tests, and snapshot rewrites |
| Verify gate (Stop hook) | When the builder ends a turn claiming the work is done, runs the project's verify command and sends the turn back (up to three times) if it fails |

Both hooks do nothing unless the project has a `.three-man/` folder, and any error inside a hook lets the call through.

## Install

```
/plugin marketplace add MdRaf1/skills
/plugin install three-man-builder@mdraf1-skills
```

Needs `python3` and `git` on the machine running Claude Code (WSL or Linux; macOS should work).

## Per-project setup (the human does this, not the builder)

```
mkdir -p .three-man
printf '%s\n' 'npm test' > .three-man/verify          # the command that proves the work
printf '%s\n' 'tests/acceptance/' > .three-man/frozen  # paths the builder must pass but never change
```

- `.three-man/verify`: the first non-comment line is the command. Add `# timeout: 900` to change the 600-second default (maximum 1500).
- `.three-man/frozen`: one path, folder (ending in `/`) or glob per line, relative to the project root.
- Start Claude Code with `THREE_MAN_ALLOW_TEST_EDITS=1` to let the builder change tests on purpose, or `THREE_MAN_SKIP_VERIFY=1` to skip the gate.

## Limits

These guards catch a careless or drifting agent taking the obvious path. They are not a sandbox: nested shells (`bash -c "..."`), scripts that edit files, and paths built at runtime can get past them. Sealed checks run outside the builder's session stay the real proof.

## Tests

```
python3 -m unittest discover -s tests -v
```

## Credits

The hooks adapt patterns from [hefesto](https://github.com/joaoariedi/hefesto) (MIT). See THIRD_PARTY_NOTICES.md.
