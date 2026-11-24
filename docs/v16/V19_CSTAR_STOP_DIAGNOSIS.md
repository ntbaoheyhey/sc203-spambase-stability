# C* v19 — explicit user stop, EXPLORATORY

The user requested stopping C* after the prior handoff had left it running. At 2026-11-10T02:46:47Z the existing scorer was suspended at 972 complete sample seals, with no unpersisted metric or render intent. The watcher stopped cleanly via its stop flag. Root STOP was written while the scorer was suspended, then the same PID continued only to observe the cooperative stop and exit at 02:46:54Z. No new controller, second test pass, score replay or data deletion occurred.

The scorer had already passed the next renderer's initial guard before suspension. On continuing, it created a render intent for `1971212_deg7`, then its guarded input load raised the expected `InterruptedError` before any render output or metric request. That intent-only directory is preserved. All 972 completed samples and 2916 metric requests retain verified results/seals; zero metric intents lack a persisted result. Both processes are absent and all inspected locks are released.

The original inner receipt records `FAIL`; the outer receipt records `STOPPED_PART_B`, with `STOP requested; retain all partial files`. These are operational user-stop statuses, not estimates of method efficacy. 428 samples remain incomplete. The complete C* criteria, aggregate statistics, selected RMS and absent-stratum analysis are unavailable. Do not drop the missing samples, impute them, report a full-test verdict or invoke the complete-analysis entry point on this partial checkpoint.

Under the current v19 protocol, no automatic restart after metric output or second C* test pass is permitted. No continuation was launched. Root STOP remains present pending the user's next instruction and explicit resolution of the protocol constraints.

Evidence: `outputs/v16_20261108T162135Z/v19/user-stop/result.json`, `user-stop/completed-evidence-index.json`, `v19/selected-run-result.json`, and `b1-selected-test/attempts/0000/result.json`. Measured selected-scoring CPU lower bound is 8166.51456 seconds. GPU hours added: 0.
