# CODEX PROMPT v21b: onboarding for a NEW Codex account, then resume SC203 v20c and FGD

You are a **new Codex account with no memory** of this project. The previous Codex account ran out of tokens mid-work at about 15:00Z on 2026-11-10. Everything you need is on **this Mac** (local files) and in the private GitHub repo. Read this whole prompt before acting.
- Language: reply to the user in Vietnamese, short.
- Your role: the executor. A reviewer (Claude) sets the direction. The user is Bảo's team (SC203).

## A. What this project is (60-second context)
- **Goal.** Reproduce **SonicMaster** (ICML 2026, arXiv 2508.03448), a text-guided all-in-one music restoration and mastering model, then improve it into an A/A* paper.
- **Model and data.** SonicMaster is a flow-matching DiT working in the latent space of the Stable Audio Open "Oobleck" VAE: 64 channels, about 21.5 Hz. It is evaluated with Mel-SSIM, PQ, KL×1000, FAD, plus attribute errors, on its own dataset of 25,000 sources × 7 degraded variants (23,500 train, 500 validation, 1,000 test).
- **Notation:**
  - X = degraded input
  - C = clean
  - V = D(E(X)) (VAE round trip of X)
  - S = SonicMaster output
  - Cv = D(E(C)) (codec ceiling)
- **History:**
  - The reproduction matches the paper.
  - B1 (VAE-bypass delta transfer) was tested and **FAILED** (S2-lite verdict).
  - A causal study (chain R0–R7) is ~half done, checking whether the Mel-SSIM drop is caused by the VAE codec.
  - Early train evidence: Mel-SSIM X 0.780, V 0.534, S 0.607, Cv 0.644. The codec looks dominant.
  - The next method is **FGD**: an input-conditioned adapter on the frozen VAE decoder (sections 2–4).

## B. Machine and where things are. Verify every path; never guess.
**Machine:** the user's **Mac**. Run everything locally from the Mac. Kaggle jobs are submitted from the Mac. All state, data, envs and credentials are local. Nothing runs from a cloud container.

| Item | Known location (verify) | How to verify |
|---|---|---|
| Repo checkout | `~/sc203-spambase-stability`. The handoff says work in its worktree `.worktrees/research-v5-panel` (branch `research-v5-panel`) | `git -C <path> worktree list`; `git -C <worktree> status -sb`; `git log -1` should show `5be6f8f1` or later after `git pull` |
| Remote | private `github.com/ntbaoheyhey/sc203-spambase-stability`. PR #4 = draft, private, open | `git remote -v`; `gh pr view 4 --json state,isDraft` |
| Pinned Python envs (inside the repo, gitignored `.qa/`) | scoring/analysis: `.qa/v14-device/bin/python`; Kaggle client: `.qa/v15-remote/bin/python`; watcher: `.qa/v16-metrics311/bin/python` | run `--version`; compare with `environment.lock` and `docs/v20/KAGGLE_ENV.md` |
| Commit helper | `python3 .qa/v20c_commit.py '<msg>' <exact paths> --push` (shared publication lock) | file exists |
| Kaggle accounts | `~/.config/sc203/kaggle-profiles.json` (6 profiles) via `src/sonic_panel/kaggle_accounts.py authenticate(account)`. Set `KAGGLE_CONFIG_DIR` to `~/.config/sc203` as the handoff says. Doc: `docs/v16/KAGGLE_ACCOUNTS_20261110.md` | list profile **names only**; never print or commit tokens |
| GPU ledger | `registry/v20-gpu-ledger.jsonl` (22 lines at 15:00Z); runs: `registry/v20-runs.jsonl` | `wc -l` |
| Run outputs | `outputs/v16_20261108T162135Z/` (subfolders `v20b/`, `v20c/`, `watch/`, `v19/`, ...) | ls |
| Freeze / prereg | `FROZEN_SELECTION_v18.json`; `docs/v16/PREREG_v18_CSTAR.md`; `docs/v20/PREREG_M1.md`; `outputs/.../v20c/ablation-manifest.json` | sha256 matches the committed receipts |
| SonicMaster dataset (full, local), revision `04cc0dd51ff748b41373308d9ee152796c840233` | **Unknown to the reviewer.** Gitignored `data/` in the repo, or a Hugging Face cache, or another folder | find it from the code that built `docs/v20/DATA.md` (grep `scripts/v20` and `src/` for the loader / revision), then verify 1,894 metadata file hashes as DATA.md did |
| SonicMaster checkpoint (HF `amaai-lab/SonicMaster`), Oobleck VAE, CLAP, FLAN-T5 | **Unknown.** Gitignored `checkpoints/` or the HF cache | find via the code and the pinned hashes in `docs/v20/KAGGLE_ENV.md` / `docs/v16`; verify sha256; **never redownload if a verified copy exists** |
| Watcher | `tools/v16_watch.py`. Status file `docs/v16/WATCH_STATUS.md`. Stop flag `outputs/v16_20261108T162135Z/watch/STOP_WATCHER`. Last PID 37847 | `ps -p` |
| Keep-awake | external `caffeinate -i -s` PID 68504, owned by another session: **never kill it**. Own watcher runs under `nohup caffeinate -dimsu` | `ps` |
| Other projects on this Mac | e.g. `~/Documents/ChatGPT/zaic` and any non-SC203 Kaggle credentials | **never touch** |

If any "Unknown" item cannot be found and verified by hash, stop and ask the user. **Do not download a substitute.**

## C. Mandatory state check before ANY action (write `docs/v21/ONBOARDING_CHECK.md` and commit it)
1. Set up the repo:
   - `git fetch` and `git pull --ff-only` on `research-v5-panel` in the worktree;
   - report the HEAD;
   - list dirty/untracked files. **Do not** reset, clean or stash them; they may be evidence.
2. Read, in order:
   1. `docs/v20/HANDOFF_v20.md`;
   2. `docs/v20/AUTHORIZATION.md`;
   3. `docs/v20/RESUME_v20.txt`;
   4. `docs/v20/PROGRESS.md` (tail);
   5. `docs/v16/WATCH_STATUS.md`;
   6. `docs/v20/CAUSAL_ABLATION.md`;
   7. `docs/v20/METRIC_VALIDITY.md`;
   8. `docs/v20/DATA.md`;
   9. `docs/v20/KAGGLE_ENV.md`;
   10. `docs/v20/NOVELTY_M1.md`;
   11. `docs/v16/OPERATIONAL_DEVIATIONS.md` (tail).
3. Check for a root `STOP` or `STOP_WATCHER`. If a new one exists, report and stop.
4. Processes:
   - Is watcher 37847 alive? If dead, restart it status-only once, as a recorded deviation.
   - Are there any orphan SonicMaster/scoring processes? Report them; never kill without diagnosis.
5. Kaggle status, read-only, for every kernel in the handoff table. Use `scripts/v20/kaggle_job.py status`/`kaggle_progress.py`. Serialise reads per account.
6. Verify the paths in table B, plus disk free space. If less than 30 GB is free, report before generating latents.
7. Commit `ONBOARDING_CHECK.md` (no absolute home paths). Then continue to section 0 without waiting, unless a stop condition was hit.

## 0. Authorization

Record this in `docs/v20/AUTHORIZATION.md` as a "v21 addendum" before any job.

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

## 1. Phase R: resume and close the causal study (no duplicate work)

Facts verified by the reviewer on GitHub at 15:00Z:
- `codec-generate-1` (aajayagh, kernel 144161954) is COMPLETE but not collected.
- `ablation-score-2-1..4` (lquangnhtt, kernels 144203362/375/381/392) were RUNNING.
- Kaggle keeps kernel outputs, so **collect them, never resubmit**.

Steps:
1. Check the state. Look for a root `STOP`: if a new one exists, report and stop. Check the watcher (PID 37847 at the last handoff) and restart it status-only only if it is dead, recording that as a deviation. Do not kill the external `caffeinate` PID 68504.
2. `scripts/v20/kaggle_job.py collect-json` the 5 jobs above. If a job ended in ERROR, diagnose it before any metric is affected, allow one recovery, and record it.
3. Follow HANDOFF steps 2–6 exactly:
   - dev-1 codec score: 4 chunks;
   - run1400 descriptive codec score: 4 parts;
   - `pack_ablation_score.py 1`: 4 jobs;
   - audit all 8 ablation jobs;
   - `analyze_ablation.py` once;
   - `report_ablation.py`;
   - `report_codec.py`.

   **Change:** spread independent CPU jobs across all 6 accounts to cut wall time (Kaggle allows a limited number of concurrent sessions per account). Use one immutable committed bundle and one submission per job.
4. Also score the 40-source SAME-L/DAC/EnCodec comparison outputs (`codec-comparison-{1,2}-tempfix`; generated, metric_calls 0) with the same pinned metric runtime. This is descriptive only, train only.
5. Commit the completed reports:
   - `CAUSAL_ABLATION.md`: H1–H4 Holm verdicts and the decision-tree branch;
   - `METRIC_VALIDITY.md`: ViSQOL Spearman and the sensitivity tables;
   - `CODEC_CEILING.md`: train and test tables kept separate.
6. **Required interpretation check.** The reviewer read dev-2 (24 train sources, 168 samples, descriptive):

   | Mel-SSIM | Value |
   |---|---:|
   | X | 0.780 |
   | V | 0.534 |
   | S | 0.607 |
   | Cv = D(E(C)) | 0.644 |

   PQ is 7.78 for Cv against 7.79 for C. Lag is 0.

   State explicitly whether the full 40-source result confirms this. Also answer: **is the Mel-SSIM codec loss also seen in ViSQOL**? Answer that from the ViSQOL rows for R0 vs R2.

Phase R stop rule: if the registered branch is **not** "codec ≥ 70%", stop after step 5 and report. FGD then needs the user's decision.

## 2. Phase F0: FGD feasibility. Runs only if Phase R gives the codec branch.

**Idea:** a StableSR-CFW / PGSR-style adapter on the **frozen** Oobleck decoder:
- A small encoder of X's waveform (or the frozen Oobleck encoder features of X) gives multi-scale features.
- These are injected into each decoder upsampling block through **zero-initialised** convolutions:
  `F_m = F_d + g(prompt) · w · A(F_x, F_d)`.
- `g(prompt)` ∈ [0,1] is a learned gate per degradation family, taken from the prompt text (fixed parsing table, locked before training).
- With w = 0 the output is exactly D(z). Assert this bit-exactly as a unit test.

References to cite in `docs/v21/FGD_DESIGN.md`:
- StableSR: arXiv 2305.07015, CFW.
- PGSR "When Latents Forget Pixels": arXiv 2608.09133.
- LatentFlowSR: arXiv 2604.09188, low-frequency replacement baseline.
- DiTSE: arXiv 2504.09381.
- Stable Audio Open: arXiv 2407.14358.

Before coding, search the literature (≥ 10 queries: arXiv, ISMIR, ICASSP, Interspeech, NeurIPS/ICML 2024–2026) for any **audio** work that conditions a latent decoder on the degraded input. Write `docs/v21/FGD_NOVELTY.md` with links and the exact difference. If an identical prior method exists, report and stop.

**Data:**
- New manifest of official **train** sources, source-disjoint from every recorded cohort and the fresh test. Seed 20261111, stratified over all 19 degradation types.
- Splits:
  - `fgd-train`: about 570 sources × 7;
  - `fgd-dev`: 64 sources × 7 (power: 64 needed for Mel-SSIM);
  - `fgd-select`: 32 sources × 7 for G3-style choices.
- Commit the metadata audit before any audio.

**Steps:**
- **F0.1 oracle check:**
  - Train the adapter using z = E(C) + N(0, σ²), with σ matched to measured ‖ẑ − E(C)‖ from the 720 ablation latents if they are stored (otherwise compute it from 50 train clips), plus input X.
  - Use a short budget (≤ 4 T4-h).
  - Score on `fgd-dev`.
  - **Pass:** Mel-SSIM(D'(z, X)) − Mel-SSIM(Cv) ≥ 0.05 with source-bootstrap 95% CI > 0, and ViSQOL not lower.
  - **Fail:** stop FGD and report. The paper then becomes "analysis + M1".
- **F0.2 sanity checks:**
  - X := C gives Mel-SSIM ≥ 0.90.
  - X := white noise at the same RMS gives Mel-SSIM ≥ Cv − 0.01. The gate and adapter must not hurt when the input is useless.
  - w = 0 is bit-exact.

## 3. Phase F1: train on real SonicMaster latents

1. Generate ẑ with the pinned SonicMaster (10 Euler steps, default) for `fgd-train` + `fgd-dev` + `fgd-select`. **Save the latents** (float16 .npy with SHA256), not only the waveforms. Expect about 7.83 s per clip on a T4; shard across accounts.
2. Train the adapter on (ẑ, X, prompt) → C.
   - Loss: multi-resolution STFT + mel L1 + waveform L1. An optional adversarial term must be locked before training.
   - **Never use X as a target.**
   - Checkpoint at least every 30 min. Resume across 12 h sessions.
   - Log every hyperparameter, seed, step, loss and wall time to `registry/v21-runs.jsonl` (TA requirement: record all numbers and intermediate parameters).
3. **Gate G-F1** on `fgd-dev`, all branches scored in the same pinned Kaggle runtime. Compare FGD vs S:
   - ΔMel-SSIM ≥ +0.03, CI > 0;
   - ViSQOL Δ ≥ 0;
   - PQ Δ ≥ −0.10;
   - KL×1000 Δ ≤ +0.15;
   - FAD not worse by > 10%;
   - per-degradation attribute errors (compression with the RMS column, EQ, stereo, volume) not worse by > 0.05.

   Report all 19 types. Also report the loudness-normalised dynamics metric, as secondary.
4. **Ablations** (same dev, same runtime):
   - no gate;
   - w ∈ {0, 0.5, 1};
   - an adapter trained on E(C) only (F0.1 weights);
   - LatentFlowSR-style low-band replacement of S by X (cutoff chosen on `fgd-select` only);
   - M1 (existing G1 code; run G2 on `fgd-dev` instead of the underpowered dev-1, recorded as an amendment);
   - B1-0.
5. fANOVA over the logged hyperparameter runs. Choices are made on `fgd-select` only.

## 4. Phase F2: freeze, then stop

- Write `docs/v21/PREREG_FGD.md`: the final config, its hash, the primary metric family and Holm correction.
- Commit the freeze.
- **Stop before scoring the 700 fresh-test clips.** The V/S outputs already exist; the FGD decode needs only the latents of those clips. Generate those latents now if needed, but do not score anything.

## 5. Operations

- Keepalive: watcher status-only, manual checks ≤ 9 min apart.
- `docs/v20/PROGRESS.md` (continue it) plus `docs/v21/HANDOFF_v21.md` every ≤ 60 min, committed and pushed. Each must restate section 0 and give one resume line.
- If the user pauses (root `STOP`), stop cleanly and write the handoff.
- If any account reaches quota, move to the next account. Never abandon a running job midway.
- GPU ledger: append every session to `registry/v20-gpu-ledger.jsonl`, with the account.

## 6. Unchanged rules

- Use only the SonicMaster dataset.
- Never select on test data.
- Never rescore sealed results.
- Use no absolute home paths in commits.
- Never stage unrelated dirty files.
- Never delete evidence.
- Separate verified from assumed in every report.

## 7. Final message (Vietnamese, short)

- Phase R verdict: the H1–H4 branch, the ViSQOL answer and the codec ceilings.
- F0 pass/fail with numbers.
- G-F1 table, if reached.
- T4-hours per account.
- Deviations.
- Commit hash.
- The next decision the user must make.
