# SC203 v21 live state
Updated UTC: 2026-11-10T18:22:23.362162+00:00; overwritten after each step (maximum 60 lines).
Phase/step: v21 stop on repeated remote bootstrap DNS failure
Exact next action: Drain current read-only collectors; verify cooperative watcher exit; finalize STOP_REPORT, STATE and HANDOFF and push. Further science requires explicit continuation.
Branch: research-v5-panel; last verified pre-checkpoint HEAD: `b1674969abf01aa9f14e12bfcab7d92d6e9832cc`.
Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).
Evidence: `outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-10T182223.362162+0000/evidence.json`; status is copied from timestamped receipts, not a new remote poll.
Disk free: 160.666 GB (160665505792 bytes); minimum 50 GB (AUTHORIZATION.md:63).
STOP files present: ["outputs/v16_20261108T162135Z/watch/STOP_WATCHER"].
Jobs below retain original identities; terminal status does not mean collection is complete.
| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Metadata collection |
|---|---|---|---|---|
| aajayagh | aajayagh/sc203-v20-codec-generate-1-20261110 / 144161954 | 2026-11-10T08:12:58.491774+00:00 | COMPLETE / 2026-11-10T16:27:57.610908+00:00 | 450 file hashes PASS |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-1-20261110 / 144203362 | 2026-11-10T13:07:23.985730+00:00 | COMPLETE / 2026-11-10T18:14:07.787127+00:00 | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-2-20261110 / 144203375 | 2026-11-10T13:07:29.901255+00:00 | COMPLETE / 2026-11-10T17:35:20.377647+00:00 | 8797 file hashes PASS |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-3-20261110 / 144203381 | 2026-11-10T13:07:34.843718+00:00 | COMPLETE / 2026-11-10T16:42:02.768750+00:00 | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-4-20261110 / 144203392 | 2026-11-10T13:07:39.900562+00:00 | COMPLETE / 2026-11-10T17:35:20.910796+00:00 | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-codec-score-dev-1-4part-1-20261110 / 144243523 | 2026-11-10T17:32:04.192807+00:00 | COMPLETE / 2026-11-10T18:14:07.741970+00:00 | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-codec-score-dev-1-4part-2-20261110 / 144243587 | 2026-11-10T17:32:29.568981+00:00 | ERROR / 2026-11-10T18:01:52.565776+00:00 | 0 file hashes PASS |
| sirvesta128 | sirvesta128/sc203-v20-codec-score-dev-1-4part-2-20261110-dns-recovery / UNASSIGNED | 2026-11-10T18:10:13.076836+00:00 | SUBMISSION_UNRESOLVED / 2026-11-10T18:10:13.076836+00:00 | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-codec-score-dev-1-4part-2-20261110-r1 / 144248761 | 2026-11-10T18:12:47.440993+00:00 | ERROR / 2026-11-10T18:19:50.701139+00:00 | 0 file hashes PASS |
| tietietie | tietietie/sc203-v20-codec-score-dev-1-4part-3-20261110 / 144243602 | 2026-11-10T17:32:38.593629+00:00 | COMPLETE / 2026-11-10T18:14:07.110682+00:00 | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-codec-score-dev-1-4part-4-20261110 / 144243621 | 2026-11-10T17:32:46.377661+00:00 | COMPLETE / 2026-11-10T18:14:07.110675+00:00 | INCOMPLETE / no receipt |
Job sources: `outputs/v16_20261108T162135Z/v20b/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.
Observed local processes (from `ps`, full sanitized commands in evidence):
- 41204     1    20:25 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python tools/v16_watch.py
- 41205 41204    20:25 /usr/bin/caffeinate -dimsu .qa/v16-metrics311/bin/python tools/v16_watch.py
- 44436 44379    08:18 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/ablation-score-2-1
- 44437 44379    08:18 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/codec-score-dev-1-4part-1
- 44438 44379    08:18 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/codec-score-dev-1-4part-3
- 44439 44379    08:18 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/codec-score-dev-1-4part-4
Blockers: ACTIVE STOP: repeated bootstrap_pypi_dns; sole permitted recovery exhausted; no further scientific operation
Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.
Authorization: AUTHORIZATION.md:46–49 (remote data), :57–67 (state/re-entry); six profiles at :33.
v21c fix-1 — user 2026-11-10 17:54Z: continue; local tooling errors are repairable, not stop reasons. Save multiline helpers under .qa/v21/scripts/, py_compile before execution. Only use the worktree in ONBOARDING_CHECK; preserve collector 13589; one diagnosed dev-1 part 2 recovery permitted.
Forbidden: fresh-test scoring; resubmission; rescoring sealed results; other Kaggle profiles; merge/publication; <50 GB free; killing caffeinate 68504.
Also forbidden: new test audio, test-driven choices, unrelated-project changes; browser/computer control remains stopped by user.
No Phase R group verdict yet; F0/F1/F2 remain gated. No partial group statistics.
AMENDMENT-2 (user 2026-11-10 17:24Z): Phase R needs no new audio; metadata has no audio hashes and must never block Phase R. Prior STOP_REPORT is superseded.
FGD train provenance: commit pinned HF revision tree path/size/LFS SHA256 before download; verify stored shard bytes/size; one re-download on mismatch, second mismatch STOP; non-LFS ETag+size marked weaker.
FGD decoded clip first-seen hashes go to registry; reuse must match. Cross-check source IDs and official TRAIN split against verified metadata, zero test/validation. Asset STOP means failure of amendment-2 B.1–B.4.
DO NOT STOP UNTIL DONE (user 2026-11-10 17:07Z; AUTHORIZATION.md persistence amendment).
DONE: F2 freeze/prereg committed+pushed, or evidence-backed stop: non-codec Phase R; F0.1 FAIL; identical prior; root STOP; required asset not hash-verifiable; all six quotas exhausted; required authorization missing; repeated remote/scientific/metric/asset/data-integrity failure only.
Running jobs, phase transitions and diagnosable errors do not end the turn. While waiting: serialized read-only polls <=9 min plus novelty/design, adapter tests after novelty, train metadata audits or next bundles; scientific gates remain closed until met.
Before pausing output: write exact next action here and execute it. Only at DONE finalize STATE/HANDOFF, stop watcher with STOP_WATCHER (not external caffeinate), push and report section 7.
Before each step: append PROGRESS with phase/step, authorization line, duplicate check and account/quota; after it update STATE and commit/push exact task paths.
After compaction/gap >15 min, before submit/download/GPU spend, or uncertainty: read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only; reconcile HEAD/receipts before action.
Resume: Read STATE → AUTHORIZATION → HANDOFF → PROGRESS and pull/reconcile; continue Phase R original collections and HANDOFF steps 2–6 across six accounts. Amendment-2 supersedes the audio-hash stop; no fresh-test scoring.
