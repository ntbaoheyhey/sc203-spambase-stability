# Method B — branch N: no dominant stage

**Disposition: N; do not launch V, T or Method B confirm under this registration.** C1's exact verdict is `SEPARATOR_FLOOR_TOO_HIGH`, subreason `NO_DOMINANT_STAGE`. This follows the blind mapping in PREREG_METHOD_B.md at 3e9226296718fe2bfca42ed3be90e636d5daee23; it is not a new method selection made from the numerical results.

## Timing and authority

- Final prereg push and remote readback: 2026-11-20T02:58:51.477928+00:00.
- C1 VERDICT message C1-012: 2026-11-20T03:01:10.957073+00:00.
- First C2 opening of the body: 2026-11-20T03:01:29.436022+00:00.
- Prereg SHA256: 23d4db8d42014c50d66e373fd49cbe7b7793b5f67c8fcc5eeae512ce34acb89b.
- C1 verdict/report commit: cbbefac0557d5e6cbe0c8cee2d7ba988bade083e.

The body was opened only after the committed prereg was pushed and C1 checked its hash. Timing evidence is outputs/lanes/c2/prereg_push_receipt.json and verdict_delivery_receipt.json. C2-DEV001 discloses earlier historical official-test table exposure; this timing statement does not claim universal historical blindness. C2-DEV003 records a pre-verdict code correction to an aliased guidance grid; both draft and final commits remain available.

## What the completed localisation supports

The C1 aggregate covers60 locked sources, including48 vocal sources used for the primary decision and12 no-vocal controls. It retains all three frozen residual-mode extractors. A is the distance between Sep(Cv) and Sep(C); B is the distance between Sep(S) and Sep(Cv); F is the empirical separator envelope. These are the preregistered localisation quantities, not PQ deltas, true-stem error bounds or additive causal shares.

The following numbers are formatted directly from the pinned completed Kaggle aggregate. C2 did not recompute a metric, confidence interval or verdict. Each cell is a source mean with its original pointwise95% CI; all displayed contrasts contain48/48 sources and10000 finite source-bootstrap draws, seed20261118. Raw is primary and aligned is a sensitivity check.

| Extractor | Mode | A−F | B−F | A−B |
|---|---|---|---|---|
| htdemucs | raw | 0.443280 [0.403799, 0.482805] | 0.436373 [0.377537, 0.497028] | 0.006908 [-0.058019, 0.071671] |
| htdemucs | aligned | 0.443247 [0.403761, 0.482762] | 0.445035 [0.386626, 0.504572] | -0.001788 [-0.067713, 0.062799] |
| scnet_small | raw | 0.453013 [0.401062, 0.499934] | 0.457094 [0.398283, 0.518553] | -0.004081 [-0.073589, 0.064432] |
| scnet_small | aligned | 0.452981 [0.401004, 0.499873] | 0.465765 [0.407507, 0.526238] | -0.012785 [-0.084063, 0.057051] |
| melband_kj | raw | 0.457685 [0.420177, 0.495398] | 0.435492 [0.375363, 0.497669] | 0.022192 [-0.042752, 0.085700] |
| melband_kj | aligned | 0.457662 [0.420157, 0.495391] | 0.436080 [0.375196, 0.499621] | 0.021582 [-0.044082, 0.085457] |

Both stage discrepancies exceed the reported empirical envelope in these summaries, while all displayed A−B intervals include zero. C1's recorded `pass_all` is false for both VAE and TRANSFORMER; both raw_geometry lists are empty. The registered evidence does not identify one dominant stage. A zero-crossing interval is not equivalence, and the umbrella verdict is not proof that the separator floor overwhelmed every signal. This subreason is therefore materially different from a blanket claim that the separators are inadequate.

Some auxiliary loss contrasts in the C1 report favor one ordering, but the original joint rule did not pass. They do not override the categorical mapping, establish transformer-only causality or authorize tuning on a favorable subgroup. The full C1 report preserves those contrasts, controls and missingness details. Residual accompaniment reconstruction is an identity, not separation accuracy. No human listening or true isolated-stem validation was performed.

## Recommendation and completed action

Stop the current mechanism-selected Method B experiment at branch N. The proposed V and T studies require their respective positive localisation labels; neither was delivered. Trying either now, switching endpoints or mining groups would break the pre-verdict decision rule. Preserve the locked metadata, code and receipts, and use this negative result honestly in the project record.

This recommendation closes the present mechanism-selection route, not the broader claim that vocal restoration can ever improve. No fitted Method B exists, no confirm comparison was run and no empirical method-versus-baseline improvement can be reported. The ISMIR Method B paper objective is consequently unresolved as a positive-method paper; this document is a negative disposition, not a submission-ready paper claim.

A future direction would need a separately justified question, fresh prospective authority and a plan that treats these localisation results as already observed. Establishing checkpoint-bound training provenance or external true-stem validation could address current limitations, but this report authorizes neither data collection nor new experiments. C1/team decides that next scope; the N result itself is not authorization to try both branches.

## Preserved artifacts and resource boundary

Cohort commit29abee26123fb19bb0c621e3db27d7ba922b8639 fixes dev144 and confirm240 sources. Their exact hashes remain in COHORTS.md. Confirm waveform staging, scoring, method FREEZE and baseline confirm reads never occurred. The pending B4 binding plan is archival under N; absent waveform/harness/CUDA receipts are not mislabeled as completed validation.

C2's three admitted jobs are two CPU mount/hash bootstraps and one offline synthetic-power calculation, all COMPLETE with data_scope NONE. C2 scientific GPU use, method-fit runs and confirm runs are zero according to the retained job inventory. Synthetic power numbers are design sensitivity only. C4 owns its independent harness/baselines; C2 has sent the N disposition without modifying any C4 process or automation. F8 remains closed and no final positive configuration is proposed.

## Exact evidence

- C1 report: docs/v29/LOCALISATION_REPORT.md; SHA256 ef01c0aa28d899199066988d60b45ec7d9045f62475facbad21d43abe2570b32.
- C1 aggregate: outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/result.json; SHA256 c9dbfd6bdccf774ddad86a7b87c58cd4fc85174c8edd2e0f69f2f9be240378c8.
- C1 verification: outputs/v29/provenance/v29-test-aggregate-r1_verified.json; SHA256 f689d8f0cb2a599969d85328877f9f6d7913365c0960156d6da15d730825b2c7; original submission commit 925619bf3b503dbcafb518947eaa1e80010402a8.
- C2 source/timing/job verification: outputs/lanes/c2/negative_report_receipt.json.

Read C1 artifacts at the stated commit, not an unpinned current worktree. The receipt preserves C1's raw/aligned primary summaries and gate decisions verbatim as JSON; no local scientific calculation was performed. C3 has been asked for independent verification of timing, the N mapping and this interpretation.
