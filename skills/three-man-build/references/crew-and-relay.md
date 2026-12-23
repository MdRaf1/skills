# Crew and relay

## Phase 0: intake

Collect these before any research. Ask only for what you can't find yourself, one question at a time.

- **Target:** link, type (hackathon, take-home, open-source program, other), what has to be submitted.
- **Deadline:** in the organizer's timezone and in Dhaka time. Plan to submit a few hours early.
- **Budget:** $0 unless Rafi says otherwise. Note whether paid tools, paid AI inside the product, or a card on file are allowed.
- **Rafi's time:** hours per day he can give.
- **Insider access:** people Rafi can ask for real domain numbers or quotes, and whether they may be quoted.
- **What winning means:** a prize, an interview, a merged PR, a portfolio piece.
- **Extra agents:** which ones he has for this project, each one's model family, and whether it can access the project repo. The question to ask is in extra-agents.md.
- **Size:** from the sizing table in SKILL.md.

Then create the Drive folder `three-man/<project>/`, open `PROJECT.md` from the template, and read `three-man/playbook.md`.

## Message to Rafi

```
<the next action, one line>

Phase N of 9: <name>. <what just finished, one line>

1. <step> (about X min)
2. <step>

Next: <exactly what to paste back or reply>
```

- One step per message. The numbered lines are parts of that one step (one setup list, one paste, one decision). Then stop and wait for his reply.
- Give time estimates in minutes or hours, for whoever does the step.
- Errors: state the cause and the fix, without alarm words.
- Only hand him what must be pasted, installed, recorded, typed under his name or approved. Do the browser steps yourself.
- For installs, give names only (builder-setup.md). He knows how to install things and will ask if he wants steps.

## Builder prompts

- One code block Rafi can paste as is.
- First line: `You are the builder for <project>. Use the three-man-builder:builder-protocol skill.`
- Name every skill the task should use. Through Rafi's gateway, skills may not trigger on their own and tool search doesn't work.
- List the files to read first, the tasks in scope, what "done" means (with commands), the frozen paths, the stop-and-ask triggers and where the report goes.
- Never put a token, key or password in a prompt.

Templates: build-and-review.md (tasks), ideas-and-spikes.md (spikes), builder-setup.md (canary), evaluation.md (sealed runs).

## Files for the builder

The lead can't write into WSL. Send each file the builder needs (design, plan, fixtures) with SendUserFile and tell Rafi exactly where to save it, for example `~/<project>/notes/design.md`.

## Reading what the builder wrote

The builder writes each report to `notes/reports/<NNN>-<slug>.md` and prints it. Rafi pastes the printed text. If Rafi has connected the project folder through the desktop app, read the report file and code directly instead.

## Critic relay

1. Build the pack (critic.md) and send it with SendUserFile.
2. Tell Rafi: "Open a new chat with the critic, upload this file, and send: Follow the instructions at the top of the file."
3. Rafi pastes the reply back. Triage it (critic.md) before anything changes.

Use a new critic chat for every gate, so earlier gates don't color its view.

## Extra agents

One job per agent, one block or file per job. Name the agent in the message to Rafi so he knows where to paste it. When several run at once, send all their prompts in one step, each labelled with the agent's name, and ask him to paste the replies back together. Details: extra-agents.md.

## Writing under Rafi's name

- If career-ops is connected, load his voice rules from it. Otherwise ask him to connect it before writing employer-facing copy.
- Run every piece through humanizer.
- Honesty rule: never invent anything; don't volunteer what he lacks (clients, users, usage numbers); lead with what he did.
- Rafi types or pastes and submits it himself.
- Exception: where a policy says the text must be his own (many open-source proposals and PR descriptions), the lead neither drafts nor humanizes it. It gives feedback as questions and pointers, only as far as the policy allows.
