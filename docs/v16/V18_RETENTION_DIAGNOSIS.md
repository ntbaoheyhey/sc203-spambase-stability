# v18 selected-validation retention: absent collection directory

The first retention attempt failed at 2026-11-09T23:03:43.944850Z:
`FileNotFoundError` for `selected-artifacts/1516185_deg2`. The parent collection
directory had never been created. The original `MemorySelection.retain` uses
exclusive `dest.mkdir()` for each sample and correctly refuses an absent parent.
Its selected recipe was reconstructed and checked before that mkdir; no output
intent, retained sample or new metric was written. The original failure receipts
remain unchanged. The validation metric receipt count remains 21,521.

The fix is only in the v18 retention wrapper: create the collection root before
invoking the unchanged retention entry point. Per-sample exclusive creation,
recipe/PCM/float identity checks, runtime, budgets and no-rescore rules remain
unchanged. Do not modify any source pinned in the selection or preregistration.
Generated-audio controls call the original retention method: reproduce the absent
parent failure, then verify exact PCM retention; refuse an existing incomplete
sample without overwriting it; and refuse a changed reconstruction.

After this diagnosis and passing controls are committed, the single authorized
diagnosed restart uses `execute_once.py retention-recovery`, with an exclusive
new receipt directory. It verifies the exact original failure and absent root.
Any second occurrence stops this step. No controller, search, selection or
metric call is repeated. Fixed-B1 test outputs remain blinded until the freeze
is also committed. Preregistration was committed as f29c9ba9 during retention;
that order is independent of retention and still precedes all test access.

Evidence: `v18/retention-execution/result.json`, the original redacted attempt
under `b1-official-validation/selected-retention/attempts/0000/`, and
`v18/retention-controls.json`, under the v16 output root.

The first generated test pass exercised the two refusal cases but its successful
retention fixture used a system temporary directory outside the repository.
The existing portable-artifact check correctly refused that fixture path.
Move only the generated fixture under `.qa/`, retaining the real artifact check.
This development-test error did not touch any official sample or receipt.
