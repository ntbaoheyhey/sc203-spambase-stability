# CODEX PROMPT v23 (COMPLETE, SELF-CONTAINED): fix and finish F0 (FGD vs DFT) → F1 → F2, all v22 rules kept

This is a **new Codex session** with no memory. It supersedes v22, v21c and every earlier snippet. All v22 rules stay in force, unchanged unless section W says otherwise. Previous sessions did a lot of work: **never redo it**. Read the whole prompt before acting.
- Language: reply to the user in Vietnamese, short.
- Your role: executor and co-researcher (you are a strong max-reasoning model). The reviewer (Claude) owns the main direction, and section V is the reviewer's decision. The user owns approvals.

## D-0. FIRST ACTION: reconcile, then continue only from the unfinished point
1. In the worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel` (branch `research-v5-panel`), run `git pull --ff-only`. The last known HEAD at 18:50Z on 2026-11-11 was `1146b981`.
2. Read, in this order:
   1. `docs/v21/STATE.md`;
   2. `docs/v20/AUTHORIZATION.md` (all entries incl. v22);
   3. `docs/v21/HANDOFF_v21.md`;
   4. the tail of `docs/v20/PROGRESS.md`;
   5. `docs/v21/BLOCKED.md` (esp. the 18:01Z CUDA entry);
   6. `docs/v22/RECONCILE_v22.md`;
   7. `docs/v22/PHASE_R_FINAL.md`;
   8. `docs/v22/DIRECTION_PROPOSAL.md`;
   9. `docs/v22/RESEARCH_v22.md`;
   10. `docs/v22/DFT_DESIGN.md`;
   11. `docs/v22/PARETO_PROTOCOL.md`;
   12. `docs/v22/METRIC_VALIDITY_FINDINGS.md`;
   13. `docs/v21/FGD_DESIGN.md`;
   14. `git log --oneline 1146b981..HEAD`.
3. Known at 18:50Z. Verify these; do not trust them.
   - **Phase R final** (100 train sources) = **CODEC_G2_ALLOWED**: codec share 97.87% [97.20, 98.46]; H1 supported (−0.116).
   - **F0 GPU pilots** `fgd-f0-oracle-v22` and `dft-f0-oracle-v22` (lquangnhtt) both ERROR with "CUDA illegal memory access" after 8 and 26 of 77 steps. Each spent about 55 min in setup before training started. No checkpoint and no quality result.
   - **CPU recoveries** `fgd-f0-cpu-r1-v22` and `dft-f0-cpu-r1-v22` were RUNNING. `f0-eval-cpu-check-v22` was submitted at 18:40Z.
   - Disk free was 88.5 GB (it was 147 GB at 01:35Z).
   - Logged T4-h across all v20–v22 accounting receipts is about 21.8.
4. Write `docs/v23/RECONCILE_v23.md`: a DONE / IN PROGRESS / NOT STARTED table with evidence (commit, file hash or kernel status) for every v22 and v23 item. Never resubmit a RUNNING, QUEUED or COMPLETE job. Never rescore sealed results. Never re-record an existing amendment.
5. Update STATE.md, commit, push, and continue from the first unfinished row without waiting.

## A. Project context (verified numbers; cite the files, not this prompt, in reports)
- **SonicMaster** (ICML 2026, arXiv 2508.03448) is a text-guided all-in-one music restoration and mastering model: a flow-matching DiT in the frozen Stable Audio Open "Oobleck" VAE latent (64 channels, about 21.5 Hz). It uses its own dataset: 23,500 train / 500 validation / 1,000 test sources × 7 variants.
- **Notation:**
  - X = degraded input
  - C = clean
  - V = D(E(X))
  - S = SonicMaster output
  - Cv = D(E(C))
  - ẑ = predicted latent
- **Reproduction** matches the paper (run1400 on 200 official-test sources: KL 0.887, Mel-SSIM 0.611, PQ 7.694).
- **B1 (VAE-bypass delta transfer) FAILED.** Source: `outputs/v16_20261108T162135Z/v20c/s2-lite/*/result.json`. All three variants gain Mel-SSIM over S (B1-0 +0.139, B1-C +0.113, C* +0.189) but lose PQ (−0.55 / −0.59 / −0.26; the limit is −0.10) and fail KL (≤ 1.05·KL(S)). **Lesson: moving toward X raises Mel-SSIM trivially and destroys restoration.** Any new method must win on a Pareto basis, not on Mel-SSIM alone.
- **Phase R** (40 official-train sources, TRAIN_ONLY_EXPLORATORY; `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json`):
  - Codec share of the Mel-SSIM drop: **0.975** [0.959, 0.987]. Generation 0.025. Timing ≈ 0.
  - Measurement check: −0.228 vs the published −0.232.
  - Means:

    | Row | Mel-SSIM | ViSQOL |
    |---|---:|---:|
    | R0 C | 1.000 | 4.73 |
    | R2 Cv | 0.653 | 4.02 |
    | R3 SonicMaster(C) | 0.644 | 3.93 |
    | R5 X | 0.761 | 3.82 |
    | R6 V | 0.533 | 3.40 |
    | R7 S | 0.609 | 3.85 |

  - Other codecs on clean audio (Mel-SSIM / ViSQOL): EnCodec-48k 0.781 / 4.38; DAC-44k 0.764 / 4.20; SAME-L 0.718 / 4.08.
  - Mel-SSIM drops to 0.638 under a 20 ms shift while ViSQOL is unchanged. Measured pipeline lag is 0.
  - **Update (100 sources, `docs/v22/PHASE_R_FINAL.md`):** the extension is COMPLETE. The branch is **CODEC_G2_ALLOWED**: codec share 97.87%, H1 −0.116 supported, H2–H4 not met, ViSQOL R0 4.73 → R2 4.03. F0 is open; Phase R needs no further work.

## V. Reviewer's direction decision for v22 (made by the reviewer, not delegated)
Evidence base:
- the numbers in section A;
- Codex's own red-team and alternatives files;
- the reviewer's literature check on 2026-11-11: AudioGAR (arXiv 2610.05691: decoder-only fine-tuning with frozen encoder and generator, using generator-denoised intermediate latents, on AudioX), Transfer VAE Training (arXiv 2507.20291), PGSR (2608.09133), StableSR CFW (2305.07015).

**Verdict: keep FGD as the main bet, with four changes.**
1. **Why keep it.** About 97.5% of the Mel-SSIM drop and a large ViSQOL drop (4.73 → 4.02) occur at the codec. ViSQOL confirms the drop is not only a Mel-SSIM artifact. The generator itself is within about 0.04 of Cv. Only a decoding-side method attacks the measured bottleneck without retraining the 522M-parameter DiT. Better codecs (EnCodec/DAC) show more information is recoverable, but swapping the codec needs DiT retraining, which is out of scope.
2. **Change 1: a mandatory matched control arm "DFT" (decoder-only fine-tuning, no X).** This is AudioGAR-style: frozen encoder and SonicMaster; the decoder (or the same-size zero-init adapter fed only by z) is fine-tuned on (ẑ or E(C)+noise) → C.
   - Run DFT next to FGD in F0 and F1 with the same capacity, loss, data and T4 budget.
   - Scientific purpose: FGD's claim is "information from X helps beyond better decoding". Without DFT, reviewers will say the gain is just decoder fine-tuning.
   - If DFT ≈ FGD, the contribution becomes DFT (simpler, no copy-X risk). Report this honestly.
3. **Change 2: a Pareto / copy-X control, reported (not a new gate).**
   - For every arm, also report the waveform blend frontier α·X + (1−α)·S for α ∈ {0, 0.1, …, 1}, from stored S and X. No new generation.
   - Report each arm's PQ, KL and ViSQOL at matched Mel-SSIM against that frontier.
   - A method that lies on or under the blend frontier is "copying X". It cannot be claimed as an improvement even if a gate passes (B1 lesson).
4. **Change 3: the evaluation-validity side track** (CPU, sealed data only).
   - Write a `docs/v22/METRIC_VALIDITY_FINDINGS.md` section: codec Mel-SSIM vs ViSQOL, shift/gain/EQ sensitivity, and the observation that S barely beats X on ViSQOL (3.85 vs 3.82).
   - This is a secondary paper contribution and uses no new compute.
5. **Change 4: deprioritise.**
   - Codec replacement and consistency distillation: literature only.
   - M1 and low-band fusion stay as cheap CPU baselines.
   - B1 is closed.

**Gates unchanged (user rule).** Phase R registered extension → decision branch. F0.1 pass = Mel-SSIM(D'(z, X)) − Mel-SSIM(Cv) ≥ 0.05 with source-bootstrap CI > 0 and ViSQOL not lower. F0.2 sanity checks. G-F1 thresholds as in section 3. G4 fresh-test scoring forbidden. Apply the same F0.1 gate to DFT (with D'(z)) and report it; DFT passing does not open FGD and vice versa.

**V.4 Compute (the user allows more generous use; real quota only).**
- Accounts: the 6 named profiles, plus up to 2 new SC203 profiles **only if** they appear in `~/.config/sc203/kaggle-profiles.json` after 2026-11-11 02:15Z. Record new profile names (names only) and verify identity, private assets and bootstrap (offline wheels if DNS fails) before the first job.
- Never use the default `~/.kaggle/kaggle.json` or any non-SC203 credentials (another project's accounts exist on this Mac).
- Never print or commit tokens.
- Pilot cap raised from 4 to **8 T4-h per arm**.
- F1 training budget: up to about 60 T4-h in total across accounts, with checkpoints every ≤30 min, and resume across 12 h sessions. Still never start a job that cannot finish in its session.
- The v22 entry is already recorded; do not re-record it.

**V.5 Research you must do yourself** (in addition to 5d. v22's file exists, so extend it in `docs/v23/RESEARCH_v23.md`, including W.3 and any 2026 work on decoder adaptation for generative audio restoration):
- (a) Find and read in full: AudioGAR (2610.05691), PGSR (2608.09133), Transfer VAE Training (2507.20291), and any 2025–2026 audio work fine-tuning or conditioning a latent decoder for restoration (search ICASSP/Interspeech/ISMIR/WASPAA/NeurIPS/ICML/ICLR 2025–2026).
- (b) Red-team change 1: what would make DFT a stronger main method than FGD?
- (c) Check whether any published work already reports "codec bottleneck share" for SonicMaster-like restorers. If yes, cite it and adjust the novelty claim.
- (d) Propose the best listening-test protocol for this setting (MUSHRA-like, with hidden reference and anchor), costed for the team's volunteers.
- Direction switches follow **V.6** below.

**V.6 Pre-approved self-switch (user, 2026-11-11 02:16Z: "if confident, decide yourself; I approve everything, provided Codex checked it thoroughly and it passed the internal grading").** You MAY switch the main method without waiting, **only if ALL of the following hold**. Otherwise, write a proposal and keep the current direction.
1. **Evidence:** paired, train-only results (official train split; `fgd-dev` for gates, `fgd-select` for choices). Zero test or validation use, and the same pinned scoring runtime for all arms.
2. **Locked gate passed:** the candidate passes the unchanged gate of the stage it claims. For a decoder-side arm that is F0.1 (+0.05 over Cv, CI > 0, ViSQOL not lower) and then G-F1. For any other method family it is G-F1 directly, on the full `fgd-dev`.
3. **Beats the current main arm:** the paired source-bootstrap difference on the primary metric family is in its favour (CI > 0 on Mel-SSIM, or on ViSQOL with Mel-SSIM not worse), with PQ/KL/FAD not worse beyond the G-F1 tolerances.
4. **Pareto check passed:** it lies strictly above the X/S blend frontier on PQ, KL and ViSQOL at matched Mel-SSIM (no copy-X).
5. **Robustness:** the effect holds in ≥ 2 training seeds, and in ≥ 15 of 19 degradation types it is not worse than S beyond tolerance. Every failing type is listed.
6. **Internal grading:** you score it with this rubric, each criterion 0–3, total /18:
   - (i) gate evidence;
   - (ii) effect size vs the main arm;
   - (iii) Pareto/copy-X;
   - (iv) novelty vs the closest prior work, with links read in full;
   - (v) compute/feasibility within real quota;
   - (vi) red-team (strongest reviewer objection answered with evidence).

   Pass = **≥ 15/18 with no criterion below 2**. The rubric table goes in the proposal.
7. **Record before switching:** commit `docs/v22/DIRECTION_PROPOSAL.md` (evidence paths + hashes, rubric, the cost to finish, what changes, what is kept as baselines). Then add one AUTHORIZATION.md entry: "v22 self-switch to <method> under user pre-approval 2026-11-11 02:16Z, criteria V.6.1–7 met: <commit>". Only after that, update STATE and continue on the new main method.
8. **Limits:**
   - At most one self-switch per 24 h.
   - Never switch on descriptive or test-derived numbers.
   - The switch never relaxes any locked gate, provenance rule or hard stop (fresh-test scoring, non-SC203 credentials/projects, deleting evidence, publish/merge, disk < 50 GB, STOP file).
   - The old main arm stays as a reported baseline.


## W. Reviewer decisions for v23 (made after reading the repo at 18:50Z; record ONE AUTHORIZATION entry "v23: reviewer F0 execution plan W.1–W.6 (all compute on Kaggle), user 2026-11-11 18:50Z, no gate change")
**Direction unchanged:** FGD is the main gated arm and DFT the mandatory matched control. The 100-source Phase R confirms the codec bottleneck (97.9%). No evidence yet favours a switch (DIRECTION_PROPOSAL 4/18). The V.6 self-switch rule stays exactly as written.

**W.1 Diagnose the CUDA crash before more GPU spend.** The crash is data-dependent: different steps (8 vs 26) with random window offsets. That points to an out-of-bounds index or slice on GPU, which CPU would report as an IndexError. It is not proven to be hardware.
1. **Kaggle CPU dry-run, no model:** replay the exact sampler (same seed 20261111, manifests, window offsets and lengths) for all 77 steps of both arms. Assert every latent/audio slice is in bounds and that the latent/waveform lengths agree (hop 2048). Record any violating sample. This is cheap and needs no GPU.
2. If a violation is found: fix only the indexing/padding bug (no scientific change), add the assertion permanently, unit-test it, and record it as a deviation.
3. GPU retry settings:
   - one T4 only (no DataParallel or multi-GPU);
   - fp32;
   - `torch.backends.cudnn.benchmark=False`;
   - `CUDA_LAUNCH_BLOCKING=1` for the first 5 steps only, then off;
   - the explicit bound assertions on;
   - a checkpoint every 10 steps.

   Classify it as a pre-metric infrastructure recovery: up to 3 per arm, each with a recorded remedy. If it still crashes at a non-data location, try another account or GPU type.
4. **Pairing rule:** the F0 verdict compares FGD and DFT trained on the same device type and the same step count. CPU r1 runs already in flight may finish and are reported. If one arm finishes on CPU and the other on GPU, the pair is not valid for V.6 or the gates until a matched rerun exists.

**W.2 Remove the 55-minute setup waste.**
- Package the prepared F0 train windows, clean latents (E(C)) and σ receipt **once** as a private, versioned Kaggle dataset (train-only content, LFS/receipt hashes preserved).
- Mount it in every later F0/F1 job instead of rebuilding.
- Verify mounted hashes before use.

**W.3 Novelty correction** (from your own RESEARCH_v22). DisCoder (arXiv 2502.12759, ICASSP 2025) fine-tunes a DAC decoder and adds an encoder-feature skip connection for music, so it is the closest prior art to FGD.
- FGD's novelty claim must be narrowed to: degraded-input conditioning plus prompt-derived per-degradation gate, inside a frozen text-guided generative restorer, with a causal codec-bottleneck analysis. That combination is unproven.
- Add a **DisCoder-style ablation** to F1: skip features from the frozen Oobleck encoder of X instead of the waveform branch, with the same capacity.
- Update RESEARCH_v23 and the paper outline accordingly.

**W.4 Disk guard.** Free space fell from 147 to 88.5 GB in about 17 h.
- Before any Mac download, project the remaining usage.
- If free space is below 60 GB, write a BLOCKED entry and move bulky intermediate audio to Kaggle datasets rather than the Mac.
- Never delete evidence. The hard stop stays at < 50 GB.

**W.5 Compute.** Unchanged from V.4: ≤ 8 T4-h per F0 arm (attempts included, logged hours), about 60 T4-h for F1, real quota only. The 6 named profiles plus up to 2 new SC203 profiles, only if present in `~/.config/sc203/kaggle-profiles.json`. Never print tokens.

**W.6 Run everything on Kaggle (user, 2026-11-11 18:54Z: "Kaggle has plenty, run it all there").**
- All compute goes to Kaggle kernels on the allowed SC203 accounts: the W.1 dry-run, training, scoring, analysis, packaging, and building the W.2 dataset. That covers Kaggle CPU sessions for CPU work and Kaggle GPU for training/generation. Spread jobs across accounts in parallel.
- The Mac only orchestrates: git, submitting and collecting jobs, light metadata/JSON checks, and docs. It runs no training, scoring or audio processing, and does not download bulky audio. Small result JSON/logs are fine.
- Prefer GPU for F0/F1 training once W.1 passes. FGD and DFT of a pair must still run on the same device type and step count.
- Each job must fit its Kaggle session limit, with checkpoints so it can resume in the next session.
- The rules on real quota, never printing tokens, and SC203-only profiles stay unchanged.

## B. Machine and where things are. Verify every path; never guess.
**Machine:** the user's **Mac**. Run everything locally from the Mac. Kaggle jobs are submitted from the Mac. All state, data, envs and credentials are local. Nothing runs from a cloud container.

| Item | Known location (verify) | How to verify |
|---|---|---|
| Repo checkout | **`~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`** (branch `research-v5-panel`; HEAD 363d3cb0 at 17:49Z). The old `~/sc203-spambase-stability` clone is OBSOLETE: do not use it | `git -C <path> status -sb`; `git log -1` |
| Remote | private `github.com/ntbaoheyhey/sc203-spambase-stability`. PR #4 = draft, private, open | `git remote -v`; `gh pr view 4 --json state,isDraft` |
| Pinned Python envs (inside the repo, gitignored `.qa/`) | scoring/analysis: `.qa/v14-device/bin/python`; Kaggle client: `.qa/v15-remote/bin/python`; watcher: `.qa/v16-metrics311/bin/python` | run `--version`; compare with `environment.lock` and `docs/v20/KAGGLE_ENV.md` |
| Commit helper | `python3 .qa/v20c_commit.py '<msg>' <exact paths> --push` (shared publication lock) | file exists |
| Kaggle accounts | `~/.config/sc203/kaggle-profiles.json` (6 named profiles + up to 2 new SC203 profiles the user is adding; see V.4) via `src/sonic_panel/kaggle_accounts.py authenticate(account)`. Set `KAGGLE_CONFIG_DIR` to `~/.config/sc203` as the handoff says. Doc: `docs/v16/KAGGLE_ACCOUNTS_20261110.md` | list profile **names only**; never print or commit tokens |
| GPU ledger | `registry/v20-gpu-ledger.jsonl` (22 lines at 15:00Z); runs: `registry/v20-runs.jsonl` | `wc -l` |
| Run outputs | `outputs/v16_20261108T162135Z/` (subfolders `v20b/`, `v20c/`, `watch/`, `v19/`, ...) | ls |
| Freeze / prereg | `FROZEN_SELECTION_v18.json`; `docs/v16/PREREG_v18_CSTAR.md`; `docs/v20/PREREG_M1.md`; `outputs/.../v20c/ablation-manifest.json` | sha256 matches the committed receipts |
| SonicMaster dataset (full, local), revision `04cc0dd51ff748b41373308d9ee152796c840233` | **Unknown to the reviewer.** Gitignored `data/` in the repo, or a Hugging Face cache, or another folder | find it from the code that built `docs/v20/DATA.md` (grep `scripts/v20` and `src/` for the loader / revision), then verify 1,894 metadata file hashes as DATA.md did |
| SonicMaster checkpoint (HF `amaai-lab/SonicMaster`), Oobleck VAE, CLAP, FLAN-T5 | **Unknown.** Gitignored `checkpoints/` or the HF cache | find via the code and the pinned hashes in `docs/v20/KAGGLE_ENV.md` / `docs/v16`; verify sha256; **never redownload if a verified copy exists** |
| Watcher | `tools/v16_watch.py`. Status file `docs/v16/WATCH_STATUS.md`. Stop flag `outputs/v16_20261108T162135Z/watch/STOP_WATCHER`. Last PID 37847 | `ps -p` |
| Keep-awake | external `caffeinate -i -s` PID 68504, owned by another session: **never kill it**. Own watcher runs under `nohup caffeinate -dimsu` | `ps` |
| Other projects on this Mac | e.g. `~/Documents/ChatGPT/zaic` and any non-SC203 Kaggle credentials | **never touch** |

Amendment 16:25Z (already recorded): the full audio (505.6 GB) was never local and is NOT required. Checkpoints and the 1,894 metadata files are already hash-verified (`docs/v21/ONBOARDING_CHECK.md`). Audio provenance follows amendment-2 (section 0).


## 0. Authorization

Already recorded in `docs/v20/AUTHORIZATION.md` (v21 addendum and amendments). Do not re-record it; add only the single v22 entry from section V.

- **2026-11-10 08:40Z (user):** GPU caps removed. The former 12 T4-h cap and gate 58 no longer apply. Only real per-account Kaggle quota applies, plus complete-job feasibility: never start a job that cannot finish in its session.
- **Six Kaggle profiles are allowed:** aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie.
  - Authenticate only via `src/sonic_panel/kaggle_accounts.py` (`~/.config/sc203/kaggle-profiles.json`).
  - Verify identity and the pinned private assets before the first job on each account.
  - Never print tokens. Never use any other profile on the Mac.
- **2026-11-10 15:49Z (user):** the user delegated the research direction to the reviewer, saying: use the resources, waste nothing. The reviewer chose: close the causal study, then FGD (sections 2–4). This authorizes FGD on official **train** sources and Kaggle GPU within the real quota.
- **Still forbidden:**
  - scoring the 700 fresh-test clips (G4);
  - any official-test-driven choice;
  - duplicate sealed metric requests;
  - merge or publish. PR #4 stays private, draft and open.

### Amendments already granted (recorded in AUTHORIZATION.md; do not re-record)
- **Amendment-1 (user 16:25Z):** full audio local is NOT required.
  - Phase R uses existing Kaggle outputs/caches only.
  - FGD audio means selected official-TRAIN clips only, preferably fetched INSIDE Kaggle jobs.
  - Download to the Mac only if strictly needed, report the size first, and **keep ≥50 GB free** (other projects run on this Mac).
  - Spread jobs over all 6 accounts.
- **Amendment-2 (user 17:24Z), audio provenance.** Phase R never waits on audio.
  1. Pin the HF dataset revision `04cc0dd51ff748b41373308d9ee152796c840233`. Resolve the needed files via the HF API tree at that revision and record path, size and LFS oid (the SHA256 of the stored file or shard) as EXPECTED. Commit that manifest before downloading.
  2. After download, recompute SHA256 and size; they must match exactly. One re-download is allowed; a second mismatch stops with evidence.
  3. Then record the per-clip SHA256 of the decoded audio as a first-seen receipt, and require a match on reuse.
  4. For a non-LFS file, use ETag + size as weaker provenance, labelled as such.
  5. Cross-check source IDs and splits against the 1,894 verified metadata files: train only, with zero validation or test.

  "Asset not hash-verifiable" now means failing steps 1–4.
- **5b/5c/5d (user 16:51Z / 17:07Z / 17:35Z):** anti-context-loss, do-not-stop-until-done, and independent deep research (sections below).


## 1. Phase R: DONE (CODEC_G2_ALLOWED). Only verify; never rerun
1. Collect every COMPLETE extension and baseline owner via the existing collectors (`scripts/v20/kaggle_job.py collect-json`). Let RUNNING ones finish. Missing owners get the allowed recoveries (pre-metric infra: up to 3 with a concrete remedy; post-metric: 1).
2. When all extension owners are complete: run the integrity audit, then the **unchanged registered combined analysis** on complete common support (40 + 60 sources). Keep the original 40-source analysis separate.
3. Commit `docs/v22/PHASE_R_FINAL.md`: H1–H4 Holm, component shares, the decision branch, ViSQOL, and the codec ceilings (train and test tables separate).
4. Branch rule (unchanged): only the codec branch (codec ≥ 70%) opens F0. Any other branch parks FGD/DFT in BLOCKED.md and the session continues with the validity side track, research and baselines.

## 2. Phase F0: feasibility, FGD **and** DFT (opens only after section 1 gives the codec branch)
Use the existing prepared F0 bundles and `fgd-data-v2` manifests (570/64/32 train sources, train-only shards, LFS provenance). Do not rebuild what exists; extend it.
- **F0.1 oracle**, same σ calibration as already prepared:
  - FGD: D'(E(C) + noise, X);
  - DFT: D'(E(C) + noise).

  Each pilot ≤ 8 T4-h. Score both on `fgd-dev` with the pinned runtime. Gate (unchanged): ≥ +0.05 Mel-SSIM over Cv, CI > 0, ViSQOL not lower.
- **F0.2 sanity** (FGD): X := C ≥ 0.90; X := matched-RMS noise ≥ Cv − 0.01; w = 0 bit-exact.
- If FGD fails F0.1 but DFT passes: continue DFT to F1. If DFT then meets every V.6 condition, self-switch to DFT as the main method; otherwise keep it as the control arm and write DIRECTION_PROPOSAL.md. If both fail: park both and continue the side tracks.

## 3. Phase F1: real SonicMaster latents
- Generate and **save ẑ** (float16 + SHA256) for `fgd-train`/`dev`/`select` with pinned SonicMaster (10 Euler steps). Reuse any existing generation receipts.
- Train FGD and DFT with matched capacity, loss (multi-resolution STFT + mel L1 + waveform L1; adversarial term only if locked beforehand) and budget. **X is never a target.**
- Log every hyperparameter, seed, step, loss and wall time to `registry/v22-runs.jsonl`.
- **G-F1** (unchanged), on `fgd-dev`, each arm vs S:
  - ΔMel-SSIM ≥ +0.03, CI > 0;
  - ViSQOL Δ ≥ 0;
  - PQ Δ ≥ −0.10;
  - KL×1000 Δ ≤ +0.15;
  - FAD not worse by > 10%;
  - attribute errors (comp with RMS column, EQ, stereo, volume) not worse by > 0.05.

  Report all 19 types.
- **Ablations:**
  - FGD without gate;
  - w ∈ {0, 0.5, 1};
  - DFT;
  - FGD trained on E(C) only;
  - low-band replacement (cutoff chosen on `fgd-select` only);
  - M1;
  - B1-0.

  Plus the **blend-frontier Pareto report** (V change 2). Choices are made on `fgd-select` only. fANOVA over logged runs.

## 4. Phase F2: freeze, then stop
Write `docs/v22/PREREG_FGD.md` (final arm, config hash, primary metric family, Holm). Commit the freeze. **Stop before any fresh-test scoring** (G4 needs the user). Prepare, but do not score, the latents for the 700 fresh-test clips.

## 5. Operations

- Keepalive: watcher status-only, manual checks ≤ 9 min apart.
- `docs/v20/PROGRESS.md` (continue it) plus `docs/v21/HANDOFF_v21.md` every ≤ 60 min, committed and pushed. Each must restate section 0 and give one resume line.
- If the user pauses (root `STOP`), stop cleanly and write the handoff.
- If any account reaches quota, move to the next account. Never abandon a running job midway.
- GPU ledger: append every session to `registry/v20-gpu-ledger.jsonl`, with the account.

## 5b. Anti-context-loss rules (mandatory)
You WILL lose context: compaction, long runs, or an account switch. Never rely on memory for numbers, paths, kernel IDs, hashes, or what is authorized.
1. **Live state file `docs/v21/STATE.md`.** Keep it at most 60 lines and overwrite it, do not append. It holds:
   - the current phase and step (e.g. "R.3 dev-1 codec chunk 2/4");
   - the exact next action;
   - running jobs (account, kernel ref and ID, submitted UTC, expected end);
   - the last verified HEAD;
   - open blockers;
   - the forbidden list: no fresh-test scoring, no resubmit, no rescoring sealed results, no other Kaggle profiles, no merge/publish, keep ≥50 GB free, never kill caffeinate 68504;
   - one resume line.

   Update it after **every** completed step, every job submit or collect, and every decision. Commit and push it with the helper.
2. **Re-read trigger.** After any context compaction or summary, after any gap of more than 15 minutes, before any submit or download or GPU spend, and whenever unsure: re-read in this order before acting:
   1. `docs/v21/STATE.md`;
   2. `docs/v20/AUTHORIZATION.md` (with the v21b addendum and amendment);
   3. the latest `HANDOFF_v21.md`;
   4. the tail of `docs/v20/PROGRESS.md`.

   Then `git pull` and check that HEAD matches STATE. If STATE and the repo disagree, trust the committed evidence (receipts and seals), fix STATE, and record the mismatch.
3. **Start-of-step self-check.** Write it as a line in PROGRESS before each step: "Phase/step? Authorized by which line? Does it duplicate a sealed or running job (checked how)? Which account and quota?"
4. **No values from memory.** Copy every number, path, hash and kernel ID from a file or a command output in this session, and cite its source file in your reports.
5. **Handoff.** `HANDOFF_v21.md` at least every 60 minutes. It restates section 0 plus the amendment and has a paste-ready resume prompt, so that a fresh Codex can continue from the repo alone.

## 5c. Do not stop until done (mandatory)
- **DONE means only one of these:**
  - (a) F2 freeze + prereg committed and pushed, then stop before fresh-test scoring;
  - (b) a written stop rule is hit:
    - the Phase R branch is not "codec ≥ 70%";
    - F0.1 FAIL;
    - an identical prior method is found;
    - a root `STOP` file exists;
    - a required asset cannot be verified by hash;
    - all 6 accounts are out of quota with jobs still needed;
    - the next step would need authorization this prompt does not give.

  Each stop must be reported with evidence.
- **Anything else is not a reason to end your turn.** That includes: a job still running, a pause between phases, a "summary so far", an error you can diagnose, or a question you can answer from the repo. Do not ask the user. Do not summarise and stop.
- **While waiting for Kaggle**, poll at least every 9 minutes, read-only and serialized per account. Meanwhile do useful non-duplicating work:
  - the novelty search and `FGD_NOVELTY.md`;
  - `FGD_DESIGN.md`;
  - adapter code + unit tests (w = 0 bit-exact, zero-init, gate parsing);
  - the train manifests and metadata audits;
  - packaging the next bundles;
  - report skeletons.
- **On an error:** diagnose the cause, record a deviation, and allow one recovery per failure type. If the same failure happens a second time, stop with evidence. Never resubmit a job that is running or sealed.
  - This "same failure twice" rule applies ONLY to remote jobs, scientific/metric steps, asset verification and data integrity.
  - **Pre-metric infrastructure failures** count separately: DNS/network, pip/bootstrap, HTTP 4xx/5xx on submit, queue or quota, a session killed before any metric output. Each job gets up to **3 recoveries**, each after a concrete, recorded remedy (e.g. a tiny bootstrap dry-run kernel on that account proving internet/pip works, an account proven to have internet, or pinned offline wheels attached as a private dataset). Only after the 3rd stop with evidence. Never change scientific pins.
  - A failure **after** any metric output keeps the strict one-recovery rule.
  - Kaggle internet needs a phone-verified account and `enable_internet: true` in the kernel metadata. Check both before blaming DNS.
  - **Local tooling errors do NOT count and are never a stop reason:** shell quoting, Python syntax, a typo, or a wrong path in your own helper command. Fix them and continue.
  - To avoid them, write every multi-line script to a file under `.qa/v21/scripts/`, run `python3 -m py_compile <file>` first, then execute it. **Do not use multi-line Python heredocs.**
- **Before any pause in output**, update `STATE.md` with the exact next action, then immediately continue with it.
- **When you are truly DONE:** write the final message (section 7), finalise STATE and HANDOFF, stop the watcher cooperatively via `STOP_WATCHER` (not caffeinate 68504), and push.

## 5d. Independent deep research (mandatory, runs in parallel while jobs wait; v22 targets in V.5)
You are a strong reasoning model. Act as a co-researcher, not only an executor. Goal: make sure FGD is the **right** next bet for an A/A* paper, or find a better one, with sources.
1. **Red-team FGD** in `docs/v21/RESEARCH_REDTEAM_FGD.md`:
   - Could Mel-SSIM's codec loss be a metric artifact (phase/fine structure vs. perception)? Use the ViSQOL rows and the sensitivity data when available.
   - Could an input-conditioned decoder "copy X" and undo restoration?
   - What would reviewers attack?
2. **Alternatives** in `docs/v21/RESEARCH_ALTERNATIVES.md`. Search broadly (arXiv, ICML/NeurIPS/ICLR, ICASSP/Interspeech/ISMIR/WASPAA/DAFx, TASLP, 2023–2026; ≥15 opened sources, ≥8 from 2025–2026). Candidates include, but are not limited to:
   - decoder fine-tuning on restored latents;
   - latent refinement / test-time latent optimization against X;
   - a better or compatible VAE (e.g. εar-VAE 2509.14912, SAME-L, GenAE 2602.15749);
   - residual/band-wise fusion (LatentFlowSR 2604.09188);
   - consistency or one-step distillation for fidelity;
   - DSP-edit transfer (our M1);
   - evaluation-validity contributions.

   For each candidate give:
   - the expected gain on the measured bottleneck, using our numbers;
   - T4-hour cost;
   - risk;
   - novelty against the closest prior work, with links;
   - a rank.
3. **Decision rule:**
   - You may run a cheap train-only pilot of a top-ranked alternative (≤ 8 T4-h each, on idle accounts, never delaying Phase R/F0) as an extra baseline or competitor, with a committed rationale.
   - **Switching the main direction is allowed only under V.6** (user pre-approval with strict conditions). Otherwise write `docs/v22/DIRECTION_PROPOSAL.md` and continue the current main arm.
4. **Citation hygiene:**
   - Every claim must have a link that you actually opened, with the date accessed.
   - Mark each claim *verified (full text)* / *abstract only* / *assumption*.
   - Never invent papers or numbers.

## 5e. Overnight never-idle mode (overrides 5c's stop list, user 2026-11-10 19:08Z)
- **Soft blockers become PARK + MOVE ON. Never end the session for them.** A soft blocker is any repeated job failure, an infrastructure problem, an unverifiable asset, a scientific gate result, or a missing permission for one step.
  1. Append the blocker to `docs/v21/BLOCKED.md`: item, evidence, attempts, the next alternative you will try, and what the user must decide.
  2. Try alternatives that the existing rules allow: another of the 6 accounts after a passing bootstrap dry-run, offline pinned wheels, smaller shards, a CPU instead of a GPU kernel, a different queue time.
  3. Switch to independent work.
- **Scientific gates still gate.** They block only their dependent branch, never the session.
  - If the Phase R branch is not "codec ≥ 70%", or F0.1 fails, do NOT train FGD. Park it.
  - Then continue with: the remaining Phase R reports, 5d research and DIRECTION_PROPOSAL.md, M1 on train dev, comparators.
- **Independent work queue** (pick the highest-value item not blocked):
  1. the remaining Phase R jobs and reports;
  2. 5d research files;
  3. FGD_DESIGN.md + adapter code + unit tests;
  4. train manifests + HF LFS provenance manifest (amendment-2);
  5. the F0 bundle, prepared but launched only when its gate is open;
  6. M1/B1-0 baselines on train dev;
  7. REPORT_v21 skeleton + figure scripts from sealed results;
  8. paper outline with related work.
- **HARD stops only** (stop that action and park; end the session only if nothing else is left):
  - scoring fresh-test/official-test for selection;
  - any non-SC203 project, file or Kaggle profile, or printing tokens;
  - deleting or rewriting evidence or sealed results;
  - merge, publish, or making resources public;
  - free disk under 50 GB;
  - a root `STOP` file from the user.
- **If truly nothing is runnable:** all 6 accounts are out of quota or blocked AND the CPU/doc queue is empty. Do not end. Poll every ≤ 9 min (with STATE updated) until something unblocks, writing a heartbeat line in PROGRESS each hour.

## 6. Unchanged rules

- Use only the SonicMaster dataset.
- Never select on test data.
- Never rescore sealed results.
- Use no absolute home paths in commits.
- Never stage unrelated dirty files.
- Never delete evidence.
- Separate verified from assumed in every report.

## 7. Final message (Vietnamese, short)
- The RECONCILE summary.
- Phase R final: branch, H1–H4, ViSQOL.
- F0 FGD/DFT pass/fail with numbers.
- G-F1 + Pareto table, if reached.
- T4-hours per account (including new ones).
- Deviations and BLOCKED items.
- Commit hash.
- The next decision for the user.
