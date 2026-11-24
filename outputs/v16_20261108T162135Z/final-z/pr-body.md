This draft reproduces the SonicMaster checkpoint on its original dataset and tests B1 spectral edit transfer to recover detail lost by the VAE. Run1400 (200 official-test sources, seven variants each) is the main reproduction; R2-alt474 is the pipeline/device control. P1-full329 remains exploratory. Training from scratch, the full 7,000-example evaluation and every paper experiment have not been reproduced.

Final Z snapshot at 2026-11-09 13:07 UTC: 1,363/1,400 fixed B1 sample receipts and 100/150 final-candidate result indexes. The existing campaigns remain active. No complete B1 verdict, final configuration, freeze or selected test exists. The cutoff package records incomplete research; it does not claim a scientific win.

Run1400 All: KL ×1000 0.8868 (source-bootstrap 95% CI [0.8247, 0.9504]), mel-SSIM 0.6114 [0.6028, 0.6202], PQ 7.6938 [7.6210, 7.7620]. Paper values are 0.888, 0.609 and 7.705. FAD 0.109114 exceeds the paper's 0.073; the finite-pool sample-size analysis does not explain that gap.

All 150 original validation allocations resolved (148 complete, two retained failures), with five outer evaluations and supplemental fANOVA/PED-ANOVA. The outer selection procedure gives pooled delta mel-SSIM +0.207969 and delta PQ +0.016005, but fails the compression target guard (0.084533 > 0.05). Only three of five folds are feasible. These are validation-procedure findings, not fixed-method test efficacy. Final selection and its official importance remain unfinished.

The approved KL/PQ/lag amendment retains all audio, 139 external KL discrepancies, four PQ discrepancies, 387 lag flags and all seven win criteria. Selection uses 72 official-validation examples/64 sources (64 T4, eight MPS), with sparse EQ/Dynamics coverage and prior pilot exposure disclosed. No ambiguous metric call may be replayed. Any feasible final choice requires committed provenance and FROZEN_SELECTION before one test pass.

Delivered: 5,600 verified WAVs; 98 overlap comparisons; canonical clipping analysis; source-bootstrap baseline tables; FAD sensitivity; 15 new full-text readings; a partial EQ oracle; listening kit technical QA (no human sessions); the four-page D1 addendum; reviewed paper sections. Direction rubric remains 14/21 FAIL, and learned training is not recommended. Conservative encumbered budget is 35.495520382 T4-hours; this continuation added no GPU allocation.

Final Z acceptance records unmet A5/A6/A7/A17/A18 and explicitly scoped passes elsewhere. The self-grade is 6/10. Complete B1 statistics, final selection/freeze/test, broad validation and human listening remain pending.

Review: [Final report](docs/v16/REPORT_v16.md), [Acceptance](docs/v16/ACCEPTANCE_v16.json), [TA summary](docs/v16/TA_QUICK_STATUS_20261109.md), [Handoff](docs/v16/HANDOFF_v16.md). Keep PR #4 private and draft; no merge, public release or outside contact.
