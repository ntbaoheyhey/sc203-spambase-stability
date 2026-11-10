# SC203 v21 live state
Updated UTC: 2026-11-10T17:10:06.040818+00:00; overwritten after each step (maximum 60 lines).
Phase/step: R/four dev-1 codec bundles prepared, zero submitted
Exact next action: Read current owner policies for the five kernel sources in v21/dev1-distribution.json, add only the four destination usernames as private Viewers preserving members, read back and verify unchanged versions; checkpoint each grant, then verify each recipient source mapping before submission.
Branch: research-v5-panel; last verified pre-checkpoint HEAD: `b353c454975e24db2aa28a34221b2ff0334b936b`.
Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).
Evidence: `outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-10T171006.040818+0000/evidence.json`; status is copied from timestamped receipts, not a new remote poll.
Disk free: 162.368 GB (162368040960 bytes); minimum 50 GB (AUTHORIZATION.md:63).
STOP files present: [].
Jobs below are original identities; terminal status does not mean collection is complete.
| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Metadata collection |
|---|---|---|---|---|
| aajayagh | aajayagh/sc203-v20-codec-generate-1-20261110 / 144161954 | 2026-11-10T08:12:58.491774+00:00 | COMPLETE / 2026-11-10T16:27:57.610908+00:00 | 450 file hashes PASS |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-1-20261110 / 144203362 | 2026-11-10T13:07:23.985730+00:00 | RUNNING / 2026-11-10T16:44:15.265990+00:00 | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-2-20261110 / 144203375 | 2026-11-10T13:07:29.901255+00:00 | COMPLETE / 2026-11-10T16:44:19.812794+00:00 | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-3-20261110 / 144203381 | 2026-11-10T13:07:34.843718+00:00 | COMPLETE / 2026-11-10T16:42:02.768750+00:00 | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-4-20261110 / 144203392 | 2026-11-10T13:07:39.900562+00:00 | RUNNING / 2026-11-10T16:42:07.728638+00:00 | INCOMPLETE / no receipt |
Job sources: `outputs/v16_20261108T162135Z/v20b/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.
Observed local processes (from `ps`, full sanitized commands in evidence):
- 37847     1 05:12:52 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python tools/v16_watch.py
- 92453 92377    25:51 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/ablation-score-2-2
- 68504 37137 03:19:49 caffeinate -i -s
Blockers: Prepared bundles require private source access verification; no fresh jobs submitted. | Existing lquangnhtt collector owns account lock; do not duplicate it.
Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.
Authorization: AUTHORIZATION.md:46–49 (remote data), :57–67 (state/re-entry); six profiles at :33.
Forbidden: fresh-test scoring; resubmission; rescoring sealed results; other Kaggle profiles; merge/publication; <50 GB free; killing caffeinate 68504.
Also forbidden: new test audio, test-driven choices, unrelated-project changes; browser/computer control remains stopped by user.
No Phase R group verdict yet; F0/F1/F2 remain gated. No partial group statistics.
DO NOT STOP UNTIL DONE (user 2026-11-10 17:07Z; AUTHORIZATION.md persistence amendment).
DONE: F2 freeze/prereg committed+pushed, or evidence-backed stop: non-codec Phase R; F0.1 FAIL; identical prior; root STOP; required asset not hash-verifiable; all six quotas exhausted; required authorization missing; same failure twice.
Running jobs, phase transitions and diagnosable errors do not end the turn. While waiting: serialized read-only polls <=9 min plus novelty/design, adapter tests after novelty, train metadata audits or next bundles; scientific gates remain closed until met.
Before pausing output: write exact next action here and execute it. Only at DONE finalize STATE/HANDOFF, stop watcher with STOP_WATCHER (not external caffeinate), push and report section 7.
Before each step: append PROGRESS with phase/step, authorization line, duplicate check and account/quota; after it update STATE and commit/push exact task paths.
After compaction/gap >15 min, before submit/download/GPU spend, or uncertainty: read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only; reconcile HEAD/receipts before action.
Resume: Continue SC203 v21 from this file; execute the re-entry protocol, respect UI stop, finish original Phase R collections without resubmitting, resolve private-source access for approved accounts, then follow HANDOFF_v21; no fresh-test scoring.
