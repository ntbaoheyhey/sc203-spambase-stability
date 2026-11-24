# Resume validation after a concurrent transaction-name race

At 2026-11-09 01:44:09Z, the storage scan listed a fixed-test archive's temporary hardlink, then tried to stat it after the fixed writer had published and removed that temporary name. The underlying final archive remained. The validation worker stopped at its post-bundle storage audit, after all 232 scalar/PQ receipts for pending slot10 were durably completed. This was a filesystem race, not a measured candidate failure or exhausted disk capacity.

A read-only preflight verified all 232 render/result/completion chains for 58 fitting examples, the exact slot10 configuration, the original 11 allocations (8 complete, 2 historical failures, 1 pending), and the two unchanged historical ambiguous intents. There is no new ambiguous metric. The pending slot can reuse its receipts without repeating a model call; neither failed slot0 nor slot4 is replaced.

The prospective storage adapter resolves only the two known fixed-writer transaction names (`.float.npy.gz.pending` and `.pending-*.json`) to an existing regular published sibling when the temporary name disappears. It accounts for that surviving inode exactly once. Unknown missing files, missing validation files, symlinks and missing publication targets still fail. Immutable completed-artifact checks, original category limits, conservative reservations and 15 GiB headroom remain unchanged. No output is removed or rewritten.

Nine controls passed, including an actual hardlink publication fixture and double-count prevention. The one-use continuation retains the tested invocation-allocation guard: resume slot10, then at most139 new slots, never more than150 total or30 per fold. Original numerical code, score caches, sampler, source folds, protocol, coefficients and test restrictions stay fixed. All prior attempt/failure receipts remain.

Evidence: `outputs/v16_20261108T162135Z/validation-bounded-continuation/budget-refusal-0.json`, `validation-rename-preflight/result.json`, and `concurrent-budget-controls/`. The running fixed controller is preserved.
