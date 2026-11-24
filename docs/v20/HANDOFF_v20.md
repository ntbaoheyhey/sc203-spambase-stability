# SC203 v20c active handoff

Updated 2026-11-10T14:24:59.012717+00:00. **Continue authorized**: the user resumed after the saved pause, most recently “tiếp tục công việc”. Work is active; do not stop at this handoff. From the workspace root, use checkout `.worktrees/research-v5-panel`, branch `research-v5-panel`. Pull was current at this continuation. Preserve unrelated dirty files and old stop/WAKE evidence; never reset/clean/stash them away.

## Authorization and boundaries

Read `AUTHORIZATION.md` including its v20c addendum. C1–C3 were approved at 2026-11-10 05:30Z; the v20c approvals are recorded at 08:40Z. The former 12-new-T4-hour cap and project gate 58 are removed. Actual account weekly quota and complete-job feasibility remain mandatory. Six explicit profiles are allowed: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie. Authenticate through `src/sonic_panel/kaggle_accounts.py`, verify identity, and verify pinned private assets before any first job on a new account. Never reveal credentials or use another profile. Keep every GPU session in `registry/v20-gpu-ledger.jsonl`.

Only the nine FAD baseline reproduction cells have tolerance 1e-6; every other scientific threshold/pin remains unchanged. Train-only causal ablation is approved before G2. No model training, official-test-driven choice, duplicate sealed metric request, second controller, merge, publication or outside message. PR #4 stays private, draft and open. Fresh-test G4 remains unauthorized.

The prior user pause is preserved under `v20c/user-pause`; its root STOP was archived/removed in ca394527 after explicit continuation. No root STOP or STOP_WATCHER is present. A newly appearing root STOP must be respected, not automatically removed.

## Completed and sealed — never rerun

- C*: 1400/1400, metadata audit PASS. S2-lite COMPLETE: 23 groups each for fixed B1 and exploratory C*, CPU 451.058 s, zero metric/model calls. B1-0/B1-C FAIL; C* EXPLORATORY FAIL; C6/C7 remain NA where validation normalizers are absent. See `REPORT_PHASE_A.md` and `v20c/s2-lite` sealed results.
- Kaggle calibration 50/50. G1 PASS: 34/34 invertible fits, max 7.427654 s/clip. Power estimates require 64 mel-SSIM / 54 PQ sources, versus dev-1 N=24.
- V/S generation audit PASS: 1,036 clips (336 train; 700 fresh-test generation only). Two ablation generation shards COMPLETE: 720/720 interventions, 280/280 R7 PCM16 hashes match original S. R3 seeds 0/1/2 produce identical latent and PCM16 hashes on all forty sources: deterministic repeated conditions, not independent stochastic replicates. Keep all registered rows/source clustering; no rerender.
- ViSQOL builds PASS with matching binary/model hashes. CPU M/S COMPLETE on forty sources. Both codec-comparison tempfix jobs COMPLETE: SAME-L/DAC/EnCodec on twenty sources each. Preserved SAME-L outputs were reused by hash. Never repeat the diagnosed DAC hop-floor or parent-directory recovery.
- Codec-score-dev-2 COMPLETE: 168 samples / 24 train sources, 6036.37 s wall time. All 11 GPU sessions are terminal and reconciled: logged new T4-hours 8.714687353 (aajayagh 4.537314861; lquangnhtt 4.177372492). Retained reservation bounds total 44.166666667; these are not billed usage. Terminal receipts and required ledger evidence are committed.

## Active jobs — all version 1, never resubmit

| Folder under v20b | Kernel ref | Kernel ID | Last status | Bounded log observation |
| --- | --- | --- | --- | --- |
| codec-generate-1 | aajayagh/sc203-v20-codec-generate-1-20261110 | 144161954 | RUNNING | {"elapsed_seconds": 22090.670122229, "completed": 210, "total": 224} at 2026-11-10T14:22:22.830299+00:00 |
| ablation-score-2-1 | lquangnhtt/sc203-v20-ablation-score-2-1-20261110 | 144203362 | RUNNING | {"elapsed_seconds": 4182.558780608, "completed_records": 59, "row": "sensitivity-shelf-high-1dB"} at 2026-11-10T14:17:53.083517+00:00 |
| ablation-score-2-2 | lquangnhtt/sc203-v20-ablation-score-2-2-20261110 | 144203375 | RUNNING | {"elapsed_seconds": 4378.85515828, "completed_records": 93, "row": "R5-1415488_deg1"} at 2026-11-10T14:21:10.906108+00:00 |
| ablation-score-2-3 | lquangnhtt/sc203-v20-ablation-score-2-3-20261110 | 144203381 | RUNNING | {"elapsed_seconds": 3900.914510172, "completed_records": 69, "row": "R2-MS-GPU"} at 2026-11-10T14:12:49.242374+00:00 |
| ablation-score-2-4 | lquangnhtt/sc203-v20-ablation-score-2-4-20261110 | 144203392 | RUNNING | {"elapsed_seconds": 4042.522274861, "completed_records": 85, "row": "R4-2063917_deg7"} at 2026-11-10T14:15:44.567927+00:00 |

Watcher PID **37847** is alive and status-only, with `s2_auto_launch=false`. It polls every ten minutes; manual checks must remain <=9 minutes apart. Owned awake helper 67654 exited at 13:49:11Z, reason unestablished. Another session owns **caffeinate -i -s PID 68504** and holds idle/system sleep assertions. Preserve it, do not duplicate it, and never kill it at this task closeout. Details are in `OPERATIONAL_DEVIATIONS.md` and `v20c/user-continue/awake-observation-20261110T1400Z.json`.

## Immediate next steps

1. Monitor/collect the four existing dev-2 ablation jobs. Do not compute partial group statistics. Use `scripts/v20/kaggle_job.py collect-json <folder>` for terminal JSON/seals; `kaggle_progress.py <folder>` is a bounded read-only live log observer. Set KAGGLE_CONFIG_DIR to the user's `.config/sc203` and use `.qa/v15-remote/bin/python`. Serialize reads per account; the watcher also holds these exclusive read locks. A lock refusal is an observer collision, not a remote failure or reason to restart a job.
2. Wait for the original **codec-generate-1** job to COMPLETE and collect its JSON evidence. It owns 200 descriptive baseline clean sources plus 24 train dev-1 sources. Never interrupt or replace it. Then package four dev-1 codec-score jobs using `prepare_codec_score.py dev 1 --parts 4 --chunk <1..4>` (six complete sources / 42 samples per chunk, matched to ablation ownership). Commit each immutable bundle before its sole `kaggle_job.py submit` call. Do not use the old one-part dev-1 layout.
3. Also prepare four separate descriptive baseline jobs with `prepare_codec_score.py run1400 <1..4> --parts 4` (50 sources / 350 samples each). Do not mix the old two-part layout. Prioritize dev dependencies when scheduling CPU slots. Never use baseline outcomes for selection. Exact source partitions already have metadata PASS receipts in `v20c/codec-score-partitions.json` and `v20c/codec-score-dev1-partitions.json`.
4. Once all four dev-1 codec receipts are complete, `pack_ablation_score.py 1` packages four disjoint five-source scoring jobs. The current packer checks all four codec owners first, then binds each ablation chunk only to its matching owner. Commit bundles before one submission each. Dev-2 is already submitted and must never be packaged/submitted again. G2 later inherits all four codec caches (including the four non-ablation dev sources) through these ablation outputs.
5. After all **eight** ablation scoring jobs are COMPLETE, run `audit_ablation.py <manifest> <new-audit.json> <eight-folders>` before analysis. It verifies all forty sources, row/latent counts, seals, zero pending intents and no duplicate new requests across source owners. Imported copies are not new metric requests. Manifest: `v20c/ablation-manifest.json`. Then run `analyze_ablation.py <manifest> <new-result.json> <eight collected/ablation-scored/result.json paths>` once and `report_ablation.py <result> --output <new-figure-folder>`; commit the audit, results and reports. These read stored scores only; no rescoring.
6. For the descriptive complete-support codec report, `report_codec.py --run1400 <four results> --dev <four dev-1 results plus existing dev-2 result> --result <new-result.json>` writes `CODEC_CEILING.md`. Keep train/test tables separate and never infer a universal decoder bound from D(E(C)).

All paths prefixed v20b/v20c above are beneath `outputs/v16_20261108T162135Z/`. Local stored-score analysis/plotting uses the existing `.qa/v14-device/bin/python` environment with the required scripts import paths; do not change the pinned Kaggle scoring runtime.

## Locked causal gate and later work

Use the complete 40-source train support, seed 20261110, 1,000 source resamples, Holm H1–H4. If the train R6−R5 pattern differs from published -0.2318 by >0.05, diagnose measurement before interpretation; never tune from official-test outcomes. If any H1–H4 point effect is within ±0.01 of its threshold, extend once to about 100 train sources under the same registered design, preserving the initial results. Do not silently enlarge M1 dev-1/dev-2.

The registered decision tree: codec loss R0→R2 >=70% of R0→R3 permits M1 G2/G3; generation R2→R3 >=50% requires a design-only partially noised E(X)/SDEdit proposal and user review before G2. Timing explaining >50% requires restating the SSIM interpretation. Any non-codec/unresolved branch waits for the user before G2. **G2 is currently closed.**

Only after a committed complete causal result allows it: write/commit `v20b/pre-g2-review.json` with the hashed causal analysis and power/codec interpretation, then use `prepare_development.py g2`; inherit existing G1/codec/ablation results. Cheap-stage futility stops M1. Otherwise `pack_m1_followups.py learned` then `report` provide learned metrics/full reports. G3 requires PASS_G2 and the committed causal codec branch. Prepared helpers: `pack_g3.py`, `g3_worker.py`, `g3_design.py`, `freeze_g3.py`; planted grid/halving/cache reuse controls passed. No G2/G3 bundle, fit choice or freeze has been launched. `NOVELTY_M1.md` contains the recorded ITO-Master/LOUDAR full-text comparison.

`report_final.py` is prepared but not invoked. It requires committed evidence, explicit evidence-backed W1–W12 review, terminal jobs/GPU receipts, and resolved measurement/extension gates. Finish `REPORT_v20.md` and `ACCEPTANCE_v20.json` honestly; verify PR #4 remains private/draft/open, stop the watcher cooperatively through STOP_WATCHER, push, and report in Vietnamese. Do not stop external caffeinate PID 68504.

Every commit must hold the shared publication lock: `python3 .qa/v20c_commit.py '<message>' <exact-paths> --push`. Never stage unrelated dirty artifacts. No absolute user-home paths in committed content. Update this handoff and `PROGRESS.md`, commit and push <=60 minutes apart. Keep the watcher alive while work remains. Resume text: `RESUME_v20.txt`.
