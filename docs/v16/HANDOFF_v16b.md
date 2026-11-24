# v16b handoff - STOPPED BY USER, progress report exported

The latest explicit user request overrides the earlier keep-running instruction:
stop research and export only the verified work completed so far. Do not remove
STOP, restart the watcher, relaunch S2 or continue selection without a new user
request to resume. This is a paused/incomplete research state, not S1-S5 completion.

STOP was created at 2026-11-09T13:36:52Z. Verification at 13:38:29Z confirms
fixed PID 92227, validation PID 80957, worker PID 81306, watcher PID 87838 and
S2 PID 87858 are no longer alive with their expected command signatures.

- S1: 1400/1400 with completion receipt, attempt 0003 at 13:32:14Z.
- S2: dispatched at 13:34:44Z; attempt 0000 failed at 13:34:58Z after 12.146s:
  `Metric invocation association or completion differs`. Zero new model/metric
  calls; no scientific verdict. Root cause not diagnosed in the stop/report task.
- S3: original 150 allocations resolved (148 COMPLETE, 2 FAIL); five outer
  evaluations completed. Final comparison stopped at 124/150 candidate indexes.
  The continuation receipt says FAIL with `STOP requested; retain all partial
  files`, because the worker wraps STOP as a RuntimeError. Preserve that receipt.
- S4: no final selection, freeze or selected test. Do not infer
  NO_NONTRIVIAL_SELECTION from the unfinished comparison.
- S5: no complete-v16b acceptance. Exported a separately labelled progress report.

Deliverables: `docs/v16/BAO_CAO_DUNG_20261109.md` and
`output/pdf/SC203_BAO_CAO_TIEN_DO_20261109.pdf`.
Stop verification and evidence manifest:
`outputs/v16_20261108T162135Z/user-stop-report-20261109/`.
The old cutoff report and acceptance remain unchanged. No GPU was launched.
The historical keep-running handoff is archived as
`user-stop-report-20261109/HANDOFF_v16b_before_stop.md` under the output root.

If explicitly resumed later: inspect the actual failed S2 and stopped S3 receipts
before modifying anything; preserve all prior intents and ambiguous calls. The
watcher must never relaunch S2 automatically after its existing durable intent.
All prior protocol amendments, seven win criteria and validation-only selection
remain in force. A failed bookkeeping audit is not a scientific verdict.
