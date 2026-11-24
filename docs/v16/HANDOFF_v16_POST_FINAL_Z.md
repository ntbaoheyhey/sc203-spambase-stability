# v16 post-Final-Z handoff — known final comparison failure resumed

Verified 2026-11-09T13:21:47.912906+00:00 (20:21 Vietnam). This is a new status record; the cutoff
report, acceptance and their pinned handoff remain unchanged.

## Current result and process state

- Fixed B1: 1387/1400 durable sample receipts; original PID 92227 remains active.
- Final validation comparison: 111/150 candidate indexes. These include availability outcomes; they are not necessarily 111 successful configurations.
- All 150 original trial slots resolved, 148 COMPLETE and two FAIL; all five outer evaluations exist.
- At 13:18:24Z the validation controller actually stopped with the exact known lost-call refusal. The original attempt 0007 and rolling-continuation FAIL receipts are retained.
- Reviewed continuation started at 13:20:47Z: PID 80957, model child 81306. It uses the committed final-availability adapter and permits zero new trial allocations.
- Metric-result files increased from 20443 to 20458; final indexes increased from 110 to 111. The original journal is byte-identical. Exactly two historical metric intents remain without results and are not replayed.
- No final selection, freeze, selected test, complete fixed analysis or B1 scientific verdict exists. Continuation completion has not yet been observed.
- Root STOP absent; 93.14 GiB free. Conservative encumbered ledger unchanged at 35.495520382 T4h; no new GPU allocation.

## Remaining work in dependency order

1. Finish the remaining fixed samples and require the controller completion receipt. At recent throughput, scoring alone projects to about 20:30 Vietnam; statistics and review take additional unmeasured time.
2. Run the committed `b1_official_analysis.py` in `.qa/v14-device` with `PYTHONPATH=scripts/v16:src`. Keep every comparator/group, all source-bootstrap intervals, Holm correction, target guards, FAD and fidelity budgets. Review figures and run the prepared descriptive lag strata.
3. Let the diagnosed final-availability continuation finish. Preserve original failures and report unavailable configurations. Inspect its actual result; no blind retry of a different error. Complete official selection and importance, and compare importance against the supplemental completed-trial analysis.
4. If the final outcome is NO_NONTRIVIAL_SELECTION, report it without creating a freeze. Otherwise retain exact selected-validation artifacts, commit selection/runtime/importance and the successful continuation intent/result, then create and commit FROZEN_SELECTION before one selected-test pass. Fixed completion and fresh storage preflight remain required.
5. Review the selected-test result if applicable; update B1_TEST_REPORT, FIDELITY_BUDGET, relevant paper sections/review receipts and current report from complete evidence. Preserve the Final Z snapshot in an explicit new version rather than silently invalidating its evidence pins.
6. Human listening remains pending. The kit is technically ready; user recruits. No messages or recruitment by the agent. B1-learned/B2 training remains conditional on the failed research-readiness gate and earlier evidence; it is not an immediate pending launch.

## Resume rules and evidence

No repeat KL/PQ/lag approval is needed. Keep all seven win criteria, every test
sample and the two failed validation slots. Selection remains official-val only.
Do not duplicate PID 92227 or 80957. If either exits, inspect its actual receipt.
The cutoff report is delivered; the research objective is still unfinished.

Current observation: `outputs/v16_20261108T162135Z/campaign-observation-post-final-status-1322/result.json`.
Recovery dispatch: `outputs/v16_20261108T162135Z/final-availability-dispatch/`.
Recovery intent/result location: `outputs/v16_20261108T162135Z/validation-final-availability-continuation/`.
Original failure: `outputs/v16_20261108T162135Z/b1-official-validation/attempts/0007/result.json`.
Read `WS5_FINAL_AVAILABILITY.md`, `WS5_SELECTION_RECOVERY_PROVENANCE.md`,
`WS5_SELECTED_TEST_EXECUTION.md`, and the preserved cutoff `HANDOFF_v16.md`.
