# Rules and recon (phase 1)

## Rules sheet

Read the official rules page yourself, in Chrome where it needs a browser. For each line, quote or link the clause and tag it. The sheet goes at the top of PROJECT.md.

| Field | What to capture |
|---|---|
| Deadline | Organizer's timezone and Dhaka time |
| Eligibility | Country, age, student status, team size, whether existing projects are allowed |
| Pass/fail stage | Theme fit, required APIs or platform, install or demo link, "functions as depicted" |
| Criteria | Names, weights, the tie-break order |
| Judging | Stages, who judges, what they test |
| Required assets | Video (maximum length, platform, visibility), repo (public?), README, screenshots, form fields |
| AI and originality | AI use rules, disclosure, new-work windows, IP and licence terms |
| Prizes | Tracks, bonus prizes, whether they stack with main prizes |
| Winner checks | Identity, role in creating the entry |
| Disqualifiers | Anything that ends an entry |

## Truth rules

- **Verified:** read in a primary source in this session. **Likely:** a secondary source. **Unverified:** everything else.
- Never fill a gap from memory. Write "unknown" and say how to find out.
- Names collide. Confirm a judge, company or product is the right one before using it.
- Prefer organizer and sponsor pages over aggregators and SEO posts. Tell research subagents the same.

## Calibration set

From the last edition's gallery, or the closest similar event, make 10 to 20 cards of winners and non-winners. Each card holds the title, a one-line pitch, the tech used, what the video showed and the result. The judge panel uses them for calibration (evaluation.md), and the idea funnel uses them to see what already won and what is crowded.

## Sponsor and judges

- What the sponsor is pushing this year: new APIs, bonus tracks, launch posts, organizer blog posts. An entry that showcases it scores on use of technology.
- Judges: public bios only, never scraped profiles. Where a judge has no public footprint, use an archetype tagged `[Synthetic]`.

## Base rate

Use last edition's numbers: participants, submissions, prizes. Bonus tracks are usually less crowded than main prizes. Write it as:

`Odds estimate: <n in m> for <prize> (source: <link>, <tag>)`

This is the only number ever quoted as odds.

## Branches

### Sponsor hackathon

- Design for the pass/fail stage first: it installs, it works, it uses the required tech.
- Criteria are usually balanced. Maxing one at the cost of the others is a common way strong entries lose. Give the tie-break criterion extra care.
- The video is often the first and sometimes the only thing judges see.
- Winners get checked on their role in making the entry, so keep the decisions log, and Rafi must be able to explain every major call.
- Judges try unexpected inputs and ask how AI was used. Some ask whether someone could rebuild the project with one prompt, so depth beats surface polish.

### Job or internship take-home

- Ask Rafi to connect the career-ops folder. Read the employer's posted rules, AI policy, time expectation and deliverables before deciding anything.
- Scope to the expected effort and say what you'd do next with more time.
- For AI roles, build the evaluation harness before the main logic.
- Write down the tradeoffs and decisions. Test the edge cases. Record a walkthrough if they ask for one.
- The defence call can matter more than the code. Rafi makes the key calls himself and drills the Q&A (presentation.md).
- Reviewers tire of identical, generically polished AI submissions. Specific, defended decisions stand out.

### Open-source program (GSoC and similar)

- Read the org's AI policy and CONTRIBUTING file first and quote them in the rules sheet. Some orgs ban AI in proposals, in code, or both.
- Rafi writes the proposal and PR descriptions in his own words. The lead gives feedback only as far as the policy allows.
- Mentors choose people they have worked with. Early, small, merged PRs and real conversation beat a big proposal.
- The builder helps Rafi understand the codebase, reproduce bugs and run tests. Rafi writes, or fully understands and tests, every line he submits.
- Disclose AI assistance the way the project asks, for example an `Assisted-by` trailer.

### Other applications that need a project

Treat it as a take-home. Build the rubric from the posting: the skills it names, the seniority, the product.
