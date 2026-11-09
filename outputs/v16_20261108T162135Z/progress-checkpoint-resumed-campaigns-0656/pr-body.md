This draft records SonicMaster checkpoint reproduction and the Direction B experiment on the original dataset. Teammate run1400 (200 official-test sources × 7 variants) is the main reproduction; Mac R2-alt474 is the device control. P1-full329 is exploratory only.

The approved KL/PQ/lag amendment uses one fixed scoring environment for B1 and controls, retains every sample and waveform, and discloses the original 139 KL / 4 PQ mismatches and 387 lag flags. All seven success criteria and validation-only selection remain unchanged.

Current checkpoint (2026-11-09T06:53:58.588784+00:00): 726/1400 fixed B1 sample receipts are durable. The original validation study has 76 allocated slots: {'FAIL': 2, 'COMPLETE': 73, 'INTENT': 1}. Both scoring controllers continue in place. The original studies, sampler, retained failures and 150-total/30-per-fold limits are unchanged. No GPU hours were added.

The final fixed-test statistics now support four independent group workers with two numerical threads each. Eighteen generated controls passed, including bit-identical sequential/parallel reports, 512-dimensional embeddings, partial recovery and corrupt-seal rejection. All 23 groups, 1000 source resamples, 4600 Holm slots and scientific criteria remain unchanged. This prepares the pending analysis; it is not a B1 result or a measured full-cohort speedup.

The true-parameter partial EQ oracle completed all 21 predeclared official-validation sources. Oracle versus SonicMaster: mel-SSIM +0.358147, pointwise exploratory source-bootstrap 95% CI [0.336202, 0.380134]; PQ +0.078632 [0.022898, 0.135314]. Oracle mel-SSIM is 0.999886, but MR-STFT 0.315028 and LSD 5.799460 remain nonzero. Twelve examples have unrecorded normalization, two have out-of-range samples. This establishes headroom for known reversible EQ, not a deployable method or B1 win. All groups, attributes, clipping and limitations are in docs/v16/C_ORACLE_PILOT.md.

Full fixed B1 analysis, final validation selection/importance, a committed freeze, selected test and scientific verdict remain pending. Selection uses 72 examples from 64 official-validation sources, with source-held-out folds and no official-test tuning. Selected-test/lag adapters are reviewed; implementation checks are not efficacy evidence.

The B1-0 listening kit is technically delivered: 24 main + 2 training items and 7 separate exploratory items, 217 WAVs, 8 VI/EN configurations and 228 browser checks. No human sessions are recorded; the user recruits listeners. Instructions: docs/v16/listening_kit/OPERATOR.md.

Literature requirement: 15 new full-text sources, 11 recent. Scientific direction rubric remains 14/21 FAIL; learned training is not recommended. The four-page D1 addendum at 7e97845e is unchanged. Conservative encumbered ledger: 35.495520382 T4h. Historical handoff and absolute-path deviations remain disclosed.

See docs/v16/HANDOFF_v16.md for receipts, active processes and next steps. Continue until 2026-11-09 13:00Z or root STOP. Keep PR4 private and draft; no merge or public release.

Selected-test statistics now also support bounded parallel groups. Twenty generated controls passed in each environment, with bit-identical sequential/parallel reports within each runtime. The fixed controls passed 18/18 in the report runtime. Cross-version numerical equivalence is not claimed. Frozen validation denominators and the separate 2300-slot selected family stay unchanged; the new module is pinned before any future freeze. Neither active scorer was changed.

The completed EQ diagnostic now explains why mel-SSIM near one is insufficient evidence of waveform recovery: missing-normalization cases retain mean level error -3.677 dB and direct SNR 13.300 dB. All 21 original spectral-loss decompositions match, 83 document controls pass and the figure passed visual QA. This is post-result validation analysis, with no new B1 test or metric change.

The 05:10Z full-campaign storage reservation stopped both scorers after 559 fixed completions and 51 validation allocations (48 complete, two historical failures, one pending). The reviewed continuation keeps 15 GiB headroom, an 8 GiB fixed-write window, the entire remaining validation allowance and both original category ceilings. Eight boundary controls passed. Both original campaigns resumed under commit 4701f672; no score, sampler, audio or scientific criterion changed. See docs/v16/BOUNDED_STORAGE_CONTINUATION.md.

Runtime identity audit: both active audio scorers use NumPy 1.26.4 / SciPy 1.14.1 / PyTorch 2.8.0, the same packages used by the report environment. NumPy 2.1.3 belongs to the controller test environment. No scorer or result changed.

Read-only quota at 2026-11-09 05:39Z: aajayagh 23.688817 hours and lquangnhtt 29.621491 hours available, neither reserved. No notebook was submitted. Weekly quota is distinct from the unchanged conservative project ledger and per-workstream authorization. See docs/v16/QUOTA_STATUS_20261109.md.

A metadata-only disk-growth observation at 05:48Z projects a possible rolling-reservation refusal near the last 51 fixed samples if recent average allocation persists. This is a planning estimate, excluding later external and validation writes, not a runtime guarantee or a changed execution gate. Preserve all outputs and diagnose actual remaining writes if a refusal occurs. See docs/v16/REPORTING_CAPACITY.md.

Final validation comparison has a prepared, reviewed availability adapter for the two original lost metric calls. It retains both failed slots and every candidate, marks only exactly diagnosed requests unavailable, and cannot allocate trials. Fourteen generated controls passed, including final comparison with the original 150-slot accounting. The adapter is not installed in either active process; continuation requires all original trials and five outer evaluations to finish and the existing controller to stop with the exact diagnosed refusal. Unknown failures remain fatal. See docs/v16/WS5_FINAL_AVAILABILITY.md.
