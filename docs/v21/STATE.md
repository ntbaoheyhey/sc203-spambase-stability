# SC203 v21 live state
Updated UTC: 2026-11-11T00:43:39.882128+00:00; overwritten after each step (maximum 60 lines).
Phase/step: v21 bounded poll codec-metadata-export-v2
Exact next action: Reconcile original metadata collections and complete-support reports; monitor original Phase R/baseline jobs and keep FGD scientific gates closed until verified.
Branch: research-v5-panel; last verified pre-checkpoint HEAD: `fcdc7c79a057a2ca0e170d1cf450037ca858867b`.
Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).
Evidence: `outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-11T004339.882128+0000/evidence.json`; status is copied from timestamped receipts, not a new remote poll.
Disk free: 147.720 GB (147720241152 bytes); minimum 50 GB (AUTHORIZATION.md:63).
STOP files present: [].
Jobs below retain original identities; terminal status does not mean collection is complete.
All 63 tracked job identities and receipt hashes are in the evidence file; terminal rows may be compacted here.
| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Expected end / session limit | Metadata collection |
|---|---|---|---|---|---|
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-baseline-score-dev1-part1-20261110 / 144279760 | 2026-11-10T22:34:33.443441+00:00 | RUNNING / 2026-11-11T00:43:40.545702+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-baseline-score-dev1-part2-20261110 / 144278474 | 2026-11-10T22:22:59.467107+00:00 | RUNNING / 2026-11-11T00:43:34.593647+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| tietietie | tietietie/sc203-v20-baseline-score-dev2-part1-20261110 / 144279414 | 2026-11-10T22:30:47.655960+00:00 | RUNNING / 2026-11-11T00:43:36.762820+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-baseline-score-dev2-part2-20261110 / 144279495 | 2026-11-10T22:31:41.985441+00:00 | RUNNING / 2026-11-11T00:42:20.162980+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| vientaifjs | vientaifjs/sc203-v20-baseline-score-dev3-part1-20261110 / 144279546 | 2026-11-10T22:32:26.043833+00:00 | RUNNING / 2026-11-11T00:43:38.280981+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-baseline-score-dev3-part2-20261110 / 144278362 | 2026-11-10T22:22:02.418248+00:00 | RUNNING / 2026-11-11T00:43:32.326464+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-baseline-score-dev3-part3-20261110 / 144279665 | 2026-11-10T22:33:33.085473+00:00 | COMPLETE / 2026-11-11T00:39:18.484355+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-baseline-score-dev4-part1-20261110 / 144284402 | 2026-11-10T23:14:04.981712+00:00 | RUNNING / 2026-11-11T00:43:42.639156+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| lquangnhtt | lquangnhtt/sc203-v20-baseline-score-dev4-part2-20261110 / 144284519 | 2026-11-10T23:15:17.813457+00:00 | RUNNING / 2026-11-11T00:42:20.691202+00:00 | unknown / 32400s from start | INCOMPLETE / no receipt |
| mnhcutephoomaique | mnhcutephoomaique/sc203-v20-bootstrap-fgd-train-cache-20261110 / 144296167 | 2026-11-11T00:39:17.245683+00:00 | COMPLETE / 2026-11-11T00:43:47.248300+00:00 | unknown / 1800s from start | INCOMPLETE / no receipt |
| aajayagh | aajayagh/sc203-v20-codec-metadata-export-v2-20261110 / 144287346 | 2026-11-10T23:41:40.878602+00:00 | CANCEL_ACKNOWLEDGED / 2026-11-11T00:43:45.731125+00:00 | unknown / 1800s from start | INCOMPLETE / no receipt |
| sirvesta128 | sirvesta128/sc203-v20-codec-score-dev-1-4part-2-20261110-dns-recovery / UNASSIGNED | 2026-11-10T18:10:13.076836+00:00 | REJECTED_NO_JOB / 2026-11-10T18:12:14.374389+00:00 | unknown / 43200s from start | INCOMPLETE / no receipt |
Job sources: `outputs/v16_20261108T162135Z/v20b/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.
Observed local processes (from `ps`, full sanitized commands in evidence):
Process PIDs: 32457, 32574, 33694, 87862, 88111; complete commands and elapsed times are preserved in the evidence file.
Parked items: docs/v21/BLOCKED.md; blockers gate their action/branch only. Current operation notes: none
Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.
Authorization: AUTHORIZATION.md:46–49 (remote data), :57–67 (state/re-entry); six profiles at :33.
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
