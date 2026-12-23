---
name: "recommendation-letter"
description: "Brief a referee, review a referee's finished recommendation letter against programme rules, and draft one only when the referee asks for a draft to edit, sign and send."
---

# Recommendation letter helper and reviewer

A recommendation letter is the referee's own statement. The applicant and Claude never sign it, never send it in the referee's name and never present a draft as the referee's words. This skill helps in three honest ways.

## 1. Referee brief (default)
Give the referee one page they can use to write quickly:
- The programme, scholarship, deadline and how the letter is submitted.
- What the programme asks the letter to cover, quoted from its page.
- Facts the referee can confirm: courses taken with them, grades, projects, dates, student ID if used.
- The applicant's plan in two sentences, matching the motivation letter.

## 2. Review a finished letter
Check and report, without editing the referee's words:
| Check | Passes when |
|---|---|
| Letterhead and signature | Official letterhead, signature, name, title, department, contact details |
| Date and addressee | Dated; addressed to the committee or "To whom it may concern" if allowed |
| Relationship | Says how and for how long the referee knows the applicant |
| Specific evidence | At least one concrete example or grade |
| Consistency | Facts match the CV and letters |
| Programme rule | Number, format and language as the programme asks |
If a fact is wrong, tell the applicant so they can ask the referee to correct it.

## 3. Draft only on the referee's request
Only when a referee asks the applicant for a draft:
- Write from facts the referee can confirm, in plain, measured language: relationship and duration; performance with numbers; one or two concrete examples; character shown through behaviour; a clear recommendation for the named programme.
- Mark the file "DRAFT for [referee name] to edit, put on letterhead and sign".
- Avoid superlatives the referee cannot back unless they supplied the figure.
- Never forge a signature, letterhead or email, and never submit the letter yourself.

## Finish
Run the humanizer skill on drafts and briefs, if available, back up to the applicant's backup folder, if they keep one, and report what was prepared and what waits on the referee.

## After the work: offer to improve this skill

Do this once, only when the work is fully complete and the user is satisfied. If the user asked for changes or corrections that would help other people too, say in one or two sentences what this skill could do better and ask whether they want to suggest it as a pull request to https://github.com/MdRaf1/skills. If there is nothing general to learn, say nothing. If two of these writing skills were used, make one offer. Never delay or hold back the work for this.

If they say yes:
1. Write the change as a general rule for `skills/recommendation-letter/SKILL.md`. Keep all personal information out of the change, branch name, commit message and pull request text: no names, contact details, dates, grades, schools, employers, programmes, file names, or wording copied from their documents or messages.
2. Show the exact change, title and description, and say that the pull request will appear publicly under their GitHub account. Wait for their approval.
3. If GitHub tools or `gh` are available, open the pull request from a fork or a new branch in a fresh temporary folder, never from the user's own project. Otherwise give them the text and this link, where GitHub lets them propose the edit: https://github.com/MdRaf1/skills/edit/main/skills/recommendation-letter/SKILL.md

If they say no, drop it. Once the pull request is open or declined, this skill's work is done. The repository owner decides whether to merge, change or close it; do not follow up or merge it.
