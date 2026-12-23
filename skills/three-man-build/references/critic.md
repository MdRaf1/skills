# Critic

The critic is an agent from a third model family. It has no access to Rafi's PC, keeps no memory between gates, and sees only what Rafi uploads. Its value is a different set of blind spots, so protect its independence.

## Gates

| Gate | When | Pack holds | Ask |
|---|---|---|---|
| 1 Ideas | 6 to 12 ideas left after the gate checks | Rules sheet, rubric, idea cards with no lead scores | Pairwise picks, each pair in both orders |
| 2 Design | After the fresh-reviewer fixes | Rules sheet, rubric, design doc | Findings |
| 3 Plan | Before the build, for projects over about two days | Design doc, plan | Findings, plus the five likeliest ways the build fails |
| 4 Code | At milestones | A zip of the committed code made by Rafi, plus the pack file with the design doc and latest reports pasted in | Findings on correctness, security, demo-breaking bugs, mismatch with the design |
| 5 Final | Before submitting | Rules sheet, rubric, README and copy, video script or link, app link if it can reach it | Scores per criterion, plus a claims check |

Small runs use fewer gates (see the sizing table in SKILL.md).

## The pack

One Markdown file, `critic-pack-G<n>-<project>.md`. Paste the artifacts into it as text; the critic can't open links to Drive or Rafi's PC.

1. The prompt, at the top.
2. The rules sheet excerpt: only gates, criteria and weights.
3. The artifact.

Never include the lead's reasoning, scores or preferred option, Rafi's preference, earlier critic replies (except in a rebuttal) or any secret.

Send it with SendUserFile and tell Rafi: "Open a new chat with the critic, upload this file, and send: Follow the instructions at the top of the file."

### Gate 4 code zip

Rafi makes it, as one step:

```
cd ~/<project>
git status --short                      # should be empty; if not, ask the builder to commit first
git grep -nIE '(api[_-]?key|secret|token|passw(or)?d)[[:space:]]*[:=]' HEAD   # should print nothing real
git archive --format=zip -o ~/critic-G4-<milestone>.zip HEAD
```

He uploads the zip and the pack file together. `notes/` is gitignored, so the design and reports reach the critic only through the pack text.

## Base prompt

```
You are an independent reviewer. Another team made the attached <artifact> for <event, one line>. You have not seen their reasoning; don't guess it.

Judge it against the rules and criteria included below. Report only problems that would break a rule or requirement, or lower a judge's score. Skip wording nitpicks. If nothing important is wrong, say "nothing important". Don't invent problems.

Return exactly:
Verdict: <one line>
Findings (at most 10, most severe first):
1. [Critical | Major | Minor] <problem>. Where: <section, file or line>. Evidence: <quote or reasoning>. Affects: <criterion or requirement>. Fix: <one line>.
Could not check: <what you couldn't verify from these files>

Critical = breaks a rule or requirement, or likely loses. Major = would lower a judge's score. Minor = worth fixing if cheap.
```

## Additions per gate

- **Gate 1:** replace the findings with: "Below are idea cards A to N and a list of pairs. For each pair, pick the idea more likely to win under these criteria and give one reason. Each pair appears twice, in swapped order; judge each one on its own. Return a table: pair, pick, reason."
- **Gate 3:** add: "Also list the five likeliest ways this build fails before the deadline, each with the earliest sign that it's happening."
- **Gate 4:** add: "Focus on correctness against the design, security, anything that breaks the demo or the install, and tests that don't test what they claim."
- **Gate 5:** add: "Score each criterion from 1 to 10 (7 = strong entry, 9 or more = would win; when torn between two scores, give the lower). Then list every claim in the copy that these files don't support."

## Triage

For each finding:

1. **Check it** against the code, rules or sources before acting. Critics produce false findings.
2. **Record it** in PROJECT.md as Accept (with the fix), Dismiss (with a one-line reason) or Rafi (needs his call).
3. **Look hardest where it disagrees** with the lead's earlier view. That disagreement is what the critic is for. Agreement is weak confirmation.
4. **One rebuttal at most.** Send only the disputed findings with the evidence and ask: "Does this evidence change your finding? Per item: keep or withdraw, with one line why." Then decide. There is no second round.

For the project review, count accepted findings per source: critic, fresh subagents, builder, judge panel, extra agents.

## Fallback

If the critic is unavailable and there's an independent extra agent from a new model family, give it the same pack the same way. Otherwise the builder's model takes the seat:

1. Rafi saves the pack (and, for gate 4, the unzipped code) in a new folder outside the project, such as `~/critic-<project>-G<n>/`.
2. He starts `claude --permission-mode plan` in that folder and sends: "Use the three-man-builder:critic-seat skill. Follow the instructions at the top of critic-pack-G<n>-<project>.md."
3. He pastes the reply back.

Mark the gate "critic: <who> fallback" in PROJECT.md, and weigh its review of its own code lower.
