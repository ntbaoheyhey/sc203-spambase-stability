# V4 released test60 independent primary verification

C1-006 VERDICT at 2026-11-20T02:08:47.773966+00:00 releases the exact full test60 aggregate at cbbefac0557d5e6cbe0c8cee2d7ba988bade083e. C3 verifies the complete60-source provenance and48-source vocal primary. This is no authorization to tune methods or open other official-test records.

Code is written from PREREG_LOCALISATION.md and LOCALISATION_IMPLEMENTATION.md prose plus source/result schemas. C1 implementation has not been read or imported. Commit and push the independent source before implementation comparisons. Keep the original CLEAN_ROOM.md tolerances unchanged.

Use cohort order, vocal then no_vocal, lexical groups and8/2 members per cell. Draw10000 paired source resamples using default_rng seed20261118. Reconstruct the empirical envelope from the fixed TRAIN calibration and raw cross-separator C distances; reuse the same envelope aligned. Recompute scalar metric losses from self-quality minus candidate-quality. Recompute all11 primary summaries per model/mode and the locked majority/veto/subreason rules.

Missing/coverage checks cannot silently remove a source. All scientific arithmetic, including floor construction and bounds, runs on Kaggle. Mac performs serialization, metadata identity and hash checks only.

This first package covers primary operational verdict and floor/loss arithmetic. It does not rescore waveform metrics or certify secondary head/tail, class/group, pitch, leakage or no-vocal tables. Those remain separate V4 work. Any discrepancy outside the locked tolerance needs a third minimal Kaggle calculation before a FINDING.
