# Committed selection and one-time test execution: synthetic verification

Thirty controls pass in `outputs/v16_20261108T162135Z/b1-frozen-test-controls/result.json`. They use invented scores and isolated local Git repositories without remotes. No real `FROZEN_SELECTION_v16.json`, official-validation trial or selected-test score is created.

`b1_frozen_test.py` requires the selection outcome, freeze and test manifest to be committed. It compares their on-disk and staged bytes with HEAD and binds the last relevant commits, content hashes, runtime and implementation to one durable evaluation registry per fixture repository. The freeze must exactly match the selected configuration, routes, normalizers and fitting sources. Selection/test source overlap, changed runtime, edited locks, staged changes and a second writer are rejected before scoring.

Each sample has one durable intent, then a durable score, then a completion event. A restart reuses completed scores. If interruption occurred after saving the score but before the completion event, it completes that same event without calling the scorer again. If an intent exists without a durable result, the outcome is ambiguous: automatic rescoring is refused. Changing or recommitting the freeze cannot reset the repository-wide test registry. Completed-score mutation is detected. STOP prevents the next score call.

These checks establish execution-order and recovery behavior only. The synthetic callback returns invented metrics; this is not evidence that an upstream evaluator executed, that a real metric cache has valid provenance, or that the original scientific gates passed. Official-data scope is explicitly rejected before file creation. A future adapter must bind the actual verified input/render/metric receipts, frozen route application, complete test inventory and original/amended gates before it may call this machinery. The current real-data adapters remain disconnected.

Evidence: `scripts/v16/b1_frozen_test.py`, `scripts/v16/test_b1_frozen_test.py`, and the launch/intent/result receipts. Existing evaluation failures and success thresholds are unchanged.
