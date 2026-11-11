# Direction review: retain FGD with matched DFT

2026-11-11. **No self-switch proposed or executed.** FGD remains the main gated arm; DFT remains mandatory. Literature evidence makes the no-X control essential but cannot satisfy the user's paired empirical switch criteria. Phase R's registered extension and both F0 arms are unfinished.

| V.6 criterion | Score /3 | Current evidence or missing result |
|---|---:|---|
| Gate evidence | 0 | Neither arm has F0.1 or G-F1 results. |
| Effect versus main arm | 0 | No paired trained FGD/DFT comparison. |
| Pareto / copy-X | 0 | Prospective protocol exists; no scored frontier or arm comparison. |
| Novelty versus prior work | 2 | Full-text AudioGAR/PGSR/TVT and audio precedents read; narrow claim and limitations in RESEARCH_v22. Novelty of a successful SC203 result remains unproved. |
| Compute / feasibility | 1 | Matched local adapter contracts pass; new DFT remote runtime, measured training schedule and fresh quota are missing. |
| Red-team evidence | 1 | Objections and falsifiers are specified; no empirical rebuttal. |
| **Total** | **4/18** | **FAIL; several criteria below 2.** |

Remaining evidence: common pinned train-only scoring, independent stage gates, paired superiority with tolerances, strict matched-Mel blend comparison, at least two seeds and at least 15/19 type robustness. No descriptive codec or official-test number substitutes for these. If DFT alone passes F0.1, continue only its authorized F1 control branch; do not relabel it the main method until V.6 passes.

Cost to obtain evidence remains an estimate: up to 8 allocated T4-hours per F0 arm and approximately 60 total F1 T4-hours are user ceilings, not runtime measurements or available quota. Fix a common feasible schedule only after per-arm profiling; include setup, every allocated GPU, checkpoints and scoring. Current literature/doc work uses zero GPU. No resource reservation or spending follows from this proposal.

Keep FGD, DFT, fixed M1/B1-0, low-band fusion, X/S/Cv and the blend curve as reported comparisons according to the reached stage. Keep all frozen data, runtime and scientific gates. A future switch requires a new evidence-backed proposal commit and exactly one subsequent authorization entry referencing that commit; this document is not that authorization.
