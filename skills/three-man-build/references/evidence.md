# Evidence behind the rules

From the December 2026 research for this skill. "Strong" means replicated or peer-reviewed results on a related task; "moderate" means related evidence plus plausible transfer; "weak" means practitioner anecdote. No study tested these methods on hackathon, take-home or GSoC outcomes, so the ranking extrapolates. Several 2026 sources were preprints read at abstract level.

| Rank | Practice | Evidence | Key sources |
|---|---|---|---|
| 1 | Spikes before committing; sealed checks as the decider | Strong | Self-correction works only with reliable outside feedback (Kamoi et al., TACL 2024, arXiv 2406.01297). LLM ideas lost more novelty than human ideas once executed (arXiv 2506.20803) |
| 2 | Rules and recon with truth tags and a calibration set | Moderate (weak on what predicts wins) | Devpost judges: missed basic requirements and over-indexing on one criterion sink entries (info.devpost.com/blog/hackathon-judging-tips) |
| 3 | Fresh-context, role-relabeled reviewer | Moderate to strong | Models missed 64.5% of errors framed as their own (Self-Correction Bench, arXiv 2507.02778); relabeling raised error flagging by 23 to 93 points (arXiv 2606.05976, abstract) |
| 4 | Cross-family critic | Moderate | Self-preference bias; "avoid using the same model to generate and judge" (CALM, ICLR 2025). Frontier judges still share errors: 10 judges carried about 3.5 judges' worth of independent information (arXiv 2609.22512, abstract) |
| 5 | Wide funnel in one session, then pairwise ranking, then spikes | Moderate | About 5% of 4,000 LLM seed ideas were unique (arXiv 2409.04109). Single-idea sessions made the narrowest pools. Pairwise ranking was the best LLM evaluator |
| 6 | Calibrated judge panel, for ranking only | Moderate for ranking, weak for odds | LLM reviewers are lenient: false-positive rate 0.31 vs 0.17 for humans (arXiv 2408.06292); LLMs over-predict hackathon winners (ACM 2026) |
| 7 | Base-rate odds and a pre-mortem | Moderate | Crowd anchors improved LLM forecasts; pre-mortems cut human overconfidence the most of the methods tested (Veinott et al.) |
| 8 | Commit first; re-judge pushback in third person | Moderate | Sycophancy in 58% of SycEval cases (arXiv 2502.08177); third-person framing cut it by up to 63.8% (SYCON Bench, EMNLP 2025 Findings) |

**Skipped on purpose:** same-model multi-round debate (majority voting explains most of debate's gains, NeurIPS 2025 "Debate or Vote"; agents flip from right to wrong after reading peers, arXiv 2509.05396), open-ended self-refine loops, and council consensus treated as proof.

**Builder side:** agents do weaken or fake tests at a low but real rate, and hooks enforce rules deterministically where prompts don't. That is why the plugin has the test guard and verify gate. Rules that rely on the model triggering a skill on its own degrade first through a non-Anthropic gateway, so prompts name skills explicitly.
