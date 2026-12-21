# Plan and build (phase 6)

Phase 6 opens with the build setup in builder-setup.md.

## Task prompt

```
You are the builder for <project>. Use the three-man-builder:builder-protocol skill.
Task <ids>: <one-line goal>
Skills for this task: <superpowers:executing-plans, superpowers:test-driven-development, ...>

Read first: notes/design.md (sections <n>), notes/plan.md (tasks <ids>), <other files>.
Context: <2 or 3 lines: what changed since the last task, decisions made>.

Do:
1. <task>
2. <task>
Out of scope: <list>.

Done means:
- <acceptance check> (command: `<cmd>`)
- the verify command passes on the final tree

Stop and ask if: <task-specific triggers>.
Commit at the end with a message naming the task. Push to origin: <yes or no>.
Report: notes/reports/<NNN>-<slug>.md, then print it.
```

Size tasks so a report comes back after about 1 to 2 hours of builder work.

## Reviewing a report

Before telling Rafi a task is accepted:

1. **Status matches evidence.** Every acceptance check has a command and raw output. DONE only if all of them pass.
2. **Claimed vs ran.** The commands are the ones the task asked for, run on the final tree, not an earlier one.
3. **Scope.** `git diff --stat` fits the task; unexpected files are explained.
4. **Deviations** are acceptable, or the task goes back.
5. **Tests didn't shrink.** The guard blocks most of this; look at test diffs anyway.
6. **Spot-check.** Read the riskiest file, or have a fresh subagent review the diff against the design. For UI work, open it in Chrome yourself.

Then send the next task prompt, or a rework prompt.

## Freezing accepted tests

Each milestone starts with a task in which the builder writes that milestone's acceptance tests from the design's checks. When the lead accepts them, give Rafi a one-line step to freeze them, and update the verify command if it needs to run them:

```
printf '%s\n' 'tests/acceptance/<milestone>/' >> .three-man/frozen
```

The verify command must always pass on the tree as it stands, so never freeze or verify tests for features that don't exist yet.

## Rework limits

- A rework prompt names each failing item and the evidence expected. At most two rework rounds per task.
- Still failing: one debugging round with superpowers:systematic-debugging and the failure output. At most two.
- Still failing: give Rafi 2 or 3 options (cut scope, change approach, accept a known limit), with the lead's pick and confidence.

## Milestone reviews

At each milestone (every 3 to 5 tasks, or each demo-able slice):

- A fresh Claude subagent reviews the diff against the design and acceptance checks, findings ranked by severity.
- Critic gate 4 on a zip of the committed code (critic.md has Rafi's steps).
- One round of sealed checks if the slice can be tested (evaluation.md).
- Update the status, decisions and findings in PROJECT.md.

## Debug spiral

If the same issue comes back broken three times, stop iterating. Name the assumption that might be wrong, then ask one diagnostic question or spike that assumption.
