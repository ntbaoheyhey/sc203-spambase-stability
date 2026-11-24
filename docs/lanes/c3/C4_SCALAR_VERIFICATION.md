# C4 independent raw Mel-SSIM and KL audit

All 30 raw rows for each of Mel-SSIM and native candidate-to-clean KL match independently under the unchanged C3 relative tolerance1e-9. Two fixed TRAIN sources1430325/1622914 cover C/X/S_off/S_on/P5 and whole/head/tail. Original waveform hashes and exact support are checked on Kaggle.

The implementation uses the original SonicMaster-eval author recipe and separately installed hash-pinned libraries. Initial independent source9f4b2fac was pushed before C1/C4 implementation inspection. The disclosed second revision corrected the Python3.13 wheel and native KL argument direction. No C1/C4 module was imported.

All ten C4 row files were independently fetched through the read-only API and their hashes match the retained C1 rows. Input, source and output hashes pass. All numerical comparisons ran on Kaggle; local work only verifies hashes and renders their statuses.

This covers raw Mel-SSIM/KL only. PQ, ViSQOL, aligned lag/support, FAD, vocal/extension metrics and the full harness remain outside this result. C2 N still prohibits method/dev/confirm; there is no full baseline FREEZE or completed confirm to certify. Future fairness review must bind FREEZE, BASELINE_PLAN, read logs and one confirm pass.

C1 merged pin: 07ee6d87fb44b01ccc1d66aaf038aa7866607ef1
C4 immutable pin: 8c0027edf41313208c5c379edeabaf7f7b20fd73
Result: outputs/lanes/c3/jobs/c3-c4-mel-kl-r2/collected/c3-c4-scalar/result.json
SHA256: 063900d1ecdc2b3cf703630289a7fba90fa8c9a25d5f200cca126f4d71ee94b4
Submission commit: 6f51e32717aa47b28465ba36c660154aacecbc58
