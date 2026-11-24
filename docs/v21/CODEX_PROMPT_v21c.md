# CODEX PROMPT v21c (COMPLETE, SELF-CONTAINED): resume SC203 from where the last session stopped (causal study → FGD)

This is a **new Codex session** with no memory. The previous session was stopped by the user only to change the reasoning level. **Much work is already done: never redo it.** Read this whole prompt first.
- Language: reply to the user in Vietnamese, short.
- Your role: executor and co-researcher. A reviewer (Claude) set the direction.

## D-0. FIRST ACTION: reconcile, then continue only from the unfinished point
1. In the verified worktree (see table B; `docs/v21/ONBOARDING_CHECK.md` names it), run `git pull --ff-only` on `research-v5-panel`.
2. Read these in order:
   1. `docs/v21/STATE.md`;
   2. `docs/v20/AUTHORIZATION.md` (incl. the v20c, v21b, amendment-1 (16:25Z), amendment-2 (17:24Z), 5b, 5c and 5d entries);
   3. `docs/v21/HANDOFF_v21.md`;
   4. the tail of `docs/v20/PROGRESS.md`;
   5. `docs/v21/ONBOARDING_CHECK.md`;
   6. `docs/v21/STOP_REPORT.md`;
   7. `docs/v21/FGD_NOVELTY.md`;
   8. `docs/v21/KAGGLE_SHARING.md`;
   9. any `docs/v21/RESEARCH_*.md`;
   10. `git log --oneline 684033b8..HEAD`.

   Known at 17:36Z (verify, do not trust):
   - watcher restarted (21d63636);
   - 4 dev-1 codec-score jobs submitted (`codec-score-dev-1-4part-1..4`, 9f916efe..198bd607) and being polled;
   - local collector replaced once (0ec755e7).
3. Write `docs/v21/RECONCILE_v21c.md` with a table: **DONE / IN PROGRESS (running job or partial file) / NOT STARTED**. Every row needs evidence: a commit, a file with its hash, or a kernel status. Rows:
   - each Phase R step (collect codec-generate-1; collect ablation-score-2-1..4; dev-1 codec 4 parts; run1400 codec 4 parts; ablation dev-1 4 jobs; audit; analyze; reports);
   - the comparator scoring;
   - the ViSQOL/metric-validity report;
   - the FGD design, novelty and code;
   - the train manifests;
   - the research files;
   - each amendment recorded.
4. **Rules:**
   - Never resubmit a job that is RUNNING, QUEUED or COMPLETE.
   - Never rescore sealed results.
   - Never re-record an amendment already in AUTHORIZATION.md. Only add this prompt's single new entry: "v21c consolidated prompt, user 2026-11-10 17:37Z, no new permissions".
   - Never rewrite a finished doc; extend it.
   - If a partial job or file is ambiguous, inspect it and decide using receipts. Never start a duplicate just in case.
5. Update STATE.md, commit and push, then continue from the first unfinished row. Do not wait for the user.

## A. What this project is (60-second context)
- **Goal.** Reproduce **SonicMaster** (ICML 2026, arXiv 2508.03448), a text-guided all-in-one music restoration and mastering model, then improve it into an A/A* paper.
- **Model and data.** SonicMaster is a flow-matching DiT in the latent space of the Stable Audio Open "Oobleck" VAE (64 channels, about 21.5 Hz). Metrics: Mel-SSIM, PQ, KL×1000, FAD and attribute errors. Its own dataset has 25,000 sources × 7 degraded variants (23,500 train, 500 validation, 1,000 test).
- **Notation:**
  - X = degraded input
  - C = clean
  - V = D(E(X))
  - S = SonicMaster output
  - Cv = D(E(C)) (codec ceiling)
- **History:**
  - The reproduction matches the paper.
  - B1 (VAE-bypass delta transfer) **FAILED** (S2-lite).
  - The causal study R0–R7 is in progress: does the VAE codec cause the Mel-SSIM drop?
  - Train dev-2 evidence (24 sources, 168 samples, descriptive; `outputs/v16_20261108T162135Z/v20b/codec-score-dev-2/collected/codec/result.json`):

    | | X | V | S | Cv |
    |---|---:|---:|---:|---:|
    | Mel-SSIM | 0.780 | 0.534 | 0.607 | 0.644 |

    PQ is 7.78 for Cv against 7.79 for clean. Lag is 0. The codec appears to cap Mel-SSIM, leaving the generator ≤ ~0.04 headroom.
  - Next method: **FGD**, an input-conditioned adapter on the frozen VAE decoder with a prompt-derived gate (precedents: StableSR CFW 2305.07015, PGSR 2608.09133).
  - M1 (DSP-edit transfer) is kept as a cheap baseline.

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

Amendment 16:25Z (already recorded): the full audio (505.6 GB) was never local and is NOT required. Checkpoints and the 1,894 metadata files are already hash-verified (`docs/v21/ONBOARDING_CHECK.md`). Audio provenance follows amendment-2 (section 0).

## C. Onboarding check: ALREADY DONE
`docs/v21/ONBOARDING_CHECK.md` exists. Do not redo it. Instead, do section D-0 below.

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
- **Before any pause in output**, update `STATE.md` with the exact next action, then immediately continue with it.
- **When you are truly DONE:** write the final message (section 7), finalise STATE and HANDOFF, stop the watcher cooperatively via `STOP_WATCHER` (not caffeinate 68504), and push.

## 5d. Independent deep research (mandatory, runs in parallel while jobs wait)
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
   - You may run a cheap train-only pilot of a top-ranked alternative (≤4 T4-h each, on idle accounts, never delaying Phase R/F0) as an extra baseline or competitor, with a committed rationale.
   - **Do not switch the main direction yourself.** If evidence says an alternative dominates FGD, write `docs/v21/DIRECTION_PROPOSAL.md` (evidence, cost, what changes) and continue FGD meanwhile. The switch needs the user.
4. **Citation hygiene:**
   - Every claim must have a link that you actually opened, with the date accessed.
   - Mark each claim *verified (full text)* / *abstract only* / *assumption*.
   - Never invent papers or numbers.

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
