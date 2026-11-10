# SC203 v21 handoff — onboarding data prerequisite

Updated 2026-11-10 16:27Z. **ACTIVE — onboarding data prerequisite superseded.** Explicit user approval at 16:25Z drops the full-local-audio requirement. Phase R continues with existing Kaggle outputs/caches, collecting original jobs without resubmission. FGD later fetches only selected official-TRAIN clips at the pinned revision, preferably inside Kaggle; Mac audio downloads require strict need, prior size reporting and at least 30 GB free. No new test-split audio. See AUTHORIZATION.md v21b amendment. Historical onboarding findings remain preserved.

## Authorization carried forward

User-stated 2026-11-10 08:40Z: no old 12-T4-hour cap or gate 58; only real per-account quota and complete-job feasibility. Six profiles allowed: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie. Use only the SC203 authentication adapter and verify identity/private pinned assets before each account's first new job. User-stated 15:49Z: reviewer direction is causal closure, then conditional FGD on official train. The v21 addendum is recorded in docs/v20/AUTHORIZATION.md. No training before the registered codec branch and subsequent F0 gates. No fresh-test G4 scoring, test-driven choices, sealed metric duplicates, merge, publication or outside messages; PR #4 stays private/draft/open.

## Verified state

- Active worktree: `<HOME>/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch research-v5-panel. The prompt's home clone is a separate old dirty orchestrator checkout; do not modify it. Fetch/ff-only pull was current at b34995b62389070756e42e8a63132d626066a9e4. This handoff's commit follows that head.
- Onboarding files contain full dirty/untracked inventory, environment versions, all asset/pin hashes, read-only remote status and resource accounting. No reset, clean or stash. Commit only this task's exact paths through `.qa/v20c_commit.py` under the shared publication lock.
- Metadata: 1,894/1,894 hashes PASS, revision 04cc0dd51ff748b41373308d9ee152796c840233; 175,000 rows, 25,000 sources. Thirteen generation asset files plus CLAP/Audiobox checkpoints PASS. No checkpoint download.
- Full audio: not verified after 1,633,636-file / 290,956-directory accessible-machine inventory. Some macOS locations were inaccessible. `docs/kaggle/AMENDMENT.md` states “Full 505,6 GB không tải”; prior code retrieves selected rows. Existing subsets are not a full-corpus verification. See ONBOARDING_CHECK.md for search limitations.
- No current root STOP or active STOP_WATCHER. Preserve all archived stop evidence. Watcher 37847 remains alive, status-only, s2_auto_launch=false. External caffeinate 68504 remains alive and untouched. No watcher or scoring restart. No additional active scientific controller found at check time.
- Free disk approximately 188 GiB. Three role-specific Python environments are intact. Root environment.lock is legacy, not a replacement for the pinned Kaggle scoring runtime.
- PR #4 OPEN/draft and repository private were verified through GitHub. No PR metadata changes.

## Original remote jobs — never resubmit

Status-only manual checks at 16:22Z, serialized within account:

| Folder below outputs/v16_20261108T162135Z/v20b | Account | Kernel ID | State |
|---|---|---|---|
| codec-generate-1 | aajayagh | 144161954 | COMPLETE |
| ablation-score-2-1 | lquangnhtt | 144203362 | RUNNING |
| ablation-score-2-2 | lquangnhtt | 144203375 | RUNNING |
| ablation-score-2-3 | lquangnhtt | 144203381 | RUNNING |
| ablation-score-2-4 | lquangnhtt | 144203392 | RUNNING |

All version 1. No v21 collection, packaging or submission yet because onboarding section B stopped continuation. Existing work is not interrupted. Status CLI uses `poll`, not `status`. Use the `.qa/v15-remote/bin/python` interpreter with KAGGLE_CONFIG_DIR pointing to the SC203 external profile directory. Reads are serialized per account and share locks with the watcher; observer lock contention is not a kernel failure.

## Conditional next actions after prerequisite resolution

1. Recheck STOP, watcher, current branch and the five original kernels. Collect terminal JSON/seals with `scripts/v20/kaggle_job.py collect-json <folder>`; never resubmit them or compute partial group statistics. Diagnose ERROR before any authorized recovery.
2. Follow docs/v20/HANDOFF_v20.md steps 2–6: four six-source dev-1 codec score chunks; four separate 50-source run1400 descriptive chunks; then `pack_ablation_score.py 1` only after all four dev-1 codec receipts. Spread independent CPU jobs over verified accounts using immutable committed inputs.
3. Audit all eight ablation jobs before the single full-support analysis and reports. Include the existing forty-source SAME-L/DAC/EnCodec outputs without regenerating them. Answer R0-vs-R2 ViSQOL and whether full support confirms the prior dev-2 X/V/S/Cv pattern. Keep train/test tables separate and preserve measurement/boundary-extension gates.
4. Stop on any non-codec/unresolved branch. Only the codec branch permits FGD novelty search, new train-only source-disjoint manifests/audit and F0. User v21b remains authoritative for F0/F1/F2; no part is marked complete here.

The prerequisite amendment was explicitly **approved at 16:25Z**. No further permission is required within that scope. Existing hash-pinned Kaggle outputs are the Phase R inputs; later selected train retrieval must preserve revision, metadata/file provenance and all gates. Spread new jobs over six accounts after private asset verification.

## Accounting and remaining results

Logged v20 T4-hours: aajayagh 4.537314861; lquangnhtt 4.177372492; each other authorized account 0. Total 8.714687353, from eleven terminal receipts. These are logged runtime estimates, not exact billing or retained reservations. GPU ledger has 22 lines; runs ledger 41. New v21 GPU/metric/model calls: zero.

Phase R H1–H4/branch and full codec/ViSQOL conclusions pending. F0 not run. G-F1 not run. Deviations: stale checkout path, unverified full audio assertion, distinct legacy environment lock, three local parse/compile failures before side effects, and a corrected audit assumption (standalone asset manifest is local-only; its hash/content is pinned inside the committed generation bundle). No claim of manual-monitoring coverage before this chat. All evidence and inherited dirty artifacts retained.

Resume line: `Resume SC203 v21: read HANDOFF_v21.md and AUTHORIZATION.md including the 16:25Z amendment; full-local-audio is no longer required. Recheck STOP/jobs, collect original kernels once, and close Phase R with existing Kaggle outputs; never score fresh-test G4.`
