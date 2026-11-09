# Final Z execution checklist — prepared, not completed

Prepare the final evidence at 2026-11-09 13:00Z, or after a real root `STOP`.
This checklist does not authorize an early completion claim or change any
scientific gate. The explicit KL/PQ/lag authorization remains active.

## B1 core and result collection

1. Read the current fixed and original validation attempt receipts. Count
   durable sample completions and the append-only trial journal separately.
   A running process or a directory is not evidence of a completed experiment.
   Preserve both failed validation slots and any later operational failures.
2. Require all 1,400 fixed samples before `b1_official_analysis.py`. Use the
   existing `.qa/v14-device` report environment, with
   `PYTHONPATH=scripts/v16:src`. The entry point verifies every collected score,
   embedding, branch identity, binding and receipt before group statistics.
   Four group workers, 1,000 source resamples, 23 groups and 4,600 Holm slots
   remain fixed. Do not repeat audio/model evaluation to regenerate a report.
3. Inspect the actual analysis/decision JSON and every exported figure. Only
   after visual and source review, update `B1_TEST_REPORT.md`, the recovered-B1
   component of `FIDELITY_BUDGET.md`, the paper section and its review receipt.
   Run the prepared descriptive lag-stratum analysis; retain all 387 flags and
   the original external 139 KL / 4 PQ disagreements. A negative criterion
   result is a valid finding, distinct from an incomplete experiment.
4. Validation requires all 150 original allocations resolved, 30 per outer
   fold, including failures; complete outer evaluations, final fixed-union
   comparison and fANOVA/PED-ANOVA. Report undefined importance explicitly.
   Supplemental complete-trial importance and all five outer-fold summaries now
   exist in `completed-validation-analysis/` with reviewed report
   `WS5_COMPLETED_TRIAL_ANALYSIS.md`. They satisfy A13 if hashes remain valid,
   but cannot replace the official final controller output for freezing.
   The five seeds are confounded with five folds by the committed design;
   do not describe their variation as an isolated seed effect.
5. If selection is `NO_NONTRIVIAL_SELECTION`, report it and create no freeze.
   Otherwise retain and verify the exact selected validation artifact, commit
   its metadata/importance/runtime, create and commit
   `FROZEN_SELECTION_v16.json`, then run the one selected test only after the
   original fixed campaign completes. The selected 2,300-slot Holm family is
   separate. Preserve all unresolved validation-normalized target guards.
   For a recovered final selection, commit the successful continuation intent
   and result before freezing. The freeze binds that recovery, original failed
   calls and unchanged journal as described in WS5_SELECTION_RECOVERY_PROVENANCE.md.
   Check actual selected storage separately: an empty campaign requires 36 GiB
   plus 15 GiB headroom. Free space increased at 07:16Z; earlier shortage
   forecasts are historical. Only a current preflight establishes capacity. Preserve
   the selected configuration and outputs if blocked; report the shortage
   without changing candidates or claiming a scientific failure.

## Backlog review, in the prompt's order

| Workstream | Required final review | Current evidence or dependency |
|---|---|---|
| WS0 | Inventory, original v15 process check, no duplicate/kill | `startup-inventory.json`; `V15_RECEIPT_INGESTION.md` |
| WS1 download | All 5,600 run1400 WAV hashes and registry entry | `run1400_download_parallel_receipt.json` |
| WS1 overlap | Exact 98 source/variant matches, pipeline/device confounds disclosed | `OVERLAP_1400_vs_474.md` |
| WS1 clipping | Same-WAV comparison, canonical rescoring, superseded history retained | `CLIP_EVALUATOR_UNIFIED.md` |
| WS1 FAD | Source-grouped sample-size analysis, extrapolation and uncertainty | `FAD_SAMPLE_SIZE.md`; `FAD_REFERENCE_COUPLING.md` |
| WS1 baseline CIs | Table cells and source-resampling evidence | `baseline-analysis/result.json`; `baseline-reports/` |
| WS1 v15 closure | R2/P1 completion receipts; P1 labelled official-test exploratory | `V15_RECEIPT_INGESTION.md` |
| WS2 | 15 new full-text sources, 11 recent; explicit rubric 14/21 FAIL | `LIT_REVIEW_v16.md`; `NOVELTY_AND_DIRECTION_DECISION.md` |
| WS3 | Both fixed variants, all controls/groups/intervals/guards/figures | Full fixed campaign and reviewed analysis pending |
| WS4 | Official-val generation, original 1-hour reservation, source disjointness | `VALIDATION_GENERATION.md`; `WS5_VALIDATION_COVERAGE_EXTENSION.md` |
| WS5 | Complete selection, CV, importance and any legitimate frozen test | Original study remains active; never infer a winner from partial trials |
| WS6 C | 21-source partial true-parameter EQ oracle and level limitations | `C_ORACLE_PILOT.md`; `C_ORACLE_FIDELITY_DIAGNOSTIC.md` |
| WS6 B1-learned | Explicitly record not trained and its conditional research gate | Rubric 14/21; no training recommendation. F4 budget alone does not clear this gate |
| WS6 B2 | Design and measured/static distinction; no unsupported training claim | `B2_DESIGN.md`; no B1-learned validation win |
| WS7 | B1 listening audio/UI QA; no fabricated listeners or recruitment | `listening_kit/delivery-qa.json`; human sessions remain absent |
| WS8 D1 | Delivered MD + four-page PDF unchanged; deadline and visual QA | `d1-push-verified.json`; `ta-addendum-d1-v2/review-v3.json` |
| WS9 paper | Method, fidelity, Related Work and completed validation procedure hashes match a current review | `paper/v16/review.json`; refresh only sections actually changed |
| WS9 roadmap | Measured results, real blockers, conditional cost/dates, official deadlines | `PAPER_ROADMAP_v3.md`; `VENUE_DEADLINE_CHECK.md` |
| Operations | Semantic cadence, current privacy/draft status, ledger and STOP | `HANDOFF_v16.md`; `OPERATIONAL_DEVIATIONS.md`; three append-only GPU ledgers |

Receipt names without a directory are relative to the directory recorded in
`docs/v16/OUTPUT`; document names are relative to `docs/v16`. Historical FAILs
must remain visible, including the handoff-cadence and absolute-path deviations.

For A2/A3, retain the 07:21Z delivery audit's exact-hash FAIL alongside the
07:26Z research-document lineage diagnosis. All 34 source/prior-review/notes
pins match; the two document differences are the recorded bibliography
correction and additive latent-arithmetic supplement. Current locked documents
remain unchanged. See RESEARCH_RECEIPT_LINEAGE.md; do not rewrite the earlier
reading receipt or claim the unrecovered pre-correction review bytes were read.

## Final artifacts and publication

At cutoff, refresh the operational snapshot and repository privacy/draft proof.
Update current handoff/status/roadmap text **before** generating acceptance:
`ACCEPTANCE_v16.json` hashes those documents as evidence. Preserve the earlier
handoff in a separate historical file if replacing it. Once acceptance is
written, verify every pinned path again and publish those exact bytes together;
do not run the ordinary progress-checkpoint updater afterward. A later status
change requires a separate receipt or a new report version, not silently stale
acceptance hashes. The original validation SVG is now in Git with its exact
reviewed bytes; see `VALIDATION_FIGURE_DELIVERY.md`.

Write `ACCEPTANCE_v16.json` with exactly A1–A20, each `PASS`, `FAIL` or `NA`,
an explicit scope and evidence paths. Incomplete required work is `FAIL`, with
the durable progress and next action; do not substitute `PASS` from synthetic
software checks. Keep the original Step0 failure distinct from permission to
execute the amended comparison. A3 allows an explicit scientific-rubric FAIL;
that acceptance clause does not turn 14/21 into a scientific PASS.

Write `REPORT_v16.md` with an honest score out of 10 and the three largest
weaknesses. Include the full backlog review, completed findings with CIs,
non-results, active processes and exact continuation steps. If statistics or
selection remain active at the cutoff, say so; do not kill or duplicate them
merely to produce a tidy report. The final chat must be self-contained.

Before publication, stage only explicit portable files, check the registry's
append-only prefix and exclude tokens, absolute local paths and large audio.
Push only `research-v5-panel`. Update only the existing PR #4 body and verify
it remains open/draft in the private repository. Do not comment, message,
merge, mark ready, or modify the delivered v14/v15/D1 packages.
