B1 tests whether the restoration edit can be transferred from SonicMaster/VAE outputs back to the input to preserve detail. Run1400 (200 official-test sources ×7 variants) remains the main checkpoint reproduction, and R2-alt474 is the MPS pipeline control. B1 has not been scored and no improvement over SonicMaster is claimed.

The four-page v16 TA addendum was delivered at `7e97845e` before09Nov00:30Z. Every page was visually checked. Its MD/PDF and the delivered v14/v15 packages remain unchanged. Work continues until09Nov13:00Z or a real STOP; this is not Final Z.

Run1400 All: KL×1000 0.8868 [0.8247,0.9504], mel-SSIM0.6114 [0.6028,0.6202], PQ7.6938 [7.6210,7.7620]. These95% intervals use1000source-cluster resamples. Codec deltaSSIM−0.2318 [−0.2407,−0.2235]; restoration versus VAE+0.0638 [+0.0598,+0.0681]. Clipping implementations agree on the same WAVs; the paper's clipping level remains unreproduced. FAD All0.109114 versus paper0.073; sample-size extrapolation does not explain the gap, and bootstrap FAD has rank/bias limitations.

All5600run1400 WAVs and256official-val WAVs are verified. Validation has64distinct sources, only EQ/Dynamics, and zero overlap with run1400. Prereg`11b652c`, support amendment`1acbc21` and research documents`f71e0f59` precede any B1 score. Research includes15new full-text sources,11first-posted2024–2026; B1's14/21direction rubric honestly fails the15threshold. P1-full329 is descriptive/exploratory official test. Selected test scoring requires a committed FROZEN_SELECTION first.

Original technical gates remain closed:387/1400raw timing flags versus14allowed; the unadopted shared-stereo shift leaves142. The original50sample evaluator audit fails139KL checks (maxabsolute KL×1000difference0.0001834631); controlled CPU dispatch does not resolve it. Cached-mean precision diagnostics establish float32 sensitivity, not the original runtime cause. The proposed gate amendment remains pending explicit user approval.

This checkpoint completes synthetic aggregate FAD/guard tables (13controls), integrated analysis (21), prospective transform/PCM identity (85), and source-CV arithmetic (31). The complete4600slot family and absent groups remain visible. Training-only route fits/normalizers cannot use held-out scores. No real trial, selected configuration, method score or new GPU hour results from these controls. Optuna4.5.0 was added without changing any existing package version; persistent scheduling, importance extraction and cache/CV integration are now verified on synthetic fixtures; real selection remains blocked.

The fixed-baseline PQ audit separates preprocessing from external parity. Across150pairs on50locked IDs, changing direct44.1→16kHz to historical44.1→48→16kHz changes PQ by at most0.000264168; direct-minus-historical mean−0.000005441, descriptive sourceCI[−0.000013742,+0.000001089]. Direct released inference still fails4/150external PQ checks at1e-6relative (max8.583e-6). Original tables and failed audit receipts remain; no tolerance is relaxed.

Ledger encumbered35.495520382T4-h<gate58, including run1400 provisional10.460787523 and WS4reservation1.0. WS4runtime upper estimate0.742789h is not exact billing or a credit. Automatic snapshots now display this full ledger instead of the historical v8 total. Launch accounting was already correct; no controller was killed/duplicated and no new GPU was launched.

Listening preparation has26CPU VAE roundtrips/export checks,25synthetic UI checks,2frontend/backend contract checks and Vietnamese/English visual review. Real B1 audio, final kit QA and human sessions remain incomplete. B2 is a266400parameter adapter design; three paper sections have source/claim reviews. These are preparation/design outcomes, not efficacy results.

The repository remains private and PR4 remains open/draft/unmerged. No comments or outside contact. Historical deviation:8absolute-path receipts entered`f71e0f59` and were replaced with portable exports at`4e9b111b`; no history rewrite and A18 retains that deviation. Two current whitespace failures are retained locally with portable derivatives and hash mappings; staging/privacy checks now pass. Historical CI billing limits are not reported as green CI.

- [TA addendum PDF](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/TA_ADDENDUM_DIRECTION_B.pdf)
- [Handoff](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/HANDOFF_v16.md)
- [PQ audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/PQ_PREPROCESSING_AUDIT.md)
- [Prospective source CV](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/WS5_CV_IMPLEMENTATION.md)
- [Step0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/B1_STEP0_CHECKS.md)
- [Pending gate amendment](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/PROPOSED_GATE_AMENDMENT.md)
- [Direction decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/NOVELTY_AND_DIRECTION_DECISION.md)
- [Roadmap](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/PAPER_ROADMAP_v3.md)

The selection continuation verifies durable trial allocation (48 controls), per-study importance (21), cache identity (22) and integrated inner source CV (25). A 150-slot invented-score campaign retained one diagnosed failure and completed 149; failures were not replaced, and a stored result resumed without rescoring. Runtime/configuration/input/cache hashes are bound, ambiguous writes stop the current process, and original 32-control source/receipts remain preserved. Empty/constant/zero-total importance is undefined, never a fabricated uniform ranking.

These are software controls only: zero official-validation trials, zero B1 scores, no frozen configuration and no new GPU hours. Official-val scope is disconnected. Outer winner evaluation, final comparison, verified execution provenance and committed-freeze/test-once integration remain outstanding. Original alignment and KL/PQ parity FAILs, pending amendment, delivered D1 bytes and all locked win criteria remain unchanged.

- [Trial accounting and recovery](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/WS5_TRIAL_ACCOUNTING.md)
- [Score-cache contract](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v16/WS5_CACHE_CONTRACT.md)
