# SC203 v21 live state
Updated UTC: 2026-11-11T22:09:09.282830+00:00; overwritten after each step (maximum 60 lines).
Phase/step: v23 reconcile final F0 distribution after handoff
Exact next action: Poll and collect the original first FGD render, submit eligible unique distributed CPU renders, then bind and certify the original F0 scorers. Preserve Cv seals; F1/F2 remain gated.
Branch: research-v5-panel; last verified pre-checkpoint HEAD: `40e420c6d3ac4cb48b3534f651ed520c569207f6`.
Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).
Evidence: `outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-11T220909.282830+0000/evidence.json`; status is copied from timestamped receipts, not a new remote poll.
Disk free: 85.825 GB (85824516096 bytes); minimum 50 GB (AUTHORIZATION.md:63).
STOP files present: [].
Jobs below retain original identities; terminal status does not mean collection is complete.
All 199 tracked job identities and receipt hashes are in the evidence file; terminal rows may be compacted here.
| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Expected end / session limit | Metadata collection |
|---|---|---|---|---|---|
| lquangnhtt | lquangnhtt/sc203-v20-blend-dev-source-04-v22-20261110 / 144478318 | 2026-11-11T21:45:10.416854+00:00 | RUNNING / 2026-11-11T22:08:04.932356+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-bootstrap-expanded-metadata-v22-20261110 / 144361227 | 2026-11-11T08:39:49.939229+00:00 | CANCEL_ACKNOWLEDGED / 2026-11-11T22:07:51.224775+00:00 | unknown / 1800s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-codec-metadata-export-v2-20261110 / 144287346 | 2026-11-10T23:41:40.878602+00:00 | CANCEL_ACKNOWLEDGED / 2026-11-11T22:07:48.971779+00:00 | unknown / 1800s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-dft-f0-render-02-dist-v23-20261110 / 144478049 | 2026-11-11T21:42:04.422670+00:00 | RUNNING / 2026-11-11T22:07:58.504253+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-dft-f0-render-03-dist-v23-20261110 / 144478210 | 2026-11-11T21:43:57.294991+00:00 | RUNNING / 2026-11-11T22:08:03.460387+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-dft-f0-render-04-dist-v23-20261110 / 144480140 | 2026-11-11T22:04:18.270248+00:00 | RUNNING / 2026-11-11T22:08:36.228136+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-dft-f0-render-05-dist-v23-20261110 / 144478620 | 2026-11-11T21:47:33.771260+00:00 | RUNNING / 2026-11-11T22:08:10.592479+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-dft-f0-render-06-dist-v23-20261110 / 144478794 | 2026-11-11T21:49:28.516041+00:00 | RUNNING / 2026-11-11T22:08:14.946142+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| cementtttt | cementtttt/sc203-v20-dft-f0-render-07-dist-v23-20261110 / 144479002 | 2026-11-11T21:51:52.607644+00:00 | RUNNING / 2026-11-11T22:08:21.431774+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| tnpham1710 | tnpham1710/sc203-v20-dft-f0-render-08-dist-v23-20261110 / 144479190 | 2026-11-11T21:54:14.846049+00:00 | RUNNING / 2026-11-11T22:08:26.732196+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-dft-f0-render-09-v23-20261110 / 144479505 | 2026-11-11T21:57:29.235728+00:00 | RUNNING / 2026-11-11T22:08:30.361671+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-dft-f0-score-01-v23-20261110 / 144478958 | 2026-11-11T21:51:18.748407+00:00 | RUNNING / 2026-11-11T22:08:19.371120+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-f0-cache-io-v22-20261110 / 144396648 | 2026-11-11T12:29:11.066821+00:00 | ERROR / 2026-11-11T12:34:38.298127+00:00 | unknown / 1800s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-f0-dataset-v2-v23-20261110 / 144466529 | 2026-11-11T19:51:33.870813+00:00 | ERROR / 2026-11-11T19:54:26.165414+00:00 | unknown / 7200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-fgd-f0-render-01-v23-20261110 / 144475725 | 2026-11-11T21:18:24.980034+00:00 | RUNNING / 2026-11-11T22:07:53.550794+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-fgd-f0-render-02-dist-v23-20261110 / 144477944 | 2026-11-11T21:40:47.024623+00:00 | RUNNING / 2026-11-11T22:07:56.250437+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-fgd-f0-render-03-dist-v23-20261110 / 144478107 | 2026-11-11T21:42:45.785801+00:00 | RUNNING / 2026-11-11T22:08:00.669288+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-fgd-f0-render-04-dist-v23-20261110 / 144479804 | 2026-11-11T22:00:55.486217+00:00 | RUNNING / 2026-11-11T22:08:33.516549+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-fgd-f0-render-05-dist-v23-20261110 / 144478517 | 2026-11-11T21:46:51.439818+00:00 | RUNNING / 2026-11-11T22:08:07.120368+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-fgd-f0-render-06-dist-v23-20261110 / 144478726 | 2026-11-11T21:48:46.940202+00:00 | RUNNING / 2026-11-11T22:08:12.700228+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| cementtttt | cementtttt/sc203-v20-fgd-f0-render-07-dist-v23-20261110 / 144478858 | 2026-11-11T21:50:09.115521+00:00 | RUNNING / 2026-11-11T22:08:17.130234+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| tnpham1710 | tnpham1710/sc203-v20-fgd-f0-render-08-dist-v23-20261110 / 144479100 | 2026-11-11T21:53:03.138384+00:00 | RUNNING / 2026-11-11T22:08:24.303478+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-fgd-f0-render-09-v23-20261110 / 144479399 | 2026-11-11T21:56:19.704178+00:00 | RUNNING / 2026-11-11T22:08:28.223154+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
Job sources: `outputs/v16_20261108T162135Z/v20b/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.
Observed local processes (from `ps`, full sanitized commands in evidence):
Process PIDs: 87862, 37809; complete commands and elapsed times are preserved in the evidence file.
Parked items: docs/v21/BLOCKED.md; blockers gate their action/branch only. Current operation notes: none
Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.
Authorization: latest v23 W.1-W.6; active profiles are aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710. Earlier extra-account records remain historical; no new use outside the latest eight-profile scope.
v23 execution: ALL training, scoring, analysis, audio/window processing, tests and dataset packaging on Kaggle. Mac: git, code/docs, orchestration and small JSON/log checks only. No bulky audio downloads; <60 GB parks downloads, <50 GB hard stop.
v21c fix-1 — user 2026-11-10 17:54Z: continue; local tooling errors are repairable, not stop reasons. Save multiline helpers under .qa/v21/scripts/, py_compile before execution. Only use the worktree in ONBOARDING_CHECK; preserve collector 13589; one diagnosed dev-1 part 2 recovery permitted.
Forbidden: fresh-test scoring; resubmission; rescoring sealed results; other Kaggle profiles; merge/publication; <50 GB free; killing caffeinate 68504.
Also forbidden: new test audio, test-driven choices, unrelated-project changes; browser/computer control remains stopped by user.
Phase R: CODEC_G2_ALLOWED; sources=100; measurement diagnosis=False; extension=False. F0 original arms: dft-f0-cpu-r1-v22=COMPLETE, dft-f0-oracle-v22=ERROR, dft-f0-render-01-v23=COMPLETE, dft-f0-render-02-dist-v23=RUNNING, dft-f0-render-03-dist-v23=RUNNING, dft-f0-render-04-dist-v23=RUNNING, dft-f0-render-05-dist-v23=RUNNING, dft-f0-render-06-dist-v23=RUNNING, dft-f0-render-07-dist-v23=RUNNING, dft-f0-render-08-dist-v23=RUNNING, dft-f0-render-09-v23=RUNNING, dft-f0-score-01-v23=RUNNING, fgd-f0-cpu-r1-v22=COMPLETE, fgd-f0-oracle-v22=ERROR, fgd-f0-render-01-v23=RUNNING, fgd-f0-render-02-dist-v23=RUNNING, fgd-f0-render-03-dist-v23=RUNNING, fgd-f0-render-04-dist-v23=RUNNING, fgd-f0-render-05-dist-v23=RUNNING, fgd-f0-render-06-dist-v23=RUNNING, fgd-f0-render-07-dist-v23=RUNNING, fgd-f0-render-08-dist-v23=RUNNING, fgd-f0-render-09-v23=RUNNING; F1/F2 remain gated pending independent scientific results; a codec result alone does not satisfy F0 prerequisites. Evidence: outputs/v16_20261108T162135Z/v22/phase-r-combined-v1/analysis.json
Provenance: Phase R uses existing outputs/caches. New train audio requires committed pinned HF revision/LFS path-size-hash, verification and decoded-clip reuse receipts; unverifiable assets are parked.
v21c fix-3 / section 5e — user 2026-11-10 19:08Z: overnight never-idle. Soft blockers => PARK + MOVE ON; scientific gates stay branch-local; preserve all hard boundaries.
Queue: Phase R > research 5d > FGD design/code/tests > train/LFS manifests > gated F0 bundle > train M1/B1-0 > report/figures > paper/related work.
Running jobs, phase transitions and diagnosable errors do not end the turn. While waiting: serialized read-only polls <=9 min plus novelty/design, adapter tests after novelty, train metadata audits or next bundles; scientific gates remain closed until met.
If nothing runnable: poll <=9 min, update STATE and hourly PROGRESS/HANDOFF; do not end merely for infrastructure, quota, permission or scientific-gate blockers.
Before each step: append PROGRESS with phase/step, authorization line, duplicate check and account/quota; after it update STATE and commit/push exact task paths.
After compaction/gap >15 min, before submit/download/GPU spend, or uncertainty: read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only; reconcile HEAD/receipts before action.
Resume: Read STATE -> AUTHORIZATION -> HANDOFF -> PROGRESS, pull/reconcile receipts/HEAD, choose the highest-value unblocked section-5e item; park failures and continue.
