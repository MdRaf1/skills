# Evaluation (phase 7)

## Sealed checks

- The lead writes them (as plain check files or scripts) from the design's acceptance checks plus cases the builder never sees: edge cases, messy realistic inputs, a judge's likely first clicks.
- Keep them in Drive under `three-man/<project>/sealed/round-<n>/` until the run, never in the builder's repo or anywhere the build session reads.
- To run a round, the lead sends the round's files. Rafi saves them in a temporary folder outside the project, such as `/tmp/sealed-<n>/`, starts a fresh builder session there (never the main build session) and pastes:

```
You are running sealed checks. Use the three-man-builder:builder-protocol skill, eval mode.
Run the checks in this folder against the build at ~/<project>. Change no code in either folder.
For each check: its id, the command, PASS or FAIL, and the raw output.
Print the report; don't write it to the project.
```

- After the report, Rafi deletes the temporary folder.

- A round is spent once its results are seen. Don't tune to it. Write a fresh round for the next measurement.
- Feed back failure categories to the main builder, not the sealed cases themselves.
- For benchmark-style projects that grade AI outputs: grade blind against sealed keys. An AI judge may grade bulk rows only after its agreement with Rafi's grades is measured on a fresh sample, and the write-up states that rate.

## Judge panel

Its purpose is to rank variants and find the weakest criterion. It does not predict odds.

1. **Rubric:** the event's exact criteria and weights, with the pass/fail stage as a gate.
2. **Personas:** 3 to 5 from recon (public bios or archetypes tagged `[Synthetic]`), plus a busy generalist who gives the entry three minutes.
3. **Seats:** 2 or 3 fresh Claude subagents (one persona each, one artifact per call) and the builder's model in a critic-seat session. The critic joins at gate 5. Independent extra agents may take a persona each, a new model family first.
4. **Calibrate once per event.** Give the Claude judges 4 to 6 blind cards from the calibration set. If they rank them wrong, adjust the personas once and retry. If they're still wrong, mark the panel "low confidence" in PROJECT.md.
5. **Judge prompt rules:** score each criterion 1 to 10 (7 = strong entry, 9 or more = would win); when torn, give the lower score; cite evidence for each score. No access to the plan or the lead's notes.
6. **Round types:**
   - adversarial: find what makes it lose
   - blind: fresh judges with no history
   - verify-fixes: after every fix pass, because fixes cause regressions
   - newest surface: only what changed
7. **Recompute the weighted totals yourself.** Don't trust a judge's arithmetic.
8. **Fact-check every finding** against the build before fixing it. Log non-issues so the next round doesn't flag them again.
9. **Stop rule:** when two rounds in a row each raise the weighted total by less than 0.2, stop polishing. Look for real-world signal instead: a practitioner's quote given with permission, a real user trying it, a third-party check.
