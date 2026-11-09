# v18 state check — before any restart

Audit UTC: 2026-11-09T22:15:11.538300+00:00 (10 November, Vietnam).
Branch: `research-v5-panel`. Fetch and fast-forward-only pull completed;
local and remote Git HEAD were `7f354354d9090c189d6766ff8f9ce33ff7f1cc7e`.
The new commit relative to the prompt's `371930c4` records the prior user stop.
PR #4 was read through the connector: private repository, open, draft, not
merged. Its cached head was older than Git's freshly fetched head; Git is the
head authority. No PR metadata, comments, messages or visibility were changed.

## Verified counters and integrity

| Counter | Observed |
|---|---:|
| Original trial slots | 150 |
| COMPLETE / FAIL | 148 / 2 |
| Slots in each of five folds | 30 |
| Unique sampled configurations | 150 |
| Completed outer-fold results | 5 |
| Final candidate indexes | 124 |
| Final EVALUATED / UNAVAILABLE | 122 / 2 |
| Validation metric intents / results | 20,816 / 20,813 |
| Validation intents without result | **3** |

`scripts/v18/audit_state.py` validates all 599 journal events, revision order,
previous-event hashes, event hashes, every retained snapshot hash, exactly one
legal transition sequence per slot, all completed-trial evidence references,
the final union, all outer indexes and the 124 final indexes and their referenced
artifacts. The final indexes are exactly the first 124 configurations in the
original sorted union. No duplicate, missing or out-of-chain journal event was
found. No journal or scientific artifact was changed.

Last journal event: revision 598, `TRIAL_COMPLETED`,
`2026-11-09T11:22:12.488893+00:00`.
Journal SHA256: `50cd06de4325bce3492fa2856dfaa05e0711d00b30dd7bc233dd620f44be61f3`.
It exactly matches the pin recorded by the successful recovery launch at
`2026-11-09T13:20:49.940840+00:00`.

All observed controller, study-journal, budget, fixed-controller and watcher
singleton locks were unheld. No matching watcher, validation controller/child
or fixed analysis process was alive. Lock paths and the process audit are in
`outputs/v16_20261108T162135Z/v18/state-check.json`.

## 112 versus 124

The 150-slot Optuna journal was already complete before the final comparison.
Final comparisons do not append new trial events: they create immutable indexes
pointing to content-addressed artifacts. Calling them additional trials or
claiming their results are new hash-chain events would be incorrect.

The independently checked index timeline records:

| UTC on 9 November | Final indexes | Event |
|---|---:|---|
| 13:18:02.924750 | 110 | Last completed index before the known ambiguity refusal |
| 13:18:24.455442 | 110 | Attempt 0007 stopped on the expected no-repeat refusal |
| 13:20:49.940840 | 110 | Documented final-availability adapter launched |
| 13:21:14.703278 | 111 | Original failed slot 4 marked UNAVAILABLE |
| 13:22:23.994707 | **112** | New EVALUATED result `c6632dd4...` persisted |
| 13:27:05.178080 | 117 | Original failed slot 0 marked UNAVAILABLE |
| 13:36:24.324297 | **124** | Last completed index before the explicit user STOP |

At 112, there were 111 EVALUATED + 1 UNAVAILABLE; at 124 there were
122 EVALUATED + 2 UNAVAILABLE. Thus these are successive states of the same
final-comparison counter, not a reset or a changed trial budget. The watcher
independently recorded 124 at 13:36:52.756422 and again at 13:38:29.377391.
The new post-recovery result has a valid index/artifact hash and belongs to the
same union and unchanged journal. The final store is content-addressed, not an
extension of the trial journal's event chain.

Qualification: the precise time of the user's earlier 112 report is not
retained here. The existence and order of the 112 and 124 states are verified
from retained file timestamps, artifact hashes and watcher receipts; assigning
a specific earlier chat message to 13:22 is an inference, not a verified fact.

## Recovery used and the last stop

Attempt 0007 ended with `Model worker failed: Ambiguous metric invocation;
automatic repetition refused`. The committed
`resume_validation_final_availability.py` installed the exact-request adapter
from `b1_final_availability.py`; it did not retry either lost call or allocate
another trial. Attempt 0008 added 14 final indexes, including both disclosed
UNAVAILABLE entries.

The user STOP was written at `2026-11-09T13:36:52.509905+00:00`.
Attempt 0008 ended at `2026-11-09T13:36:53.173790+00:00`, with raw status FAIL
and error `Model worker failed: STOP requested; retain all partial files`.
This is an explicitly requested stop wrapped by the remote worker; the original
receipt remains unchanged.

The user's new `tiếp tục nhé` confirms clearing that prior stop after the
explicit clarification in this chat. Both old STOP files have been archived
with their contents/hashes in `v18/resume-authorization.json` under the output
root and removed. No controller or watcher has restarted at this checkpoint.

## Newly discovered unresolved request — requires a coverage decision

In addition to the two documented lost requests, attempt 0008 wrote metric
intent `70fa527f09a62273083075360b3da598cefdfcf795143776f17db06d26e29a47`
at `2026-11-09T13:36:51.563087+00:00`, 0.947 seconds before STOP.
It has no `result.json` or `complete.json`. A read-only search of validation
execution, provider-lineage and study artifacts found its PCM hash only in the
intent and render receipt, not in a persisted score bundle.

- Sample: `1558414_deg2`; target label: `comp`; requested branch: B1-0.
- Original slot 37, fold 1, trial 7 remains **COMPLETE** for its inner-CV work.
- Config: transfer `route`, alpha `0.7753897217546442`, time width `9`,
  frequency width `1`, clamp `10`.
- Config hash: `dd9721f0fa9e076fcfd1be5aaf05df039130275c5349043ec63114ed4c520af8`.
- Intent SHA256: `ec9caec30dccc0e6943051e8257d822ca353668184fe8116b866521f0755301d`.

`MemorySelection.evaluate` persists an intent before the metric call and checks
STOP before writing a result. The evidence establishes an interrupted invocation
with no persisted result; it cannot establish how far the numerical call ran.
Repeating it would violate v18's unconditional no-repeat rule. A surviving
render receipt or completed inner-fold score cannot substitute for this missing
sample's final-validation score.

The old resume entry point also refuses this third ambiguous call, the latest
STOP error, and its already existing continuation directory. Blindly relaunching
it would be an avoidable failure. No such launch was attempted.

Proposed continuation, subject to explicit approval: retain all 150 original
slots and their 148 COMPLETE / 2 FAIL statuses; classify only this exact third
request's configuration UNAVAILABLE in the final union; finish the other
original candidates without changing any threshold or objective. Final coverage
would then be 147 EVALUATED + 3 UNAVAILABLE, if no further failure occurs.
The original A2 requirement of exactly two unavailable candidates would need a
disclosed amendment; it must not silently be reported PASS as written.

No B1 official-test sample, S2 metric output, C* test score, or test-dependent
selection has been read or performed. GPU use: zero.

Evidence: `outputs/v16_20261108T162135Z/v18/state-check.json`, the original
validation attempts 0007/0008, final-availability continuation receipts, and
watch/status.jsonl. The full timeline and exact evidence hashes are machine-readable.
