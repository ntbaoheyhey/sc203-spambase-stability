# v16 handoff — validation paper reviewed, final comparison and fixed scoring active

Semantic checkpoint 2026-11-09T12:17:10.892585+00:00. Continue until 2026-11-09 13:00Z or a real root STOP.
Branch `research-v5-panel`; private PR #4 is open/draft, verified through GitHub
at this continuation. The user explicitly approved the KL/PQ/lag amendments;
do not ask again. Retain all 139 KL mismatches, four PQ mismatches, 387 lag
flags, original audio and all seven success criteria. This is not Final Z.

## Verified current state

Fixed PID 92227 remains the original bounded-storage continuation. Original
validation controller PID 92388 and model child PID 92592 remain active.
All 150 original validation slots resolved at 11:22Z: 148 COMPLETE, two FAIL,
30 per fold. All five outer evaluations completed before the fixed-union final
comparison began. No controller was killed, duplicated, restarted or modified.
No final selection or freeze exists; do not choose from partial final results.

Completed-trial analysis is now delivered at
`completed-validation-analysis/` and `completed-validation-report/` under the
output root; see WS5_COMPLETED_TRIAL_ANALYSIS.md. A separate hash-verified copy
of the complete journal used the unchanged importance module and original
journal integrity checks, without locking the live study or allocating/scoring.
Both fANOVA and PED-ANOVA computed in all five studies. Mean alpha importance
is 0.530664 and 0.626947 respectively; fold SD is not a confidence interval.

The five-fold outer selection procedure (72 samples, 64 sources) has pooled
mel-SSIM delta +0.207969 and PQ delta +0.016005 versus S. KL x1000 is
0.578269 versus 0.608125. It FAILS the compression target guard: 0.084533
versus limit 0.05 (28 samples, 27 sources), despite mean guard 0.015312.
Three of five outer folds are feasible. This is a completed validation procedure
estimate, not a fixed-method test win. Seed/fold confounding, sparse coverage,
mixed devices and prior use of validation sources are disclosed. No criterion,
search space, route or final-selection rule changed after these findings.
The original journal stayed byte-identical. The supplemental importance cannot
replace the controller's official importance in a future freeze; compare exact
outputs when the original final comparison eventually finishes.

The completed validation procedure now has a reviewed fourth paper section at
`paper/v16/VALIDATION_RESULTS.md`. Its 24 current review/source pins were rechecked
before publication; the Method, Fidelity Budget and Related Work sections are
unchanged. The paper retains the compression-guard failure, five fold-specific
choices, sparse/mixed-device coverage, prior validation exposure and uncompleted
final selection/test. Final Z now verifies these paper sections and the validation
section sources before asserting their delivery. This changes documents only.

The original reviewed validation-importance SVG is now published unchanged;
a narrow file attribute preserves its hashed Matplotlib path data. The PNG and
existing review remain unchanged. See VALIDATION_FIGURE_DELIVERY.md and
validation-figure-publication/. Earlier whitespace refusals remain recorded.

The current Fidelity Budget introduction now distinguishes the authorized
comparison from the original failed checks. Its B1 column awaits complete
reviewed analysis; it is no longer described as blocked by protocol approval.
No baseline value, locked document or paper section changed in this correction.

Delivery evidence audit at 07:21Z found two historical research-document hash
differences. Both have documented lineage: the bibliography correction before
f71e0f59 and two additive precedent passages at 44501bf5. The separate 07:26Z
audit verifies all 34 unchanged source/prior-review/notes pins and preserves
the original FAIL. Pre-correction review bytes were not recovered; the recorded
correction and retained corrected snapshot match the current file. See
RESEARCH_RECEIPT_LINEAGE.md. No live bound document or scorer was modified.

Latest durable observation: `campaign-observation-validation-paper-publication/result.json`
under the output root, at 2026-11-09T12:16:54.961187+00:00. Fixed receipts: 1279/1400;
150 validation slots resolved, five outer results, and
53/150 final-candidate result indexes. Counts are metadata only, not a selection verdict.
Recent fixed throughput remains about 104 samples/hour; fixed completion is projected
after 13:00Z, before statistics or any selected test. Actual free disk was
104.36 GiB. No STOP was present and no new GPU allocation occurred.

The bounded read-only watcher session 90134 observes existing PIDs 92227,
92388 and 92592 every 55 seconds. It exits on process exit/identity change,
selection artifact appearance, root STOP or the 13:00Z cutoff. Its script is
watch_campaign_metadata.py; evidence is metadata-watch-resume-1138/. A watcher
exit is a request to inspect original receipts, never an automatic retry.
Use a fresh observation after any interruption; do not assume its liveness.

A new completed-validation diagnostic is delivered at WS5_OUTER_BREAKDOWNS.md
and outer-validation-diagnostic/. All 19 labels and five folds are retained.
Group counts overlap: 72 unique samples/64 sources have 77 label memberships
because five samples carry two labels. The first review incorrectly asserted
disjoint counts and failed; that receipt remains. The corrected independent
per-group arithmetic matches source predictions within 1e-12, and all numerical
outputs stayed unchanged. Compression fold 3 contributes +0.133432 to the pooled
signed worsening; other folds contribute negative amounts. No sample is removed
and no final-selection rule changes. Small clarity/punch groups also show PQ
losses; these are post-result diagnostics, not fixed-method test verdicts.

The document-only final_z_incomplete.py is prepared for the expected unfinished
state. It refuses before 13:00Z, stale observations/privacy evidence, or any new
complete fixed/selection state requiring review. It creates no score, freeze,
process change or publication. At cutoff, supply a fresh observer result and a
fresh GitHub metadata JSON with utc/private/draft/state/branch. Review every
output and publish only after source/whitespace/security checks. If the actual
scientific state differs, update the report from that evidence instead of using
this incomplete-state template. This preparation is not Final Z.

The PR narrative was shortened to measured results, current limits and review
entry points at 7183bfc9. A transient erroneous PR-body publication was restored
and disclosed in OPERATIONAL_DEVIATIONS.md; no scientific source or process
changed. Future body publication must check the preparation command exit and
body content before the connector call. PR4 remains private/open/draft.

GitHub connector reads/updates now succeeded: repository private, PR4 open and
draft, head cfe08888 at the 07:28Z publication. Subsequent checkpoint results
record newer heads. Only the PR body was updated. No active scorer, trial
allocation policy, numerical runtime or scientific gate changed.

### Newly diagnosed final-validation blocker and prepared recovery

Metadata-only audit at 06:36Z proves the final fixed-union comparison will
encounter the retained ambiguous metric requests from original failed slots
0 and 4. The current runner correctly refuses repetitions but propagates that
refusal instead of recording candidate unavailability. No new active failure
has occurred. See WS5_FINAL_AVAILABILITY.md and validation-final-availability-audit/.

The separate adapter preserves both failed slots and every sampled candidate,
records exact known lost requests as UNAVAILABLE during final comparison only,
and leaves unknown errors fatal. Fourteen generated metadata tests pass,
including the original final comparison with 150 allocated slots, unchanged
journal/failure counts and cache reuse. The entrypoint refuses the currently
active controller and creates no continuation. No active pinned source or
process changed; no metric, trial or GPU hour was added.

All 150 original slots and five outer evaluations are now complete. If the existing
controller actually stops with that exact ambiguity refusal, inspect its receipt
then use the committed resume_validation_final_availability.py in the controller
environment. It refuses other failures, new lost calls, incomplete trials,
a prior selection/freeze or a changed binding; it cannot allocate any trial.
Do not launch it while the current controller runs. Selection must disclose
unavailable candidates and preserve the recovery provenance before freezing.

The future freeze now explicitly binds a successful final-availability
continuation, its exact selection/importance, original journal, five outer
results and lost-call/failure evidence. Sixteen generated lineage controls pass;
the actual incomplete validation still refuses before freeze creation. Commit
the continuation intent/result alongside completed selection evidence before
freezing. See WS5_SELECTION_RECOVERY_PROVENANCE.md and
resume-freeze-provenance-review/result.json. All 36 active source/control pins
and the delivered D1/paper hashes remained unchanged at 07:15Z. No new score,
trial, process or GPU allocation resulted from this prospective safeguard.

### Storage and preserved recovery history

At 05:10Z both scorers stopped on the conservative full-campaign disk reservation,
after 559 fixed completions and 51 validation allocations. Commit 4701f672 resumed
the original campaigns with an 8 GiB fixed-write window, the remaining 16 GiB
validation allowance and 15 GiB headroom. Original cumulative category caps and
per-write guards remain. Eight boundary controls passed. No score replay,
new ambiguous invocation, sampler reset, deletion or new GPU use occurred.
Free space at 05:34Z was 118.09 GiB; this is not a full-campaign reservation.
See BOUNDED_STORAGE_CONTINUATION.md and rolling-storage-preflight-v2/.

A metadata-only 05:48Z growth observation (559 to 608 completions) indicates a
possible later reservation stop: recent allocation projects 33.59 GiB free at
completion versus 38.85 GiB currently required, roughly the last 51 samples.
This assumes unchanged average growth and excludes future external/validation
writes; it is not a guarantee. See REPORTING_CAPACITY.md and
disk-growth-observation/result.json. If a real refusal occurs, diagnose exact
remaining writes/retention before any continuation. Do not alter pinned live
modules or delete outputs to act on this estimate. All original guards remain.

Selected-test capacity is a separate pending condition: the committed executor
requires 36 GiB of retained-output allowance plus 15 GiB headroom before its
first sample. A fresh 07:16Z observation found 151.47 GiB free; the cause of
that increase is not determined and this continuation removed no research
output. At 765 fixed completions the refreshed mean-growth projection leaves
86.75 GiB after fixed scoring, about 35.75 GiB above the selected initial gate.
It supersedes the earlier shortage forecast for current planning, but excludes
future validation, retention, analysis and external writes. Check real space
after selection/freeze and fixed completion. Selected-validation retention has
its own gate too. See capacity-refresh-free-space-increase/result.json and
REPORTING_CAPACITY.md. Preserve the validation choice if capacity is insufficient;
do not switch candidates or remove research outputs to make a pass fit.

An earlier fixed-writer hardlink publication interrupted validation at slot 10.
Its 232 completed metric receipts were reused under a diagnosed continuation;
the study was not reset. Original failed slots 0/4 and their two ambiguous metric
intents remain preserved. All earlier FAIL receipts remain intact. Details:
WS5_CONCURRENT_RENAME_RECOVERY.md, VALIDATION_PENDING_RECOVERY.md and
OPERATIONAL_DEVIATIONS.md. No historical recovery script is an automatic retry.

### Completed scientific and delivery work

Run1400 is the main checkpoint reproduction; R2-alt474 is the device/pipeline
control. All 5,600 WAV hashes are verified; overlap, unified clipping, FAD
sensitivity, baseline CIs and v15 receipt ingestion are delivered. P1-full329
remains official-test exploratory. No full 7,000 run or training-from-scratch
reproduction is claimed.

C partial EQ oracle: 21/21 predeclared official-val sources, six labels.
All-eligible mel-SSIM X/S/O=0.948478/0.641739/0.999886. O−S=+0.358147,
95% source-bootstrap CI[+0.336202,+0.380134]. PQ O−S=+0.078632,
CI[+0.022898,+0.135314]. MR-STFT O=0.315028 and LSD O=5.799460 remain
nonzero. Twelve sources lack recorded normalization; two have out-of-range
oracle samples. This is an exploratory true-parameter diagnostic, not a
method or B1 win. Their mean direct SNR 13.300 dB and level error −3.677 dB
explain why near-one mel-SSIM does not prove waveform recovery. See
C_ORACLE_PILOT.md and C_ORACLE_FIDELITY_DIAGNOSTIC.md.

Literature requirement: 15 new full texts, 11 recent. Direction rubric 14/21
FAIL remains; learned training is not recommended. B2 design is delivered.
Paper Method/Fidelity/Related Work have current source reviews. D1 at 7e97845e
is unchanged. Listening kit: 24 main + 2 training plus 7 exploratory, 217 WAVs,
8 VI/EN configurations and 228 browser checks. No human listening sessions;
the user recruits. No contact with other people is authorized.

### Runtime, analysis readiness and budget

Runtime identity clarified from both bound receipts: actual fixed and
validation scoring use NumPy 1.26.4 / SciPy 1.14.1 / Torch 2.8.0, matching the report
environment. NumPy 2.1.3 belongs to the controller-test environment. See
reporting-runtime-identity/result.json. No live runtime or metric changed.

Fixed parallel statistics: 18/18 generated controls, including bit-identical
full reports and 512-dimensional rank-deficient embeddings. Selected statistics:
20/20 in each runtime, equivalent to the sequential reference within that
runtime only. Four workers × two numerical threads retain all 23 groups,
1000 source resamples and4600 fixed-test Holm slots. Selected 2,300 slots form
a separate family. Complete cached groups can resume; only the parent writes
results. No official fixed analysis has run. See B1_PARALLEL_STATISTICS.md.

Conservative encumbered ledger 35.495520382 T4h; no new GPU use in this resume.
Read all three ledgers before a permitted launch: v8 budget-ledger-accounts,
registry/v15-gpu-ledger.jsonl and registry/v16-gpu-ledger.jsonl. Latest read-only
quota check at 2026-11-09 10:19Z: aajayagh 22.599658 h and lquangnhtt 29.621491 h
available, neither reserved. These are weekly quota hours, distinct from the
project ledger; reset 2026-11-14 00:00Z. Only these two accounts are authorized.
The aajayagh used-quota increase since 05:39Z is not attributable from this
quota endpoint, so it is not labelled as B1 use or added to the project ledger.
See QUOTA_STATUS_20261109.md and quota-refresh-20261109T1021Z/ (actual receipt
timestamps are 10:19Z). No submission or new GPU use occurred in this resume.

## Assumed / pending

No complete fixed B1 analysis, final fixed-union selection or its freeze-bound
importance file, FROZEN_SELECTION, selected test or scientific B1 verdict.
Complete-trial importance and outer-procedure analysis are delivered separately. Val72 has 64 sources
and 12 labels restricted to EQ/Dynamics; 64 samples use T4 and 8 added variants
use MPS. Disclose mixed-device and coverage limits. Unseen/ambiguous routes
retain S. Do not infer a winner from partial test scores or validation trials.
Historical cadence/path violations remain; A17/A18 cannot claim perfect
historical compliance. Current repository privacy/draft status is verified.

## Exact next steps

1. Observe fixed PID 92227 and validation PID 92388 plus model child. Read
   rolling-dispatch-{fixed,validation}/dispatch.json and their controller logs
   under local-only/. Do not duplicate them. Use observe_campaign_progress.py
   with a unique --label for a durable metadata-only snapshot. Check STOP before
   launches/every 15 min. New failures require receipt diagnosis, not blind retry.
2. All 150 original slots and five outer results are complete. Await and diagnose
   the expected final-union lost-call refusal as described above; do not retry
   ambiguous metrics. Complete the final comparison and importance using only
   the reviewed, receipt-bound continuation when its prerequisites hold. If NO_NONTRIVIAL_SELECTION, report it without a freeze.
   Otherwise retain exact selected validation artifacts, commit their metadata,
   runtime, importance and any successful final-availability continuation
   intent/result, then create and commit FROZEN_SELECTION_v16.json.
   Only then one selected-test pass, after fixed 1,400 completes and the actual
   selected storage preflight passes (initially 51 GiB free). See
   WS5_SELECTED_TEST_EXECUTION.md; no replacing failed/ambiguous trials.
3. After all 1,400 fixed receipts and the controller's completion result exist,
   run `PYTHONPATH=scripts/v16:src .qa/v14-device/bin/python scripts/v16/b1_official_analysis.py`.
   Review actual report/plots and run the 387-flag descriptive strata. Keep all
   registered groups and comparisons. Reuse durable deterministic statistics
   if interrupted; do not rerun learned evaluators to regenerate a report.
4. Update B1_TEST_REPORT, FIDELITY_BUDGET and relevant paper sections only from
   complete reviewed evidence; refresh review.json for changed sections. C and
   B2 are already delivered; do not launch redundant pilots while B1 runs.
5. Semantic handoff+commit/push <=60 min, updating only PR4 body. Stage explicit
   portable files; preserve unrelated inherited dirty files. No new dependency
   or scorer change is needed for monitoring. At 13:00Z follow FINAL_Z_RUNBOOK.md:
   honest A1–A20, REPORT_v16 with self-grade/weaknesses and full backlog review.
   If scoring remains active at cutoff, report it and preserve the process.

Resume from this handoff and prompt v16. The active Codex goal already records
the 13:00Z cutoff; do not replace it or mark complete before Final Z.
