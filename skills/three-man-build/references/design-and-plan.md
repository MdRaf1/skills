# Design and plan (phases 5 and 6)

## Design doc

Write it as a Docs artifact, then export Markdown for the builder (`notes/design.md`).

1. Why, and what winning looks like, tied to each criterion
2. Goals, non-goals, and anti-goals (ways it could work and still lose)
3. Constraints: rules gates, budget, platform limits, time
4. Approaches considered, the choice, and why
5. Architecture and data flow
6. Acceptance checks. Write these before the rest is final. Each becomes either a test the builder writes and then must keep passing, or a sealed check the lead keeps back
7. Evaluation plan: what the lead keeps sealed
8. The demo script
9. Risks from the pre-mortem, with mitigations
10. Calls made by Rafi and the lead, and what is left to the builder

## Reviews, in order

1. **Builder check:** a fresh subagent with superpowers' builder-check prompt reports the questions it would still need answered before it could plan the build.
2. **Fresh reviewer:** a fresh subagent gets "another team's design for <event>", the rules sheet, the rubric and the doc, and returns at most 10 findings ranked by severity.
3. Fix what holds up, then run **critic gate 2**.
4. **Rafi approves.** Record it in PROJECT.md.

## Plan

- The lead writes the plan with superpowers:writing-plans. On big projects, the builder may draft it from the design and the lead reviews it.
- Each task lists the files it touches, its acceptance check, the verify command, its dependencies and what is out of scope.
- The first task is the riskiest integration, not scaffolding.
- Each milestone's acceptance tests are written by the builder in that milestone's first task, from the design's checks, and reviewed by the lead. Once accepted, they get frozen (build-and-review.md). Nothing is frozen for features that don't exist yet.
- Review the plan with a fresh subagent, then run a pre-mortem on it: "The deadline passed and this build wasn't done. Why?"
- Critic gate 3 when the run's size includes it.
- Save it as `notes/plan.md`. Design and plan stay in `notes/` (gitignored) unless Rafi wants them public.
