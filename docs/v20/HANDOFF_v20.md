# v20c handoff

Updated 2026-11-10T10:00:52.136470+00:00. User confirmed using the latest attachment. Branch research-v5-panel; pull confirmed current. C* 1400/1400 sealed; never rescore.

v20c authorizations: remove the 12-new-T4-hour cap and ledger gate 58; actual weekly quota and completion feasibility remain mandatory. Six explicit profiles allowed: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie. Authenticate via src/sonic_panel/kaggle_accounts.py and verify identity; new accounts need verified private asset mappings. Keep every GPU session and running total. Only nine baseline FAD reproduction tolerances become 1e-6; every other tolerance/specification stays fixed. The train-only causal ablation is approved before G2. G4 is still unauthorized.

S2-lite COMPLETE: 23 groups each for fixed B1 and exploratory C*, 1400 samples, CPU 451.058 s, zero metric/model calls. B1-0/B1-C FAIL; C* EXPLORATORY FAIL; C6/C7 NA where validation normalizers are absent. Baseline reproduction and all approval receipts were committed before the single analysis. Read REPORT_PHASE_A.md and sealed outputs, never rerun.

G1 PASS: 34/34 invertible fits, max 7.427654 s/clip. Power estimates require 64 mel-SSIM / 54 PQ sources, above dev-1 N=24; do not silently enlarge. Both V/S remainder shards COMPLETE; no fresh-test scoring. Codec generation dev-2 COMPLETE. Watcher PID 4391 alive, status-only, no root STOP. Existing jobs (never resubmit):
- aajayagh/sc203-v20-codec-generate-1-20261110 — kernel 144161954, version 1, RUNNING
- aajayagh/sc203-v20-ablation-generate-1-20261110 — kernel 144172161, version 1, QUEUED
- lquangnhtt/sc203-v20-ablation-generate-2-20261110 — kernel 144175207, version 1, RUNNING
- aajayagh/sc203-v20-visqol-setup-1-mirrorfix-20261110 — kernel 144175220, version 1, RUNNING
- lquangnhtt/sc203-v20-visqol-setup-2-mirrorfix-20261110 — kernel 144175233, version 1, RUNNING
- lquangnhtt/sc203-v20-codec-score-dev-2-20261110 — kernel 144175434, version 1, RUNNING
- aajayagh/sc203-v20-codec-comparison-1-20261110 — kernel 144176814, version 1, QUEUED
- lquangnhtt/sc203-v20-codec-comparison-2-20261110 — kernel 144176842, version 1, QUEUED

Causal decision tree, locked before ablation outcomes: codec loss R0→R2 >=70% of R0→R3 permits M1 G2/G3; generation R2→R3 >=50% motivates a design-only partially noised E(X)/SDEdit proposal and reporting before G2; timing-dominated loss requires restating the SSIM interpretation. Any non-codec branch waits for the user before G2. G2 must wait until the full ablation decision tree is written. Initial ablation is 40 of the 48 train sources, stratified seed 20261110; one extension to about 100 train sources only if H1–H4 is within 0.01 of its threshold. Existing 200-test-source codec work remains descriptive and never selects a method.

Next: collect terminal summaries; finish ViSQOL synthetic setup and codec/ablation generation; package complete-source CPU scoring with imported metric caches only after dependencies finish. Public comparison already submitted once: DAC, EnCodec, SAME-L; GenAE public weights not verified. New comparison revisions/hashes and implementations pinned at 30df4fea. Train metrics/latent/sensitivity helpers are prepared and four synthetic controls passed with the canonical device interpreter and scripts/v16 on PYTHONPATH. No ablation research metric launched yet. G2 stays closed. All commits use .qa/v20c_commit.py shared publication lock; preserve unrelated dirty artifacts.

Resume prompt: docs/v20/RESUME_v20.txt.
