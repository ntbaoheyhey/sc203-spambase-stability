# user continue, v20a

The explicit v20a submission resumes the same EXPLORATORY C* pass, attempt 0000, after the earlier user stop. Canonical preflight passed before either flag was removed: 972 sealed samples, 2916 sealed metric requests, zero pending metrics, 30 frozen implementations, 11735 verified file hashes, exact config/environment/numeric runtime.

Only root STOP and outputs/v16_20261108T162135Z/watch/STOP_WATCHER are removed. Their original bytes/hashes are preserved in v20a/stop-flags-before-continue.json; all other stop artifacts and the original attempt 0000 FAIL/STOPPED_PART_B receipts remain unchanged.

Canonical scoring interpreter: .qa/v14-device/bin/python. Watcher interpreter: .qa/v16-metrics311/bin/python. The watcher has s2_auto_launch=false and blind_s2_results=true; it only observes status and never starts scoring or kills a process.

The continuation holds the original selected-controller and launch locks; the original renderer and score-cache locks remain enforced. Existing 972 seals/results are skipped byte-for-byte. No attempt 0001 is created. A new continuation receipt, linked to attempt 0000, is written under v20a; a final collection is created only after all 1400 samples are sealed.

The renderer class is extracted from the hash-verified frozen executor. Only its directory-creation guard is adapted to resume the single authorized intent-only directory 1971212_deg7, preserving that intent. The exact original AST is reconstructed and compared to prove all other renderer code is unchanged. All scientific transform, export, model and cache implementations are imported unchanged. Seven synthetic controls passed without official audio, model inference or metric calls.

No C* or B1 statistics/criteria analysis is authorized here. The final audit uses only identity, hash, request/seal and count metadata. The controller never calls the fixed analysis preparation entry point. No Kaggle/GPU is used.

The initial continuation stopped before any new metric output at the legacy type guard. See v20a/restart-diagnosis.json and OPERATIONAL_DEVIATIONS.md. The one allowed diagnosed restart restores the unchanged v19 install() registration; no further restart is permitted.
