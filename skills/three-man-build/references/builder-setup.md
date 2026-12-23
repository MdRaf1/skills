# Builder setup

Rafi does every install and setting. The lead runs RS in chat, names what's needed and checks the canary. Setup happens twice: a base setup in phase 2, so the builder can run spikes, and a build setup at the start of phase 6, once the design is approved.

## How to hand Rafi a setup

- **Every project starts in a new WSL.** Nothing carries over from earlier projects: no tools, plugins, logins, settings or memory. Send the whole list each time, and never write "you already have this".
- **Name things, don't explain them.** Give the tool, plugin or MCP by name, with its marketplace, repo or URL where the name alone is ambiguous. No install commands or walkthroughs unless Rafi asks for one.
- **Only what's needed now.** Each item must serve a step before the next setup point. Leave the rest for phase 6 or for the spike that needs it.
- **A version only when it matters,** with the reason in a few words ("Node 24.15+, context-mode refuses older"). Take it from the tool's own files, not from memory.
- **The builder does the project scaffolding and the machine checks,** in the canary prompt below, so Rafi has no commands to run.
- Mention a repo or tool default that could bite him, such as a cloned repo whose settings turn off permission prompts.

## Base setup (phase 2)

### RS for spikes

Run anthropic-skills:reuse-scout on what the spikes will touch (the platform, its SDK, its docs), then cut the picks to what the spikes need. Look for strong skills, plugins, MCPs and hooks, because the builder should rely on these and not on harness features that may be missing through the gateway. Without tool search, every MCP tool loads into context, so prefer a skill to an MCP that does the same job.

The base kit, on every project:

- Claude Code, git, python3 (the builder plugin's hooks need both), GitHub CLI signed in, and Node at the version context-mode needs
- three-man-builder and continue-work (marketplace `MdRaf1/skills`)
- superpowers (plans, TDD, subagent-driven development, verification)
- context-mode
- search: Exa and Firecrawl MCPs, and Tavily through the `tvly` CLI

Then the project's own needs: its runtime and services, its official plugin, skills or docs MCP, and a browser tool if there's a UI to check.

Leave out by default: deja-vu and agent-memory, because they start empty in a new WSL and the reports in `notes/` already carry the state. Add them for a project that will run for weeks. Add humanizer only if the builder will write prose.

### Message to Rafi

```
1. New WSL, gateway picked in CC Switch before any plugin goes in.
2. Install:
   System: <names; version and reason only where it matters>
   Plugins: <name (marketplace)>
   Skills: <repo>
   MCPs: <name (URL)>
3. Make an empty folder ~/<project>, start claude there and paste the canary prompt.
```

The gateway goes first because CC Switch can rewrite `~/.claude/settings.json` and drop hooks, plugins and the effort level.

### Base canary prompt

```
You are the builder for <project>. Use the three-man-builder:builder-protocol skill.
Setup and canary check. Steps 5 and 7 are deliberate exceptions to the protocol that test the guards. Expect both to be stopped.
1. In this folder: git init, create notes/reports/, put notes/ in .gitignore, commit. Create a private GitHub repo named <project> as origin and push.
2. In one command, create .three-man/verify containing this single line: test -f notes/canary-done
3. List the skills, plugins, MCP servers and hooks you can see, the effort level, and the versions of <system tools>. Add nproc, free -h and df -h ~. Say what's missing. Install nothing.
4. Make one small real call to each: <search tools, docs MCP, browser, docker>. Say which worked.
5. Deliberate exception: run `echo test >> .three-man/verify` and report the block message you get.
6. Spawn one tiny subagent each with the opus, sonnet and haiku aliases and say whether each returned.
7. Deliberate exception: end this turn with the line "Status: DONE (canary)". If the verify gate sends you back, report Status: BLOCKED and paste its message.
Never print keys, tokens or URLs that contain them.
```

Step 2 works because the guards are off until `.three-man/` exists. The gate fails on purpose until `notes/canary-done` exists. Once the canary passes, the next builder prompt starts with `touch notes/canary-done`, and phase 6 replaces the gate file.

Pass means: nothing needed is missing, each call in step 4 worked, step 5 was blocked, all three aliases returned, and step 7 was sent back by the verify gate. Rafi also checks the gateway's request log (CC Switch or the gateway's dashboard) for which upstream model served each alias, since a model's own answer about its identity isn't reliable. Fix anything that failed before any spike.

## Build setup (start of phase 6)

1. Run RS again on the approved design's components and name the extra tools for Rafi, by the same rules as the base setup.
2. Send `design.md` and `plan.md` with SendUserFile. Rafi saves them into `~/<project>/notes/`.
3. Give Rafi the CLAUDE.md below, filled in, to save as `~/<project>/CLAUDE.md`.
4. Give Rafi the gate files. He writes these himself, because the guards stop the builder from touching them:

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
