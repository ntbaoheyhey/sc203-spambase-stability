# v18 completed validation: resource-report-only failure

The continuation ended at 2026-11-09T22:57:20Z with TypeError:
`dict() got multiple values for keyword argument 'headroom_bytes'`.
The original attempt 0009 and its wrapper failure receipts are preserved.

The controller writes final selection, official importance and worker statistics
before calling budget.report(). All three files exist. There are 150 valid final
indexes, exactly 147 EVALUATED and the three approved UNAVAILABLE. The original
150 slots remain 148 COMPLETE + 2 FAIL; journal hash is unchanged. There are
21524 metric intents and 21521 results, leaving only the original approved three.
The complete validation compression ledger passes 8288 unique receipt checks.
No controller or model worker remains alive. The watcher remains alive.

Cause: StudyBudget.report passes headroom_bytes and output_deleted explicitly,
then unpacks the rolling capacity snapshot containing those same names. Python
rejects duplicate keyword arguments even when values agree. This is resource
report serialization, after scientific results were durably stored, not a metric,
selection, statistics, capacity-limit or scientific-provenance failure.

Prospective recovery: commit this diagnosis and generated-metadata controls,
then run recover_completion.py once. It takes controller/journal/budget locks,
verifies the unchanged final summary, original binding, exact importance snapshot,
coverage and journal, and writes a separate completion attestation plus a current
resource snapshot. It never constructs a scorer/provider/trial runner, invokes
metrics, renders audio, recalculates selection or importance, or restarts the
controller. Historical resource counters lost when the process exited stay
unavailable; current allocation must not be presented as the historical peak.

The v18 budget_report adapter preserves audit/capacity checks and merges only
identical duplicate fields, refusing any conflict. Generated controls reproduce
the original exception, check identical-field merging, preserve the original
disjoint case, reject contradictory headroom/deletion claims, and propagate a
capacity failure. The original bound v16 source is unchanged. The retention
wrapper applies this report-only adapter before calling the original retention
entry point, preventing the same serialization defect there.

Evidence: v18/completion-boundaries.json, v18/comp-audit-v2/ledger.json,
v18/validation-continuation/result.json, b1-official-validation/attempts/0009/,
and the original selection/importance under outputs/v16_20261108T162135Z.
No fixed-B1 test metric was opened. No C* test score or GPU work occurred.
