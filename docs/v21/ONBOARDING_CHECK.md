# Current continuation disposition

Verified 2026-11-10T17:08:17.723140+00:00: the original full-local-audio onboarding block below was superseded by AUTHORIZATION.md:42–51. The identical v21b prompt was reattached; the later data/state amendments remain active. HEAD matches the latest STATE checkpoint, no STOP is present, watcher and external caffeinate are alive, and the original ablation collector is progressing. No duplicate collector is launched. Current local evidence: `outputs/v16_20261108T162135Z/v21/resume-checks/2026-11-10T170817.723140+0000/preflight.json`. Earlier hashes/runtime checks below remain timestamped evidence; assets must be verified again at use.

## Preserved original onboarding report

# SC203 v21 onboarding check

Checked 2026-11-10T16:23:30.422200+00:00. Status: **BLOCKED_FULL_LOCAL_AUDIO_UNVERIFIED**. No Phase R submission/collection or FGD work has started in v21; existing jobs are preserved. This is an onboarding stop under section B of the user's v21b prompt, not a scientific failure or user pause.

## Verified checkout and permissions

The prompt's home clone is an older, dirty orchestrator checkout. The active watcher working directory identified the existing worktree at `<HOME>/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`; this was verified with `git worktree list`, branch and remote. No new checkout was created and the older clone was not modified. No applicable AGENTS.md was found in the worktree or checked ancestors.

`git fetch origin` and `git pull --ff-only origin research-v5-panel` succeeded, already current. HEAD: `b34995b62389070756e42e8a63132d626066a9e4`; it descends from `5be6f8f1`. Remote is the requested private repository. GitHub API confirmed PR #4 OPEN, draft, branch research-v5-panel, and repository isPrivate=true. No merge, publication or PR metadata change occurred.

The eleven requested handoff documents were read in their specified order. Full dirty/untracked snapshot is `ONBOARDING_DIRTY_FILES.txt`: {' M': 28, '??': 1285}. No reset, clean, stash or unrelated staging. Status-only observers continue to update their existing files, so this is a timestamped snapshot rather than a promise that the working tree is static.

## Data and checkpoint verification

All **1,894/1,894** metadata sidecars at `../sonicmaster-kaggle/.qa/sonic-metadata` match receipt hashes for revision `04cc0dd51ff748b41373308d9ee152796c840233`. The receipt hash matches the committed v20 data audit. Catalog re-read gives 175,000 rows, 25,000 sources, official source counts 23,500 train / 500 val / 1,000 test and zero cross-split sources. This verifies metadata, not the full audio corpus.

All thirteen pinned generation asset files match the SC203_ASSETS manifest embedded by hash and content in the committed generation-pilot bundle. The standalone manifest is local-only. CLAP and Audiobox checkpoints match KAGGLE_ENV pins; their legacy `.partial` suffixes do not indicate incompleteness because full hashes match. No checkpoint was downloaded or substituted.

| Model | Existing local path (relative to worktree) | SHA256 |
|---|---|---|
| sonicmaster | `../sonicmaster-kaggle/.qa/kaggle-inputs/assets/sonicmaster__model.safetensors` | `d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4` |
| text | `../sonicmaster-kaggle/.qa/kaggle-inputs/assets/text__model.safetensors` | `a9dd06ce490f139af36e9eb77dd3758b4fd07a08a73d5a1abe5ff2591e2d388e` |
| vae | `../sonicmaster-kaggle/.qa/kaggle-inputs/assets/vae__vae__diffusion_pytorch_model.safetensors` | `2131cdb52020b2473707465449d8bdb4f6cca61c93150a947baca02bc58ffd7b` |
| audiobox | `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/local-models/audiobox.pt.partial` | `a4931a7a01c3e6733352e9d85371835f03bf9135f8b31e1583c23538811d4a32` |
| clap | `outputs/v12_20261107T142957Z/continuation-20261107T151020Z/local-models/clap.pt.partial` | `fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd` |

FROZEN_SELECTION_v18.json, PREREG_v18_CSTAR.md, PREREG_M1.md and the ablation manifest match committed bytes. Exact SHA256 values are in ONBOARDING_EVIDENCE.json. No scientific pin was changed.

## Missing full local audio — required decision

After the user explicitly permitted a machine-wide search, a filename/directory inventory examined **1,633,636 files / 290,956 directories** across Users, Volumes, opt, usr/local, private, Library and Applications. No Parquet file larger than 1 MiB or verified full SonicMaster audio corpus was found in accessible scanned locations. SC203 subset outputs and the run1400 handoff exist. The Downloads handoff contains zero local WAV/FLAC/MP3 files. Default and project-local Hugging Face caches do not establish a full dataset copy.

Crucially, committed `docs/kaggle/AMENDMENT.md` explicitly states **“Full 505,6 GB không tải”** and describes selected-row retrieval. The current loader also implements revision-pinned individual extraction. The v21 prompt's assertion that full audio is local is therefore unverified and conflicts with the recorded earlier workflow.

Search limits: macOS denied access to some protected locations (40 error examples retained; total not claimed). Dependency directories and Git internals were skipped; the expressly excluded unrelated project was not traversed. No claim is made that absent search results prove global nonexistence. Raw machine inventory remains local outside Git; only aggregate SC203-relevant evidence is committed.

Per user prompt B: “If any Unknown item cannot be found and verified by hash, stop and ask the user. Do not download a substitute.” New research work therefore waits for either a verifiable location or an explicit amendment allowing pinned selected-row retrieval and existing Kaggle outputs. No full/substitute dataset download was attempted.

## Runtime, monitoring and existing jobs

All three supplied `.qa` interpreters exist and report Python 3.11.17. Actual package versions are recorded in ONBOARDING_EVIDENCE.json. The root environment.lock is a legacy environment (e.g. numpy 2.4.6 / scipy 1.17.1), not the v14 analysis environment (numpy 1.26.4 / scipy 1.14.1) or the Kaggle runtime. v16-metrics311 has numpy 2.1.3 / scipy 1.16.3. These distinct environments were not modified or mixed; no scoring was performed. KAGGLE_ENV image and pins remain binding for later remote scoring.

Watcher PID 37847 is alive, status-only with s2_auto_launch=false; no restart was needed. Its ten-minute interval is unchanged. External caffeinate PID 68504 is alive and untouched. Process inventory found no additional active SonicMaster/scoring controller; this is a point-in-time observation, not proof about past processes. No root STOP / STOP_WATCHER or active watch/STOP_WATCHER was present. Archived stop evidence was preserved.

Kaggle reads used the explicit authenticated profile adapter and were serialized within each account. The existing command exposes `poll` (not `status`) for status-only reads. No submission or duplicate score occurred.

| Kernel ID | Reference | Status | Read UTC |
|---|---|---|---|
| 144161954 | aajayagh/sc203-v20-codec-generate-1-20261110 | COMPLETE | 2026-11-10T16:22:03.999389+00:00 |
| 144203362 | lquangnhtt/sc203-v20-ablation-score-2-1-20261110 | RUNNING | 2026-11-10T16:22:02.003500+00:00 |
| 144203375 | lquangnhtt/sc203-v20-ablation-score-2-2-20261110 | RUNNING | 2026-11-10T16:22:03.500050+00:00 |
| 144203381 | lquangnhtt/sc203-v20-ablation-score-2-3-20261110 | RUNNING | 2026-11-10T16:22:06.041550+00:00 |
| 144203392 | lquangnhtt/sc203-v20-ablation-score-2-4-20261110 | RUNNING | 2026-11-10T16:22:08.228816+00:00 |

Free disk: 188.43 GiB (>30 GiB). Existing output root and commit helper are present. Six configured profile names match the authorization; token contents were never printed. New-account private asset verification is still required before first use. Ledger lengths: 22 GPU / 41 runs.

## Accounting and deviations

Existing v20 logged T4-hours, summed from eleven terminal accounting receipts: aajayagh 4.537314861; lquangnhtt 4.177372492; each other profile 0. New v21 GPU hours: 0. These are logged runtime estimates, not exact Kaggle billing; historical retained reservations are not billed usage.

Operational findings: stale checkout path; full local audio assertion unsupported; legacy root lock differs from role-specific environments. Two scratch hash-check commands and the first report-script compile failed at parse time from escaped newlines before file/model/API actions; corrected commands passed. A first provenance check incorrectly expected the local-only standalone asset manifest to be tracked; the corrected check verifies its hash/content inside the unchanged committed generation-pilot bundle. No scientific restart, model inference or metric request resulted. No continuous manual monitoring is claimed for the interval before this new chat; the inherited status-only watcher was live.

Phase R H1–H4/branch, R0-vs-R2 ViSQOL and complete codec ceilings remain **pending**, not inferred from dev-2. F0 and G-F1 are **not run**. Keep the watcher and current remote jobs alive; no new root STOP was created because this is an unresolved data prerequisite, not a user pause.

Resume: read docs/v21/HANDOFF_v21.md; resolve the full-audio prerequisite explicitly, recheck STOP and existing jobs, then collect the original terminal jobs once and follow HANDOFF_v20 steps 2–6 without resubmission.
