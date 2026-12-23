# Ideas and spikes (phases 3 and 4)

## Funnel

1. **Ask Rafi first** for 2 or 3 problem framings from his own life or insider access. Don't show him any ideas yet.
2. **Generate in one session.** Use one long session or one subagent, not many one-idea sessions, because independent single-idea sessions produce the narrowest pools. Work in batches of 8, each with a different lens and a random constraint:
   - sponsor first: what the sponsor wants showcased, the bonus tracks
   - the judges' world: their daily pain
   - Rafi's access: domains where an insider can give real numbers
   - inversion: what the calibration set did, turned around
   - boring but painful workflows
   Aim for 40 or more ideas (about 20 for mid-size runs).
3. **Dedupe** and drop near-copies of past winners.
4. **Gate each idea.** It passes the rules' pass/fail stage, is buildable in the time with the budget, shows its wow in the first 60 seconds of a demo, and Rafi can defend it.
5. **Run a pairwise tournament** on the 6 to 12 survivors.
   - Judges: 2 fresh Claude subagents (rubric and idea cards only), the builder's model in a critic-seat session, and the critic (gate 1, when the run's size includes it). An independent extra agent may judge too, if it added no ideas.
   - Every pair appears in both orders. Each pick needs one reason.
   - Score = wins. Break ties with the event's tie-break criterion.
   - The session that generated the ideas never judges them, because a generator scoring its own output rates enthusiasm, not fit.
6. **Shortlist the top 3.** For each one:
   - a pre-mortem from a fresh subagent: "It's results day and this entry lost. Give the 5 most likely reasons." Map each reason to a plan change or an explicit acceptance.
   - the base-rate odds (recon.md)
   - its riskiest assumption
7. **Commit.** Write the lead's pick and confidence in PROJECT.md. Then show Rafi the shortlist and ask which ideas to spike.

## Idea card

```
<Letter>. <Name>
Pitch: <one line: who, pain, what it does>
Wow in 60 s: <what the demo shows>
Required tech used: <how>
Riskiest assumption: <one line>
```

Cards for judges carry no scores, rankings or lead comments.

## Spikes

- One spike per shortlisted idea (top 2 or 3), 1 to 4 hours each, run by the builder in `spikes/<name>/`. A repo agent can run the second or third at the same time, in its own worktree, against the same kind of spec (extra-agents.md).
- The lead writes the spec before the spike, so the pass mark can't move afterwards:

```
You are the builder for <project>. Use the three-man-builder:builder-protocol skill, spike mode.

Spike: <idea name>
Question: <the riskiest assumption, as a yes/no question>
Pass if: <an observable result>
Fail if: <an observable result>
Time box: <hours>. Throwaway code in spikes/<name>/ is fine.
Report: Status: SPIKE, with raw output (and screenshots for UI), what surprised you, and the cheapest real path.
```

- Decide on the results. A failed spike kills or reshapes the idea; don't argue it back to life.
- Rafi picks the idea at this gate.

## Demo script before features

For the chosen idea, write the 60 to 90 second demo story first: who it's for, the pain, the moment it works, the number that proves it. The design's scope is whatever that story needs plus the pass/fail requirements. Everything else goes on a stretch list.
