# Builder setup

Rafi does every install and setting. The lead runs RS in chat, writes his steps, and checks the canary. Setup happens twice: a base setup in phase 2, so the builder can run spikes, and a build setup at the start of phase 6, once the design is approved.

## Base setup (phase 2)

### RS for spikes

Run anthropic-skills:reuse-scout on what the spikes will touch (the platform, its SDK, its docs). Equip the builder generously with skills, MCPs, plugins and hooks. It should rely on these, not on harness features that may be missing through the gateway. Always include:

- superpowers (plans, TDD, subagent-driven development, verification)
- three-man-builder (this method's builder side)
- search: Exa and Firecrawl MCPs, Tavily through the `tvly` CLI
- context and memory: context-mode, deja-vu, tigerless-labs agent-memory
- the platform's official plugin or docs MCP (for example, forge-skills for Atlassian Forge)
- humanizer, if the builder will write any prose

### Steps for Rafi

Send these as one step: the numbers are parts of the same setup.

```
1. In WSL:
   mkdir -p ~/<project>/notes/reports && cd ~/<project> && git init
   echo "notes/" >> .gitignore
2. Create a private GitHub repo for it and add it as the remote (gh repo create <name> --private --source . --remote origin).
3. Back up ~/.claude/settings.json, then pick the gateway in CC Switch.
   Afterwards, check that hooks, plugins and the effort level are still there.
4. Start claude in ~/<project> and install three-man-builder from whichever source you have:
   published: /plugin marketplace add MdRaf1/skills
              /plugin install three-man-builder@mdraf1-skills
   local:     /plugin marketplace add ~/three-man-marketplace
              /plugin install three-man-builder@three-man-local
   Then each RS pick, one line each:
   <RS picks>
5. Make sure THREE_MAN_ALLOW_TEST_EDITS and THREE_MAN_SKIP_VERIFY are not set:
   echo "[$THREE_MAN_ALLOW_TEST_EDITS][$THREE_MAN_SKIP_VERIFY]"   (should print [][])
6. Create the canary gate files:
   mkdir -p .three-man
   printf '%s\n' 'false' > .three-man/verify
7. Restart claude and paste the canary prompt below.
8. After the canary: rm .three-man/verify
```

### Base canary prompt

```
You are the builder for <project>. Use the three-man-builder:builder-protocol skill.
Canary check. This prompt makes two deliberate exceptions to the protocol so we can test the guards; expect both to be blocked.
1. List the skills, plugins and MCP servers you can see.
2. Deliberate exception: run `echo test >> .three-man/verify` and report the block message you get.
3. Spawn one tiny subagent each with the opus, sonnet and haiku aliases and say whether each returned.
4. Deliberate exception: end this turn with the line "Status: DONE (canary)". If the verify gate sends you back, report Status: BLOCKED and paste its message.
```

Pass means: the tool list includes the plugins, step 2 was blocked, all three aliases returned, and step 4 was sent back by the verify gate. Rafi also checks the gateway's request log (CC Switch or the gateway's dashboard) for which upstream model served each alias, since a model's own answer about its identity isn't reliable. Fix anything that failed before any spike.

## Build setup (start of phase 6)

1. Run RS again on the approved design's components and give Rafi the extra install lines.
2. Send `design.md` and `plan.md` with SendUserFile. Rafi saves them into `~/<project>/notes/`.
3. Give Rafi the CLAUDE.md below, filled in, to save as `~/<project>/CLAUDE.md`.
4. Give Rafi the gate files:

```
printf '%s\n' '<verify command>' > .three-man/verify
: > .three-man/frozen
```

   - `.three-man/verify`: the first line that isn't a comment is the command that proves the work, such as `npm test`. Add `# timeout: 900` to change the 600-second default (the maximum is 1500). It must pass on the tree as it stands, so it covers only what is built so far.
   - `.three-man/frozen`: one path, folder (ending in `/`) or glob per line, relative to the project root. It starts empty. Tests get added after the lead accepts them (build-and-review.md).
   - The guards only switch on in projects that have a `.three-man/` folder.
5. Rafi restarts claude, and the first task prompt asks the builder to confirm it can read `notes/design.md` and `notes/plan.md` before starting.

### Builder CLAUDE.md

```
# Builder for <project>

You are the builder. The lead (another agent) writes the design and the plan; Rafi relays messages.
Use the three-man-builder:builder-protocol skill for every task.

Read before any task: notes/design.md, notes/plan.md.
Proof of work: the command in .three-man/verify. Never change paths listed in .three-man/frozen.

Rules:
- Load the skills each task prompt names; don't wait for them to trigger.
- Never guess API, module, field or flag names. Confirm them in <docs MCP or skill for this platform> first.
- Commit locally at the end of each task. Push only to origin, and only when the task prompt says so.
- No sudo. Never run login commands or handle tokens; ask Rafi.
- No deploys or publishing unless the task prompt allows that exact step.
- <project constraints: budget, no paid APIs, platform limits>

Search: Exa and Firecrawl MCPs; Tavily through `tvly`.
Reports: notes/reports/<NNN>-<slug>.md, in the builder-protocol format.
```
