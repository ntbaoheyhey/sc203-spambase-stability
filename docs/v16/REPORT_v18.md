# SC203 v18 — validation closed; fixed-B1 analysis stopped

Verified endpoint: validation, compression diagnosis, C* preregistration and freeze are complete. S2 failed on its only permitted rerun, so the fixed-B1 scientific verdict is unavailable. The watcher has exited cleanly. No C* test scoring is authorized or present.

## Counts and missing requests

112 and 124 were successive final-comparison index counts: 111 evaluated + 1 unavailable, then 122 evaluated + 2 unavailable. The unchanged 599-event trial journal had already resolved 150 slots. The new result after recovery has a valid content-addressed index/artifact hash; final comparisons do not append journal trial events. The precise time of the earlier chat report is inferred, not independently verified.

Final: 150 slots = 148 COMPLETE + 2 FAIL; final union = 147 EVALUATED + 3 UNAVAILABLE. Slots 0/4 lost persistence at capacity guards; slot 37 lost persistence at the historical user STOP. The user approved the exact third missing request. No request is repeated or imputed. Original A2 wording fails; the amended A2 passes. See V18_STATE_CHECK.md and V18_FINAL_COMPARISON.md.

## Compression and C*

No measurement bug found. Outer-CV compression guard 0.084532643 exceeds 0.05. Independent synthetic compressor/gain/identity arithmetic agrees with upstream and wrapper within 1e-12; paired PCM identity, common support, reference C, fitting-only denominators and export checks pass. The amplitude-sensitive metric is unchanged. Descriptive evidence supports lost dynamics correction from constrained transfer gain; it does not isolate a causal effect of one parameter.

Frozen C*: `{"alpha": 0.7985620064527081, "clamp_factor": 30, "frequency_width": 5, "time_width": 3, "transfer": "B1-0"}`; SHA256 `d796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe`; label **EXPLORATORY**. Preregistration commit f29c9ba9, freeze commit 29e881eb. A future all-seven-criteria pass can only be an exploratory pass under this label.

| Quantity | Selected validation (optimistic) | Outer CV (procedure estimate) |
|---|---:|---:|
| ssim | 0.921781782 | 0.841656410 |
| delta_ssim | 0.288094498 | 0.207969126 |
| pq | 7.832677947 | 7.822814253 |
| delta_pq | 0.025868873 | 0.016005178 |

Outer CV estimates the selection procedure with fold-specific configurations, not C* itself. Only 3/5 folds are feasible. Full 12-attribute guards and unchanged official fANOVA/PED-ANOVA are in V18_FINAL_COMPARISON.md; alpha remains most important. Seven labels absent from validation remain a separate preregistered test stratum: small, big, mix, real, volume, stereo, clip. Prior pilot exposure and missingness limitations remain disclosed.

## Fixed-B1 S2 stop

The first failure was an incorrect path-equality check on three byte-identical VAE cache aliases. Full metadata verification covered 1,400 samples and 39,200 request references; seven generated-content tests passed. After committing the check-only repair, the one rerun failed on `Immutable controller document differs`: its new checker hash conflicts with the retained immutable analysis binding. This was an avoidable preflight omission. It happened before numerical imports, collection verification or group calculation. The outer wrapper records FAIL; no inner result was fabricated, binding replaced or third attempt launched.

Both B1-0 and B1-C: all seven criteria **NA**, not scientific FAIL. All, Single/Double/Triple, all 19 types, strongest/weakest type CIs, Holm results and comparisons against residual lambda=1 and blend 0.5 are unavailable. There are no S2 figures/groups to review. B1_TEST_REPORT.md records this boundary; FIDELITY_BUDGET.md preserves baseline numbers and marks each B1 recovery cell NA. The 23 groups, 1,000 source resamples, Holm 4,600, amendment and tolerances remain unchanged.

## Deviations and resources

Disclosed deviations: approved third unavailable request; diagnostic NPY-container hash check corrected once; final validation resource-report serialization recovered from durable metadata without reselection; retention parent directory fixed before one recovery; S2 path-alias repair followed by mandatory second-failure stop; scratch quoting/path/publication preparation errors. Original failure receipts are preserved. Detailed causes and tests: OPERATIONAL_DEVIATIONS.md.

Measured v18 CPU lower bound: **0.863933556 hours** across disjoint instrumented stages. Exact CPU total is unavailable: failed initial diagnostic, imports/tests, watcher, shell/Git and reporting overhead are not fully instrumented. This is not historical B1 campaign CPU time. New GPU: **0 hours**. Ledger unchanged: **35.495520381984445087 / 58 T4-hours**, including historical provisional reservations.

Watcher stopped through STOP_WATCHER; exit and unlocked singleton observed. Maximum snapshot gap 603.2 seconds; maximum committed handoff gap through final audit 888.0 seconds. No kill signal was sent. PR #4 remains private/open/draft; no merge, comment, message or PR metadata update occurred. Unrelated worktree changes are preserved.

## Acceptance and next boundary

ACCEPTANCE_v18.json reports PASS only for the amended completion contract, explicitly accepting the specified S2 stop alternative. Original unamended A2 is FAIL; numerical S2 completion is FAIL; scientific fixed-B1 verdicts are NA. Self-grade: 7/10. A1–A8 explanations and evidence are retained individually. Final audit: `outputs/v16_20261108T162135Z/v18/final-audit.json`.

Có duyệt PREREG C* đã khóa và chấm C* trên test đúng một lần không?

No approval is inferred from earlier validation-continuation approval. The frozen artifact requires a separate exact-once Mac test authorization. v18 also does not authorize a third fixed-B1 S2 attempt.
