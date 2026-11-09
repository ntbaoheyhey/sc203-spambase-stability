# WS5 implementation and ongoing official selection

Current 2026-11-09T11:30:23.718207+00:00: original selection continues; 150 slots allocated, states {'FAIL': 2, 'COMPLETE': 148}. Slot10 reused all232 completed scalar/PQ receipts; no new ambiguous metric exists. All150 original slots must resolve before selection/importance. See WS5_CONCURRENT_RENAME_RECOVERY.md. Earlier paragraphs below are historical implementation checkpoints.

The search specification remains `WS5_PROSPECTIVE_SELECTION.md`. `scripts/v16/b1_selection_transform.py` now implements its waveform transform, independently of Optuna, route fitting or test scoring. Every official-validation call still requires the original Step0/parity gate. The public selection transform rejects official-test scope. No trial or frozen configuration exists.

The implementation floors the V denominator, clamps the magnitude ratio, smooths its logarithm along time/frequency with the specified reflect boundary, and exponentiates. Complex transfer keeps the original S-minus-V phase; magnitude transfer keeps X phase. Alpha blends the transferred waveform with S after inverse STFT. The fixed WS3 transform and constants remain unchanged.

At alpha zero, or when an explicitly supplied validation-fitted route is S, the output is an exact copy of S. This prevents reconstruction arithmetic from perturbing the no-op control. A route must be supplied explicitly; the transform cannot infer one from target audio or metrics. It does not implement a new unity fallback for missing codec bands. The limitation in `B1_SYNTHETIC_MECHANISM.md` remains applicable.

All 85 synthetic controls passed. They check exact reduction to both fixed B1 transforms at alpha1/width1/clamp30; waveform-domain alpha mixing; byte-identical PCM16 exports at alpha0, including quantization edges and clipping; constant gain across all 64 smoothing/clamp combinations; log-domain smoothing axes and bounded gains; invalid-configuration rejection; and closed real-data gates. No official dataset audio was read by these controls.

Still required before WS5 can run: the gates must pass or be explicitly amended, the canonical scoring recipe must be verified, and the source-CV/Optuna runner must enforce the committed maximum150 total trials and frozen-test rules. The existing64-source validation cache covers only EQ/Dynamics; synthetic software tests do not improve that coverage. fANOVA/PED-ANOVA have no trial data yet.

Evidence: `outputs/v16_20261108T162135Z/b1-selection-transform-controls/{intent,result}.json` and `scripts/v16/test_b1_selection_transform.py`.

Continuation20:31Z: source-CV arithmetic passed31synthetic controls; see `WS5_CV_IMPLEMENTATION.md`. Optuna4.5.0 was added without changing existing package versions. These additions do not start real trials or bind cached scores to a verified scoring recipe.

Continuation 20:48Z: durable scheduling passed 48 controls, importance extraction 21, cache identity 22 and integrated inner-CV orchestration 25. See `WS5_TRIAL_ACCOUNTING.md` and `WS5_CACHE_CONTRACT.md`. The simulated campaign allocated 150 slots, retained one failure and completed 149; these are invented-source software controls, not real trials. Official validation is still disconnected. Outer winner evaluation, final comparison, committed freezing and real execution provenance remain outstanding.

Continuation 20:56Z: outer selection and fixed-union final comparison now pass 23 synthetic controls; see `WS5_OUTER_AND_FINAL.md`. Deliberately changing held-out scores changes evaluation feasibility without changing the inner choice, route or normalizers. The original failed trial stays failed and the final comparison creates no new suggestion. Committed freezing, test-once enforcement and real execution provenance remain outstanding at that checkpoint. The validation coverage/cost audit in `WS5_COVERAGE_AND_COST.md` also records that only `comp` has enough fitting support to learn routes in this 64-source cohort. No real trial has run.

Continuation 21:04Z: committed-freeze/test-once controls now pass 30/30 in isolated synthetic Git fixtures. They reject uncommitted/changed locks, source overlap, competing writers and ambiguous retries, and recover a stored score without rescoring after interruption. See `WS5_FROZEN_TEST_CONTRACT.md`. These are fake score callbacks, with no official-data gate/execution adapter; no real frozen selection or test score exists.

Continuation 21:14Z: file-backed synthetic audio integration now passes 18 controls with eight actual upstream scalar/PQ calls and one extra direct PQ repeat. PCM hashes, model/runtime identities, completion recovery, input/score tamper detection and refusal of ambiguous metric retries are checked. See `WS5_FILE_EXECUTION.md`. The initial metrics-runtime import FAIL is retained; the existing model runtime ran the successful controls without package changes. No official data, study, real freeze or new scientific score is connected.

Continuation 21:27Z: the separate fixed-WS3 pipeline now joins all nine branches, actual scalar/PQ/MR-STFT/LSD and CPU-v2 CLAP on the existing generated fixture. Four scalar calls were reused. The row-order-only resume assertion was resolved by seven exact identity checks without metric recomputation; initial FAILs remain. See `B1_FIXED_FILE_EXECUTION.md`. Twenty-five synthetic boundary checks now cover all seven decision criteria; no official verdict is connected. See `B1_DECISION_RULE_IMPLEMENTATION.md`.

Continuation 22:18Z: validation memory execution passes 25/25 controls with actual
upstream scalar/PQ calls on two generated signals. All eight score sets and PCM
hashes match the earlier file path exactly; reopening makes no transform/model
calls, and a retained candidate reconstructs both float and PCM hashes. The
prospective storage redesign is in `WS5_STREAMING_RETENTION.md`, with its explicit
intermediate-audio retention tradeoff; implementation evidence is in
`WS5_MEMORY_EXECUTION.md`. No existing audio was removed. A whole-study resource
envelope and official-data/controller adapter remain pending. The original
scientific gates, 150-allocation cap, source CV and frozen-test rules are unchanged.

Continuation 22:44Z: the whole-study budget and separate model worker now connect
to the complete source-CV/importance pipeline. The inherited generated-signal
campaign passed 17/17 checks, with 150 allocations and 600 actual generated-audio
scalar/PQ evaluations. All completed scores are preserved; no calls were repeated
while ingesting them. The two signals' ten aliases are explicitly dependent
fixtures. See `WS5_BUDGETED_EXECUTION.md` for resources, the retained failures and
the receipt-label correction. Official controller/gate binding remains pending.

## Current official execution, 2026-11-09T00:24:03.032979+00:00

The authorized KL/PQ/lag amendment is active. Validation72 is verified and real
metrics are running in the original study. Common-prefix memory/file control
passed. Trial0 is retained as FAIL after a storage interruption;96 scores were
preserved and its ambiguous candidate invocation is not repeated. The corrected
concurrent allocation wrapper preserves all150-slot, source-CV, numerical and
scientific rules. No complete selection, importance, freeze or selected-test
result exists yet. See WS5_STORAGE_RECOVERY.md and current HANDOFF_v16.md.

## Selected-test adapter review, 2026-11-09T00:36:18.509545+00:00

The original official study remains active. Reviewed selected validation retention,
committed freeze and one-pass test adapters now have metadata-lineage and generated
transfer controls; see WS5_SELECTED_TEST_EXECUTION.md. No complete real selection,
freeze or selected-test score exists. Original scientific criteria stay intact.


Final-stage availability audit at 06:36Z: the retained lost calls from slots 0/4
would stop the fixed-union comparison. A separate receipt-bound continuation is
prepared and passed 14 generated controls plus active-controller refusal. It is
not installed in the live study. See WS5_FINAL_AVAILABILITY.md; report unavailable
candidates without interpreting missing scores as poor performance.

## Complete-trial analysis, 2026-11-09 11:26Z

All 150 original allocations and five outer evaluations are complete. The unchanged controller now performs the fixed-union final comparison. Supplemental fANOVA/PED-ANOVA and source-fold variance are delivered from a verified separate journal copy, with no new trial or metric call. The outer procedure has delta mel-SSIM +0.207969 and delta PQ +0.016005 but fails the compression guard (0.084533 > 0.05); this is not a fixed-method win. See WS5_COMPLETED_TRIAL_ANALYSIS.md. Official final selection, its freeze-bound importance, retention, freeze and selected test remain pending.
