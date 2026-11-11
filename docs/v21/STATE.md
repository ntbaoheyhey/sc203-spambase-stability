# SC203 v21 live state
Updated UTC: 2026-11-11T04:50:48.795895+00:00; overwritten after each step (maximum 60 lines).
Phase/step: v22 reconcile explicit continuation after interruption
Exact next action: Baseline report is complete and sealed. Preserve submitted extension-render-3-private-r1 (144327780); poll it and the ten original extension scorers without resubmission. Finish V.5 full-text research and matched DFT preparation while F0 stays gated.
Branch: research-v5-panel; last verified pre-checkpoint HEAD: `22ca4b62630e7ca9fc2cfa5793134b58837af6f4`.
Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).
Evidence: `outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-11T045048.795895+0000/evidence.json`; status is copied from timestamped receipts, not a new remote poll.
Disk free: 112.466 GB (112466214912 bytes); minimum 50 GB (AUTHORIZATION.md:63).
STOP files present: [].
Jobs below retain original identities; terminal status does not mean collection is complete.
All 95 tracked job identities and receipt hashes are in the evidence file; terminal rows may be compacted here.
| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Expected end / session limit | Metadata collection |
|---|---|---|---|---|---|
| aajayagh | aajayagh/sc203-v20-codec-metadata-export-v2-20261110 / 144287346 | 2026-11-10T23:41:40.878602+00:00 | CANCEL_ACKNOWLEDGED / 2026-11-11T04:47:15.846237+00:00 | unknown / 1800s from start | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-extension-render-3-private-r1-20261110 / 144327780 | 2026-11-11T04:46:31.139406+00:00 | RUNNING / 2026-11-11T04:47:45.726627+00:00 | unknown / 6388s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-extension-score-1-1-20261110 / 144320810 | 2026-11-11T03:54:13.073989+00:00 | RUNNING / 2026-11-11T04:47:36.908701+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-extension-score-1-2-20261110 / 144320941 | 2026-11-11T03:55:19.026571+00:00 | RUNNING / 2026-11-11T04:48:13.639238+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-extension-score-2-1-20261110 / 144313912 | 2026-11-11T03:04:33.388818+00:00 | RUNNING / 2026-11-11T04:47:30.525931+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-extension-score-2-2-20261110 / 144314030 | 2026-11-11T03:05:36.227393+00:00 | RUNNING / 2026-11-11T04:48:16.002137+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-extension-score-4-1-20261110 / 144321075 | 2026-11-11T03:56:25.948579+00:00 | RUNNING / 2026-11-11T04:47:41.887421+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-extension-score-4-2-20261110 / 144321287 | 2026-11-11T03:57:35.001356+00:00 | RUNNING / 2026-11-11T04:48:12.625763+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-extension-score-5-1-20261110 / 144312421 | 2026-11-11T02:51:24.392997+00:00 | RUNNING / 2026-11-11T04:47:18.314199+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-extension-score-5-2-20261110 / 144312990 | 2026-11-11T02:56:37.888709+00:00 | RUNNING / 2026-11-11T04:47:45.904714+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-extension-score-6-1-20261110 / 144313319 | 2026-11-11T02:58:59.635487+00:00 | RUNNING / 2026-11-11T04:47:24.350940+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-extension-score-6-2-20261110 / 144313521 | 2026-11-11T03:00:41.457842+00:00 | RUNNING / 2026-11-11T04:47:45.211860+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
Job sources: `outputs/v16_20261108T162135Z/v20b/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.
Observed local processes (from `ps`, full sanitized commands in evidence):
Process PIDs: 87862, 93824; complete commands and elapsed times are preserved in the evidence file.
Parked items: docs/v21/BLOCKED.md; blockers gate their action/branch only. Current operation notes: none
Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.
Authorization: AUTHORIZATION.md:46–49 (remote data), :57–67 (state/re-entry); 8 profiles: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710 (additional-account amendments).
v21c fix-1 — user 2026-11-10 17:54Z: continue; local tooling errors are repairable, not stop reasons. Save multiline helpers under .qa/v21/scripts/, py_compile before execution. Only use the worktree in ONBOARDING_CHECK; preserve collector 13589; one diagnosed dev-1 part 2 recovery permitted.
Forbidden: fresh-test scoring; resubmission; rescoring sealed results; other Kaggle profiles; merge/publication; <50 GB free; killing caffeinate 68504.
Also forbidden: new test audio, test-driven choices, unrelated-project changes; browser/computer control remains stopped by user.
Phase R: REGISTERED_EXTENSION_REQUIRED; sources=40; measurement diagnosis=False; extension=True. F0/F1/F2 remain unrun; a codec result alone does not satisfy F0 prerequisites. Evidence: outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json
Provenance: Phase R uses existing outputs/caches. New train audio requires committed pinned HF revision/LFS path-size-hash, verification and decoded-clip reuse receipts; unverifiable assets are parked.
v21c fix-3 / section 5e — user 2026-11-10 19:08Z: overnight never-idle. Soft blockers => PARK + MOVE ON; scientific gates stay branch-local; preserve all hard boundaries.
Queue: Phase R > research 5d > FGD design/code/tests > train/LFS manifests > gated F0 bundle > train M1/B1-0 > report/figures > paper/related work.
Running jobs, phase transitions and diagnosable errors do not end the turn. While waiting: serialized read-only polls <=9 min plus novelty/design, adapter tests after novelty, train metadata audits or next bundles; scientific gates remain closed until met.
If nothing runnable: poll <=9 min, update STATE and hourly PROGRESS/HANDOFF; do not end merely for infrastructure, quota, permission or scientific-gate blockers.
Before each step: append PROGRESS with phase/step, authorization line, duplicate check and account/quota; after it update STATE and commit/push exact task paths.
After compaction/gap >15 min, before submit/download/GPU spend, or uncertainty: read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only; reconcile HEAD/receipts before action.
Resume: Read STATE -> AUTHORIZATION -> HANDOFF -> PROGRESS, pull/reconcile receipts/HEAD, choose the highest-value unblocked section-5e item; park failures and continue.
