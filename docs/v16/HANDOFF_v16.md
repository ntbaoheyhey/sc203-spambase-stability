# v16 handoff — Final Z cutoff, experiments still running

Semantic checkpoint 2026-11-09T13:07:22.637048+00:00. The requested 2026-11-09 13:00Z cutoff has passed.
Final Z reports the incomplete research state; it does not stop either campaign.
Branch `research-v5-panel`; private PR #4 remains open/draft. The user-approved
KL/PQ/lag amendment remains active. No repeat permission is required.

## Verified current state at the final snapshot

Fixed B1: 1363/1400 durable sample receipts. Validation: all 150 original
slots resolved (148 COMPLETE, two retained FAIL), all five outer evaluations,
and 100/150 final-candidate result indexes. These metadata counts are not
a scientific result. No final selection, freeze or selected-test result exists.
PIDs 92227, 92388 and 92592 remain active in the snapshot. No process was killed,
duplicated, restarted or changed. No new GPU allocation was made.

Evidence: `outputs/v16_20261108T162135Z/campaign-observation-final-z-publication/result.json`.
Free disk: 95.78 GiB. Root STOP was absent.
Completed validation procedure: delta mel-SSIM +0.207969, delta PQ +0.016005;
compression guard 0.084533 exceeds 0.05. This is a validation-procedure estimate,
not a fixed-method win. The conservative ledger remains 35.495520382 T4-hours.

The Final Z outputs are `ACCEPTANCE_v16.json` and `REPORT_v16.md`; incomplete
required research is explicitly marked FAIL. Original 139 KL differences,
four PQ differences, 387 lag flags and all seven win criteria remain retained.

## Exact continuation

1. Inspect the existing controller receipts; never duplicate an active campaign.
2. After all 1400 fixed receipts and the controller completion result, run
   `PYTHONPATH=scripts/v16:src .qa/v14-device/bin/python scripts/v16/b1_official_analysis.py`.
   Review all groups, source CIs, Holm, figures and descriptive lag strata before
   updating B1_TEST_REPORT/FIDELITY_BUDGET or paper review hashes.
3. If validation stops with the exact diagnosed lost-call refusal, inspect its
   actual failure receipt and follow WS5_FINAL_AVAILABILITY.md with the committed
   `resume_validation_final_availability.py`. Preserve failed slots; never replay
   ambiguous calls. Other errors require their own diagnosis.
4. Complete final selection and official importance. If NO_NONTRIVIAL_SELECTION,
   report it without a freeze. Otherwise retain exact validation artifacts and
   commit selection/recovery provenance, then commit FROZEN_SELECTION before one
   selected test. Require fixed completion and fresh storage preflight (initially
   36 GiB retained-output allowance plus 15 GiB headroom).
5. Update results from complete evidence only. Final Z evidence hashes are fixed;
   later progress belongs in a separate report/receipt or an explicit new version.
   No human listening data exist; user recruits. Do not contact anyone.

## Preserved operational and scientific detail

The full prior handoff, including recovery lineage, runtime identity, resource
history, reviewed paper evidence and exact source paths, is retained unchanged:
`handoff/HANDOFF_pre_final_z_20261109T121710Z.md`.
Do not assume the former cutoff watcher remains active after 13:00Z.
The research objective is not complete. The cutoff reporting package is complete
only after its recorded publication verification succeeds.
