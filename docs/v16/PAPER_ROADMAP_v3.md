# Paper roadmap v3 — conditional on the B1 evidence

Updated 2026-11-08 19:28Z. This is a work plan, not a completed-paper or acceptance claim. D1 is already pushed at `7e97845e`; the four-page PDF and its review receipts remain unchanged. Work continues until 2026-11-09 13:00Z unless a real root STOP is present.

## Verified starting point

Run1400 is the main checkpoint reproduction; R2-alt474 is the device/pipeline control. All 5,600 run1400 WAVs and 256 validation WAVs are verified. Fifteen new full-text sources satisfy the reading requirement; B1's direction rubric is 14/21, below the requested 15/21. No B1 score, learned pilot, selected configuration, or method win is available. Alignment and external KL parity remain unresolved, and the proposed amendment is pending user approval. An unanswered request does not change these gates.

The validation cache has 64 distinct official-val sources, only single EQ/Dynamics examples. It cannot support reliable routing for all 19 labels or combinations. Any future selection must report coverage, source-fold sizes and variance; unseen routes retain S. Test data cannot fill the selection gap.

## Ordered work and resource conditions

| Stage | Deliverable | Earliest window / prerequisite | Resource limit |
|---|---|---|---|
| B1 technical audit | Explain timing and numeric discrepancies; preserve original FAILs | Continuing 09 Nov; amendment only on explicit approval | CPU, existing baseline/validation audio |
| Fixed B1 experiment | B1-0/B1-C, all comparators, full breakdowns, source CIs, Holm, PQ/FAD and target guard | Technical gates satisfied or explicitly amended; no test selection | No new inference GPU needed; metric runtime unmeasured |
| Validation selection | Source 5-fold CV, Optuna at most 150 total trials across 5 seeds, fANOVA/PED-ANOVA | G-R complete and Step0 permitted; clear infeasibility if guards cannot be met | Existing val cache; no automatic extra T4 launch |
| Single selected test | Committed FROZEN_SELECTION_v16 then one full test score | Only after a validation-selected configuration exists | No test-driven changes or retries of configurations |
| C partial oracle | Known stable-EQ inverse with normalization limitations, official val only | Core waiting; evaluator gate permits scoring; predefine exclusions/level assumptions | CPU; no claim of full oracle from incomplete metadata |
| B1-learned pilot | At most 5M parameters; official train; test ideal-latent/real-S mismatch on val | Core done/waiting, research recommendation supports training and all gates permit | F4 authorizes at most 2 extra T4-h on lquangnhtt; ledger/intent first |
| B2 | Design completed; training conditional on B1-learned beating B1 on val | No B2 training under the current evidence | 266,400-parameter adapter proposal; memory estimates are not measured feasibility |
| Listening | B1-0 condition, hidden reference/anchor/X/S, artifacts and transient questions, loudness/hash QA | Valid B1 audio must exist; no fake replacement condition | User recruits; no contact by agent |
| Paper sections | Method, baseline Fidelity Budget, Related Work with source/claim review | Can complete independently; use status-labelled text | CPU/document work; no unsupported efficacy claim |
| Final Z | Acceptance A1–A20, full backlog review, honest report and weaknesses | 09 Nov 13:00Z, or real STOP | No early declaration of completion |

The at-most-150-trial limit is interpreted conservatively as total across five seeds, not 150 per seed. A prospective WS5 specification must commit this allocation and all search spaces before any trial. If guards or coverage make selection infeasible, report it instead of relaxing thresholds or freezing a favorable test-informed configuration.

## Budget and schedule after this checkpoint

The append-only ledger encumbers 35.495520382 T4-h: prior 24.034732859, provisional run1400 10.460787523 and WS4 reservation 1.0. This is below gate 58, but total headroom does not override the separate WS4 1-hour and F4 2-hour permissions. The completed WS4 runtime upper estimate is 0.742789 h; it is not exact billing and is not automatically credited back. Read the ledger and account-specific quota before each permitted launch. Never inspect other project accounts.

09 Nov remains the B1 experiment/selection target, conditional on resolved gates and measured metric throughput. If B1 is not scored by Final Z, deliver the blocker evidence and prepared pipeline without describing it as a negative result. Dates for a larger learned method, extended validation coverage and listening remain estimates until the TA and the available evidence define scope. The quota reset specified by the user is 14 Nov 00:00Z; it is not authorization to use additional hours.

ICML 2027 is the target for a defensible contribution, but its submission deadline was not published on the official pages checked at 19:03Z. ICLR 2027 abstract/paper deadlines (18/25 Sep 2026 AoE) have already passed. See `VENUE_DEADLINE_CHECK.md`; do not invent future submission dates or imply current A/A* readiness.

## Scientific decision points

A B1 result must meet all seven locked criteria, including the additive-residual comparison and target guard. A partial win is reported for every registered type and can motivate validation-only routing. The prompt's stop-B1 condition can be assessed only from actual, permitted scores. A technical blocker cannot establish that condition. B1-learned/B2/C remain options requiring evidence, with no reallocation to large experiments simply because the fixed-formula gates are inconvenient.

The current candidate story is edit preservation plus fidelity recovery beyond a frozen codec, not postprocessing alone. The three main risks are invalid cancellation under phase/content changes, apparent fidelity gained by undoing restoration, and insufficient novelty relative to generative masks and conditional decoders. Independent metrics, source-held-out selection, additive/blend controls and listening directly test those risks.

## Source and acceptance audit continuation

2026-11-08T22:56:44.499380+00:00: RelatedWork now includes the latent-arithmetic precedent and a version-specific selective review of the perception-distortion theorem. The empirical metric plane is not an identified optimum; estimator randomization is not waveform blending. See PERCEPTION_DISTORTION_SCOPE.md and the refreshed paper/review.json. REQUIREMENT_EVIDENCE_MAP.md separates completed evidence from blocked B1/selection/listening work. Cadence and historical path deviations prevent perfect historical compliance. Existing scientific gates, scope, resource caps and D1bytes are unchanged.
