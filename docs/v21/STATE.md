# SC203 v21 live state
Updated UTC: 2026-11-10T20:42:39.128734+00:00; overwritten after each step (maximum 60 lines).
Phase/step: v21 track baseline GPU jobs and preserve collector lock
Exact next action: Finish original audio collections, retry baseline recipient verification only after the lquangnhtt collector exits, and prepare fixed baseline scoring code.
Branch: research-v5-panel; last verified pre-checkpoint HEAD: `3c35be581959d915ab762e6c3226db75cedfb5a2`.
Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).
Evidence: `outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-10T204239.128734+0000/evidence.json`; status is copied from timestamped receipts, not a new remote poll.
Disk free: 151.899 GB (151899443200 bytes); minimum 50 GB (AUTHORIZATION.md:63).
STOP files present: [].
Jobs below retain original identities; terminal status does not mean collection is complete.
All 29 tracked job identities and receipt hashes are in the evidence file; terminal rows may be compacted here.
| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Metadata collection |
|---|---|---|---|---|
| lquangnhtt | lquangnhtt/sc203-v20-ablation-score-2-4-20261110 / 144203392 | 2026-11-10T13:07:39.900562+00:00 | COMPLETE / 2026-11-10T20:15:00.465731+00:00 | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-ablation-score-1-1-20261110 / 144264142 | 2026-11-10T20:20:31.122776+00:00 | RUNNING / 2026-11-10T20:41:41.744379+00:00 | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-ablation-score-1-2-20261110 / 144264176 | 2026-11-10T20:20:46.813020+00:00 | RUNNING / 2026-11-10T20:39:52.650835+00:00 | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-ablation-score-1-3-20261110 / 144264908 | 2026-11-10T20:25:31.342325+00:00 | RUNNING / 2026-11-10T20:41:52.569778+00:00 | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-ablation-score-1-4-20261110 / 144264988 | 2026-11-10T20:26:09.870357+00:00 | RUNNING / 2026-11-10T20:41:51.547122+00:00 | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-codec-score-dev-1-4part-2-20261110-dns-recovery / UNASSIGNED | 2026-11-10T18:10:13.076836+00:00 | REJECTED_NO_JOB / 2026-11-10T18:12:14.374389+00:00 | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-codec-score-run1400-4part-1-20261110 / 144257403 | 2026-11-10T19:21:18.704785+00:00 | RUNNING / 2026-11-10T20:40:03.451345+00:00 | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-codec-score-run1400-4part-2-20261110 / 144257429 | 2026-11-10T19:21:28.971457+00:00 | RUNNING / 2026-11-10T20:40:10.011184+00:00 | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-codec-score-run1400-4part-3-20261110 / 144257453 | 2026-11-10T19:21:39.470958+00:00 | RUNNING / 2026-11-10T20:40:17.281640+00:00 | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-codec-score-run1400-4part-4-20261110 / 144257474 | 2026-11-10T19:21:49.590285+00:00 | RUNNING / 2026-11-10T20:40:25.688968+00:00 | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-fgd-audio-dev-part-1-20261110 / 144265642 | 2026-11-10T20:31:45.325065+00:00 | COMPLETE / 2026-11-10T20:41:41.741066+00:00 | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-fgd-audio-dev-part-2-20261110 / 144265667 | 2026-11-10T20:31:56.618323+00:00 | COMPLETE / 2026-11-10T20:41:52.566977+00:00 | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-fgd-audio-dev-part-3-20261110 / 144265687 | 2026-11-10T20:32:07.680731+00:00 | COMPLETE / 2026-11-10T20:41:51.544198+00:00 | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-fgd-audio-dev-part-4-20261110 / 144265710 | 2026-11-10T20:32:19.248057+00:00 | COMPLETE / 2026-11-10T20:40:49.181543+00:00 | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-codec-score-dev-1-4part-2-20261110-r1 / 144248761 | 2026-11-10T18:12:47.440993+00:00 | ERROR / 2026-11-10T18:19:50.701139+00:00 | 0 file hashes PASS |
| tietietie | tietietie/sc203-v20-codec-score-dev-1-4part-3-20261110 / 144243602 | 2026-11-10T17:32:38.593629+00:00 | COMPLETE / 2026-11-10T18:14:07.110682+00:00 | 1725 file hashes PASS |
| vientaifjs | vientaifjs/sc203-v20-codec-score-dev-1-4part-4-20261110 / 144243621 | 2026-11-10T17:32:46.377661+00:00 | COMPLETE / 2026-11-10T18:14:07.110675+00:00 | 1851 file hashes PASS |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-fgd-audio-dev-pilot-20261110 / 144263199 | 2026-11-10T20:11:41.291809+00:00 | COMPLETE / 2026-11-10T20:18:21.678420+00:00 | 28 file hashes PASS |
Job sources: `outputs/v16_20261108T162135Z/v20b/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.
Observed local processes (from `ps`, full sanitized commands in evidence):
- 29398 29378    27:42 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/ablation-score-2-4
- 39539 39510    01:02 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/fgd-audio-dev-part-1
- 39638 39598    00:52 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/fgd-audio-dev-part-3
- 39654 39597    00:51 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python scripts/v20/kaggle_job.py collect-json outputs/v16_20261108T162135Z/v20b/fgd-audio-dev-part-2
- 87862     1 01:29:21 /opt/homebrew/Cellar/python@3.11/3.11.17/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/Contents/MacOS/Python tools/v16_watch.py
- 88111 37137 01:28:35 caffeinate -i -s
Parked items: docs/v21/BLOCKED.md; blockers gate their action/branch only. Current operation notes: none
Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.
Authorization: AUTHORIZATION.md:46–49 (remote data), :57–67 (state/re-entry); six profiles at :33.
v21c fix-1 — user 2026-11-10 17:54Z: continue; local tooling errors are repairable, not stop reasons. Save multiline helpers under .qa/v21/scripts/, py_compile before execution. Only use the worktree in ONBOARDING_CHECK; preserve collector 13589; one diagnosed dev-1 part 2 recovery permitted.
Forbidden: fresh-test scoring; resubmission; rescoring sealed results; other Kaggle profiles; merge/publication; <50 GB free; killing caffeinate 68504.
Also forbidden: new test audio, test-driven choices, unrelated-project changes; browser/computer control remains stopped by user.
No Phase R group verdict yet; F0/F1/F2 remain gated. No partial group statistics.
Provenance: Phase R uses existing outputs/caches. New train audio requires committed pinned HF revision/LFS path-size-hash, verification and decoded-clip reuse receipts; unverifiable assets are parked.
v21c fix-3 / section 5e — user 2026-11-10 19:08Z: overnight never-idle. Soft blockers => PARK + MOVE ON; scientific gates stay branch-local; preserve all hard boundaries.
Queue: Phase R > research 5d > FGD design/code/tests > train/LFS manifests > gated F0 bundle > train M1/B1-0 > report/figures > paper/related work.
Running jobs, phase transitions and diagnosable errors do not end the turn. While waiting: serialized read-only polls <=9 min plus novelty/design, adapter tests after novelty, train metadata audits or next bundles; scientific gates remain closed until met.
If nothing runnable: poll <=9 min, update STATE and hourly PROGRESS/HANDOFF; do not end merely for infrastructure, quota, permission or scientific-gate blockers.
Before each step: append PROGRESS with phase/step, authorization line, duplicate check and account/quota; after it update STATE and commit/push exact task paths.
After compaction/gap >15 min, before submit/download/GPU spend, or uncertainty: read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only; reconcile HEAD/receipts before action.
Resume: Read STATE -> AUTHORIZATION -> HANDOFF -> PROGRESS, pull/reconcile receipts/HEAD, choose the highest-value unblocked section-5e item; park failures and continue.
