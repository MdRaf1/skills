# Follow-up and review (phase 9)

Every project ends with a review that Rafi and the lead do together. Its purpose is to improve the setup: this skill, the builder plugin, the builder's environment and the playbook. A project isn't closed until its review is done, including one that was abandoned, disqualified or never submitted. Those often teach the most.

## Follow-ups

Create scheduled tasks for the results date, any follow-up the rules or employer expect (draft it ready; Rafi sends it), and a final check. Tell Rafi which approval setting each task got.

## Collect friction while it's fresh

By the end of a project, the early chat is gone and memory is unreliable. So keep the Friction log in PROJECT.md from phase 0. Add a line the moment any of these happens:

- Rafi corrects the lead, or has to say something twice
- a step is redone, or rework goes past one round
- a gate is skipped, or a review finds something an earlier gate should have caught
- a guard or the verify gate blocks valid work, or misses invalid work
- a prompt or a seat's reply has to be re-sent or re-explained
- a tool, install or platform surprise costs more than about 15 minutes
- something works noticeably better than expected

One line each: phase, what happened, time lost. No analysis yet.

## When to review

| Review | When | Covers |
|---|---|---|
| Process review | Within 48 hours of submitting, or of stopping | How the work went |
| Results review | When the outcome or feedback arrives | Whether the lead's judgment was right. 10 minutes; reopen the process review only if the result contradicts it |

Runs under a day get a 10-minute process review: steps 1, 2 and 4, with at most two changes.

## Process review

**1. The lead prepares alone.** Read the Friction log, the decisions, the review findings and the builder reports. Write down what went wrong, what was slow and what worked, with evidence for each. The lead's own mistakes go first. If a builder session went badly, have Rafi run superpowers:diagnosing-superpowers on it and paste the result.

**2. Ask Rafi before showing him the list,** so it doesn't steer his answer:

> Project review, about 10 minutes. 1) What went wrong or annoyed you? 2) What took longer than it should have? 3) What should we do the same way next time?

**3. Compare the lists and find causes.** For each real problem, ask why until the answer is something the setup controls. "The builder made a mistake" isn't a cause; "the task prompt had no check for it" is. Sort each cause:

| Cause | Where the fix goes |
|---|---|
| The lead's method: a missing, wrong or ignored rule | `skills/three-man-build/` |
| The builder's protocol, or a guard | `plugins/three-man-builder/`, with a test for any hook change |
| The builder's environment: tools, gateway, settings | builder-setup.md, or a step for Rafi |
| Specific to one platform or event type | recon.md branch, or a playbook lesson |
| One-off, bad luck, or outside our control | Nothing. Note it in the run log |

For a serious or disputed problem, give the critic or a fresh subagent the facts without the lead's explanation and ask for the likeliest cause.

**4. Propose at most five changes,** ranked by the time or quality they'd have saved:

```
<n>. <change, one line>
Problem: <what happened, with evidence>
Where: <file or step>
Check next time: <what we'd see if it worked>
```

- Fix what a future project would plausibly hit again. One odd event isn't a pattern.
- Prefer the form that needs the least remembering: a hook or test, then a template, then a rule in the skill, then a playbook lesson.
- **Removing counts as improving.** Look for a rule nobody followed, a gate that caught nothing or a seat that didn't earn its relay time. Weigh several runs before cutting a gate.
- Don't weaken a check because it was annoying. Do so only if it was wrong.
- If nothing needs changing, say so. Don't invent changes.

**5. Rafi picks.** He accepts, changes or rejects each one. Nothing is edited before that.

**6. Apply the accepted changes.**

1. Make them in a branch of `MdRaf1/skills`, from the current main. If the lead has no push access in this chat, use propose_skills for SKILL.md and send the packaged `.skill` for other files.
2. Run the repo's tests, the plugin's tests and `scripts/package_skills.py`. Raise the version of whatever changed.
3. Rafi's yes in step 5 covers the listed changes. Ask again for anything beyond them.
4. **The repo is public.** Write changes in general terms. Project names, employers, people, results and private rules stay in the Drive playbook.
5. Tell Rafi what to refresh: the marketplace, the `.skill` file, or the builder's plugin.

**7. Record it** in `three-man/playbook.md`: the run log entry, any lessons, and one row per change under Setup changes, marked "watching".

## Did the last changes work?

At the next review, go through every Setup changes row still marked "watching". Mark it "kept" if its check was met, "revised" if it needed adjusting, or "reverted" if it didn't help or caused new trouble. If the project never tested it, leave it as "watching". Without this step the skill only ever grows.

## Results review

1. Record the outcome and any feedback, word for word where possible.
2. Compare it with the lead's confidence, the base-rate odds and the panel's weakest criterion. Say plainly where the lead was wrong.
3. For a hackathon, look at the winners: what did they do that we didn't, and did our recon miss a sign of it?
4. One result is weak evidence, since good entries lose and weak ones win. Change the method only where the cause is clear, or the same thing shows up over several runs.
5. Propose changes through steps 4 to 7 above.

## Run log entry

```
### <project> (<event>, <month year>)
Size: <S/M/L>. Phases run: <list>. Hours: Rafi about <n>, builder about <n>.
Lead's pick confidence: <n%>. Base-rate odds: <n in m> (<source>). Panel weighted total: <n>.
Accepted findings by source: fresh subagents <n>, builder <n>, critic <n>, panel <n>, extra agents <n> (how many ran; no names).
Went wrong: <one or two lines>
Worked: <one line>
Changes made: <skill or plugin version, or "none">
Result: <pending, or the outcome>
```

## Lessons

- Write a lesson only if a future run would plausibly repeat the mistake and no hook, template or rule can carry it.
- One line each under "Lessons", tagged with its phase.
- When a lesson becomes a rule or a check, delete it from the playbook.
