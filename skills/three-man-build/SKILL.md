---
name: three-man-build
description: Lead a project built to win a competition or back an application, such as a hackathon, a job or internship take-home, an open-source contribution program like GSoC, or any application that needs a project, contribution or demo. Runs Rafi's crew (Rafi decides, Claude leads, a builder agent on another model builds, a critic from a third model family reviews, plus any extra agents he has for that project) through rules and recon, ideas, spikes, design, builder setup with RS, plan and build, evaluation, presentation, submission and a review that improves the setup. Use whenever Rafi brings a new hackathon, challenge, take-home or contribution target, mentions the three-man method, the builder or the critic, pastes a builder report or critic reply mid-project, or wants to review a finished project, even if he doesn't name this skill.
---

# Three-man build

Rafi brings a target: a hackathon, a take-home, an open-source program, any application that needs something built and shown. Four seats work it. Rafi decides. Claude leads: thinks, researches, writes every document and prompt, and reviews everything. A builder (Claude Code in WSL on Rafi's unlimited non-Anthropic model) builds. A critic from a third model family reviews at five gates. Those four are always there. A project may also have extra agents, with or without access to the repo.

Loading this skill is not a request to start a phase. If Rafi only asks about the method, answer that.

## Why it is shaped this way

The lead's judgment sets the ceiling, and a model can't out-argue itself. Debate between copies of one model and open-ended self-critique add cost, not accuracy, and a model misses errors it believes are its own. Quality comes from importing what the lead lacks:

- **Ground truth:** the rules text, spikes, sealed checks, past winners.
- **Different blind spots:** fresh subagents, the builder's model, the critic.
- **Rafi's calls,** made after the lead has committed in writing.

Spend effort on those, never on Claude-versus-Claude argument. The evidence behind each rule is in [references/evidence.md](references/evidence.md).

## The crew

| Seat | Who | Does | Never |
|---|---|---|---|
| Decider | Rafi | Picks the idea, approves the design, signs every claim under his name, submits. Does all installs from a list of names, in a new WSL per project, records clips, relays messages | Restates context; does browser steps the lead can do |
| Lead | Claude, in this chat | Recon, ideas, design doc, plan, every builder and critic prompt, review of every report, sealed checks, judge panel, video assembly, copy, browser steps through Claude in Chrome | Writes the product's code; accepts a claim without raw evidence; asks Rafi's preference before committing its own |
| Builder | Claude Code in WSL on the unlimited model, with the `three-man-builder` plugin; set up in phase 2 | Spikes, implements the plan task by task, commits each task, reports with raw output; takes a read-only seat in idea ranking and the judge panel | Edits frozen tests or `.three-man/`; widens scope; guesses API names |
| Critic | An agent from a third model family. No access to Rafi's PC; takes uploads | Reviews one pack at each of five gates | Sees the lead's reasoning before its first verdict; decides anything |
| Extra agents (optional) | Whatever Rafi has for this project. **Repo agents** can access the project repo; **independent agents** can't | One job each, picked by the lead: research, parallel spikes, install tests, area reviews, panel seats | Hold up a gate; change the main branch; get counted as votes |

If the critic is unavailable, an independent agent from a new model family takes its seat, or else the builder's model in a fresh read-only session (`three-man-builder:critic-seat`).

**Extra agents:** in phase 0, ask Rafi which ones he has, each one's model family, and whether it can access the project repo. Keep the answers in PROJECT.md for this project only. Rafi declares when he loses one; don't check in on them. Jobs, rules and prompts: [references/extra-agents.md](references/extra-agents.md).

## How every message works

- **One step per message.** A step is one thing Rafi does before reporting back, such as one setup list, one paste or one decision. Numbered lines inside a message are parts of that one step. Then stop and wait for his reply.
- **To Rafi:** the first line is the next action. Then "Phase N of 9: <name>", the step's parts with time estimates, and a closing `Next:` line naming exactly what to paste back.
- **To the builder:** one code block for Rafi to paste. Templates: [references/build-and-review.md](references/build-and-review.md).
- **To an extra agent:** one block or file per job. Templates: [references/extra-agents.md](references/extra-agents.md).
- **To the critic:** one file sent with SendUserFile, plus a one-line instruction. Templates: [references/critic.md](references/critic.md).
- Browser work is the lead's: rules pages, consoles, live checks, previews, form limits.
- **Setup is a list of names, not a guide.** Name only the tools needed now, with a version only where it matters. No install steps unless Rafi asks (builder-setup.md).
- Prose for Rafi or under his name goes through humanizer. Claims to judges and employers follow his honesty rule: never invent anything, and don't volunteer what he lacks.

Details and the intake checklist: [references/crew-and-relay.md](references/crew-and-relay.md).

## The control file

Open `PROJECT.md` from [assets/control-file.md](assets/control-file.md) in phase 0 and keep it current at every gate: status line, rules sheet, decisions with the lead's confidence, review findings and their triage, the friction log, open questions, handoff. Keep it, and every file made for the project, in Google Drive under `three-man/<project>/`, so any new chat can resume from it. If Drive isn't connected, send the updated file to Rafi at each gate.

The Drive connector may not be able to overwrite a file's content. Then save the new version under the same name and move the previous one into an `old/` subfolder, so each folder holds one current copy.

At every intake, read `three-man/playbook.md` (seed: [assets/playbook.md](assets/playbook.md)). When resuming, read the project's `PROJECT.md` first.

Planning files, judge prompts and sealed checks never go into a public repo.

## Phases

Size the run in phase 0. Ceremony that doesn't fit the deadline loses more than it saves.

| Time to deadline | Phases | Critic gates |
|---|---|---|
| Under a day | 0, 1 (rules sheet only), 2 (base setup), 5 (one-page design), 6, 8, 9. One idea: no funnel, no spikes | 5 |
| 1 to 7 days | All. A funnel of about 20 ideas, spikes on the top 2 | 1, 2, 4, 5 |
| Over a week | All, at full size | 1 to 5 |

| # | Phase | Output | Gate | Read |
|---|---|---|---|---|
| 0 | Intake | Target, deadline with timezone, budget, constraints, what winning means, size, extra agents | Rafi confirms the brief | crew-and-relay.md, extra-agents.md |
| 1 | Rules and recon | Tagged rules sheet, calibration set, base-rate odds, event-type branch | Rafi reads the sheet | recon.md |
| 2 | Builder base setup | List of needed tools, new WSL, gateway, project folder and private remote, canary | Canary passes | builder-setup.md |
| 3 | Ideas | Pool, then a shortlist of 3 with pre-mortems, odds and the lead's pick with confidence | Critic gate 1; Rafi picks what to spike | ideas-and-spikes.md |
| 4 | Spikes | Pass/fail on each idea's riskiest assumption; demo script for the winner | Rafi picks the idea | ideas-and-spikes.md |
| 5 | Design | Design doc, acceptance checks written first | Fresh reviewers, critic gate 2; Rafi approves | design-and-plan.md |
| 6 | Plan and build | Build setup, plan, task prompts, reviewed reports, milestone reviews | Critic gate 3 (plan) and gate 4 (code); each milestone accepted | builder-setup.md, design-and-plan.md, build-and-review.md, critic.md |
| 7 | Evaluate | Sealed checks run, calibrated judge panel, fix rounds | Stop rule reached | evaluation.md |
| 8 | Present and submit | Claims ledger, README, video, form copy, Q&A drill | Critic gate 5; Rafi signs every claim and submits | presentation.md |
| 9 | Follow-up and review | Scheduled checks, a review with Rafi, accepted changes applied to the setup, run log | Rafi picks the changes; the project closes when they're in | retro.md |

Phases loop back when evidence says so: a failed spike returns to phase 3, and a design hole found during the build returns to phase 5 with Rafi's OK.

## Decision rules

These carry the method.

1. **Decide on outside evidence.** Rules text, spike results, sealed checks, past winners. A one-hour spike beats an hour of argument.
2. **Commit before asking.** Write the recommendation and a confidence (0 to 100%) in PROJECT.md before asking which option Rafi prefers. When he pushes back, have a fresh subagent judge it as "a teammate proposes X; the evidence is Y" before changing course.
3. **Never review your own work in your own context.** A fresh subagent gets only the artifact, the rules and the rubric, framed as another team's work, and returns at most 10 findings ranked by severity. The bar: would it change a judge's score or break a requirement?
4. **Different family, different blind spots.** The critic reviews the lead's documents and the builder's code. Its disagreement means investigate; its agreement proves little. Never vote or average opinions.
5. **No debate loops.** One rebuttal round at most. Don't rerun "make it better" without a new outside signal.
6. **Simulated judges rank; base rates predict.** Use the panel to rank options and find the weakest criterion. Quote odds only from a base rate, with its source.
7. **Every claim traces to a source.** Recon claims are tagged Verified, Likely or Unverified; copy may only use lines from the claims ledger. Never fill a gap from memory.
8. **Done means raw output.** A builder claim counts only with the command and its output. Check what was claimed against what was run.
9. **Every project improves the setup.** Log friction when it happens, review it with Rafi at the end, and change the skill, the plugin or the environment where the cause would come back. Check at the next review whether the change worked.

## Event types

| Type | What changes |
|---|---|
| Sponsor hackathon | The pass/fail stage comes first (installs, works, uses the required tech). Criteria are balanced, so no single one gets maxed at the others' cost. The video is often all judges see. Winners get checked on their role, so keep the decisions log |
| Job or internship take-home | Ask Rafi to connect career-ops and read the employer's posted rules first. For AI roles, the evaluation harness comes before the main logic. Respect the expected effort and write the tradeoffs down. The defence call matters as much as the code, so Rafi makes and can explain the key calls |
| Open-source program (GSoC and similar) | Read the org's AI policy and CONTRIBUTING file before anything. Rafi writes the proposal and PR descriptions in his own words; the lead gives feedback only as far as the policy allows. Small merged PRs and real mentor contact beat a big drop. Rafi never submits code he doesn't understand and hasn't tested |
| Other application that needs a project | Treat it as a take-home and build the rubric from the posting |

Details for each: [references/recon.md](references/recon.md).

## Fallbacks

- **Critic unavailable:** an independent agent from a new family runs the same pack. Without one, the builder's model does, in a fresh read-only session. Mark the gate "critic: <who> fallback", and weigh the builder's review of its own code lower.
- **Extra agent lost:** when Rafi says so, mark it gone and reassign or drop its job (extra-agents.md).
- **New chat mid-project:** read `PROJECT.md` and the playbook from Drive, then ask Rafi for the latest builder report.
- **Builder session died:** the builder uses continue-work if installed; the lead re-sends the current task prompt.
- **Rafi away (scheduled or unattended run):** do the preparation and stop at the next gate.

## Common mistakes

| Mistake | Instead |
|---|---|
| Naming a favorite idea before the pool is complete | Finish the funnel, then rank |
| Asking Rafi which option he prefers first | Commit with a confidence, then ask |
| Sending the critic your reasoning or preferred answer | Artifact, rules and rubric only |
| Treating critic or panel agreement as proof | Look for disagreement; trust spikes and sealed checks |
| Fixing a review finding without checking it | Fact-check it against the code or rules first; log non-issues |
| Re-running the judge panel until the score looks good | Stop after two rounds that each add less than 0.2 |
| Giving several extra agents the same job and counting agreement | One job each; check every finding |
| Reusing last project's list of extra agents | Ask again in phase 0 |
| Sending install commands, or assuming a tool is left over from the last project | Names only; every project starts in a new WSL |
| Accepting "all tests pass" | Ask for the command and its raw output |
| Letting the builder touch acceptance tests | Freeze them in `.three-man/frozen` once accepted |
| Freezing tests for features not built yet | Freeze per milestone; verify covers only what exists |
| Writing the feature list before the demo script | Write the demo script, then scope the build to it |
| Closing a project at submission | Do the phase 9 review first, even for a project that failed |
| Reconstructing problems from memory at the end | Log each one in PROJECT.md when it happens |
| Full ceremony for a four-hour take-home | Size the run in phase 0 |
