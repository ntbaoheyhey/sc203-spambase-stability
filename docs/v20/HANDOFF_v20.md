# v20c handoff

Updated 2026-11-10T09:07:05.774041+00:00. User confirmed continuing with the latest v20c attachment after briefly pausing it. Authorization addendum committed at 83f9c048; FAD-only amendment at 5ee86ba0; passing baseline receipt at ad3cdf64. Baseline: 138 fidelity cells exact, 27 scalar means within original tolerance, nine FAD cells within the new 1e-6 tolerance. No fixed-B1 number or C* criterion read yet; next: single S2-lite controller using the tested independent implementation, fixed first then EXPLORATORY C*. C* remains 1400/1400 sealed, no rescoring.

v20c authorizations: remove the 12-new-T4-hour cap and ledger gate 58; actual weekly quota and completion feasibility remain mandatory. Six explicit profiles allowed: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie. Authenticate via src/sonic_panel/kaggle_accounts.py and verify identity; new accounts need verified private asset mappings. Keep every GPU session and running total. Only nine baseline FAD reproduction tolerances become 1e-6; every other tolerance/specification stays fixed. The train-only causal ablation is approved before G2. G4 is still unauthorized.

G1 COMPLETE/PASS: 70 clips from ten sources, 34 invertible fits, all converged, maximum 7.427654 seconds/clip. Prospective 80% power estimates require 64 sources for mel-SSIM and 54 for PQ, above fixed dev-1 N=24; do not enlarge dev-1 silently. Calibration 50 samples/150 X/V/S pairs complete; scalar MAE SSIM 7.8478e-9, KLx1000 1.9583e-5, PQ 3.4014e-7. Pilot 70/70 completed; remaining generation excludes these IDs.

Watcher PID 94995 is alive and status-only; root STOP absent. Existing kernels, each version 1, are running and must not be resubmitted or interrupted:
- aajayagh/sc203-v20-generation-remaining-1-20261110
- lquangnhtt/sc203-v20-generation-remaining-2-20261110
- aajayagh/sc203-v20-codec-generate-1-20261110
- lquangnhtt/sc203-v20-codec-generate-2-20261110
Consult v20b/kaggle-runs.json, submission.json, latest-status.json and WAKE flags before any collection/launch. The registered G1 job aajayagh/sc203-v20-g1-20261110 is complete and its result is collected. No second controller; shared publication lock for all commits. Preserve unrelated dirty artifacts.

Causal decision tree, locked before ablation outcomes: codec loss R0→R2 >=70% of R0→R3 permits M1 G2/G3; generation R2→R3 >=50% motivates a design-only partially noised E(X)/SDEdit proposal and reporting before G2; timing-dominated loss requires restating the SSIM interpretation. Any non-codec branch waits for the user before G2. G2 must wait until the full ablation decision tree is written. Initial ablation is 40 of the 48 train sources, stratified seed 20261110; one extension to about 100 train sources only if H1–H4 is within 0.01 of its threshold. Existing 200-test-source codec work remains descriptive and never selects a method.

Next: finish S2-lite; collect current jobs; register/implement causal ablation with cache reuse, latent tests, ViSQOL/sensitivity and public-weight codec comparisons; only then follow the decision tree for M1. The codec dev cache must be reused by G2. Fresh test remains V/S generation only, no clean-target retrieval or score. Resume prompt: docs/v20/RESUME_v20.txt.

Latest: S2-lite COMPLETE at 09:01:32Z, fixed/C* 23 groups each, 1400 samples, CPU 451.058 s, no metric/model calls. Fixed B1-0 and B1-C FAIL; C* EXPLORATORY FAIL, C6/C7 NA for missing validation normalizers. Reports, sealed results and the metadata-only 40-source ablation prereg/manifest committed and pushed at ba509311. No ablation generation or scoring yet. Four existing kernels RUNNING on latest polls. Watcher 94995 died from a scalar process-registry entry; schema repaired, restart pending. Next: restore watcher; implement/test and commit ablation workers, use pinned private assets on authorized accounts, finish literature and public-weight verification; G2 stays closed.
