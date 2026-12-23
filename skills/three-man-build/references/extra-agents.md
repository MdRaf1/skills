# Extra agents

The core four (Rafi, lead, builder, critic) are on every project. Some projects also have extra agents: none, a few or many. They widen the search and split the work. No gate or deadline may depend on one.

## Two kinds

| Kind | Meaning |
|---|---|
| **Repo agent** | Can open the project repo and its files |
| **Independent agent** | Can't. It sees only what Rafi pastes or uploads |

Each agent is one or the other. A project may have only repo agents, only independent agents, or some of each. A tool that comes in two versions (one with access, one without) is two agents.

## Asking about them

Ask once per project, in phase 0:

> Besides the builder and the critic, which extra agents do you have for this project? For each one: a short name, its model family, and whether it can access the project repo (yes or no). Reply "none" if there aren't any.

- If Rafi leaves out the family or the access for an agent, ask for that before giving it a job.
- If he can't name the family, ask only whether it differs from the lead's, the builder's and the critic's. Record "undisclosed, new" or "undisclosed, same as <seat>".
- If he brings in a new agent mid-project, ask the same two things about it.
- Record the answers in the Extra agents table in PROJECT.md. They hold for this project only. Never save them to memory or the playbook, and never carry them over from another project.
- **Rafi declares when he loses an agent.** Don't ask whether agents are still available. Until he says otherwise, a listed agent is available.

## When Rafi says an agent is gone

1. Mark it "gone" with the date in PROJECT.md.
2. List its open job and any unmerged branch.
3. Give the job to another agent, a Claude subagent or the builder, or drop it. Say which in one line.
4. Judge an unmerged branch by its last report and diff. Don't merge work nobody has reviewed.

## Jobs by phase

| Phase | Repo agent | Independent agent |
|---|---|---|
| 1 Recon | Read the sponsor's or org's sample repos | Research one question or source each |
| 3 Ideas | None | Add a batch of ideas under one lens; judge pairs, if it added no ideas |
| 4 Spikes | Spike the second or third idea while the builder spikes the first | None |
| 5 and 6 Design and plan | Check the plan against the code or the platform's real API | Extra fresh review, only if it's a new family |
| 6 Build | Review one area of a milestone (security, performance, accessibility); build a separable piece on its own branch | Look up a blocker; review code from an uploaded zip |
| 7 Evaluate | Clean-install test, break-it testing, run sealed checks in a fresh session | A judge panel seat |
| 8 Present | Check every README command and claim against the code | Read the README or watch the video cold, then say what the project does |

## Rules

1. **One job per agent, with a stated output.** Two agents share a job only when independent answers are the point, as in idea pairs and the judge panel.
2. **Family decides the kind of job.** Judging and reviewing go to a family no core seat has, where possible. An agent from a family already in the crew is better used for legwork: research, install tests, separable builds.
3. **Never vote.** Check each finding against the code, rules or sources, however many agents agree. Models share many of their mistakes.
4. **Only the builder changes the main branch.** A repo agent works read-only, or in its own branch and worktree. The lead reviews its diff, and the builder merges it and runs the verify command.
5. **No agent reviews or judges its own work.**
6. **Repo agents aren't blind.** They can read the design and past reports. Give blind jobs to independent agents, or to a repo agent in a fresh session outside the project folder with only the pack.
7. **Sealed checks stay sealed.** An agent that runs a round builds nothing afterwards.
8. **Two or three extras per step by default,** because Rafi relays every message. Go higher only when the work splits cleanly and his relay time is worth it. In runs under a day, use one or two, for the clean-install test and a cold read.
9. **Check sharing limits first.** Take-home materials, private data and some org policies may not be shared with other AI services. If the rules sheet doesn't settle it, ask Rafi before sending. Never send secrets.
10. **Extras don't replace the critic.** The critic gates run as planned. If the critic is ever unavailable, an independent agent from a new family is a better stand-in than the builder's model.

## Prompt: repo agent

Rafi creates the worktree first if the job writes code: `git -C ~/<project> worktree add ../<project>-<agent> -b extra/<agent>-<job>`.

```
You are helping on <project>. Another agent is the main builder; you have one job.

Job: <one line>
Work in: <read-only in ~/<project> | ~/<project>-<agent>, branch extra/<agent>-<job>>
Read first: <files>
Do: <steps>
Do not: change main, push, deploy, install with sudo, edit .three-man/ or anything it lists as frozen, weaken a test, or handle tokens.
Never guess an API or flag name; check the docs and say where.
Time box: <hours>.

Report:
Status: DONE | PARTIAL | BLOCKED | QUESTION
What you did or found, most important first.
Evidence: each command with its raw output, or file and line.
Could not check: <...>
```

If the three-man-builder plugin is installed for that agent, tell it to use `three-man-builder:builder-protocol` and shorten the prompt.

## Prompt: independent agent

One self-contained file or paste, because it has no other context. For reviews and judging, use the critic's base prompt and pack rules (critic.md). For research:

```
Answer one question for a project team: <question>
Why it matters: <one line>
Look in: <source types>. Prefer primary sources from <date> onwards.
Return at most 10 findings. For each: the claim, the link, the date, and whether you read it in the primary source.
Say "not found" where you found nothing. Don't fill gaps from memory.
```

Tag what comes back as Likely or Unverified until the lead has opened the source.
