# CODEX FOLLOW-UP v20c: paste into the SAME Codex thread that is running v20b

You may have lost context. **Read this whole message first**, then read `docs/v20/HANDOFF_v20.md`, `docs/v20/AUTHORIZATION.md`, `docs/v16/WATCH_STATUS.md` and any WAKE flags. Repo `ntbaoheyhey/sc203-spambase-stability`, branch `research-v5-panel`. Reply to the user in Vietnamese.

## 0. Where we are (verified on GitHub at commit ec4e015a, 2026-11-10 08:34Z)
- **v20a done:** C* is 1400/1400 sealed and the audit passed. Do not rescore it.
- **v20b Phase A (S2-lite) is stopped.** The synthetic tests passed. 138 fidelity-budget cells and 27 Table-3 cells reproduce exactly, but 9 FAD cells differ by 8.1e-8 to 9.0e-8 against a 1e-9 tolerance. No B1 or C* number has been read.
- **v20b Phase B is running:**
  - G1 (10 dev-1 sources) on Kaggle CPU;
  - codec CPU jobs computing D(E(C)) for 200 baseline + 48 train sources;
  - two GPU shards generating V/S for the remaining 966 clips;
  - watcher PID 94995, status-only.
- **Already done:** pilot 70/70 at 7.83 s/clip, calibration 50/50.
- **Budget so far:** 9.5 new T4-h reserved; project ledger 44.99.
- **Running jobs: do not interrupt, resubmit or duplicate any of them.**

## 1. New user authorizations (2026-11-10, written in chat; do not ask again)
1. **The GPU caps are removed.** The 12 T4-h new-GPU cap from v20 C3 and the project ledger gate 58 no longer apply. The only hard limits are each account's real Kaggle weekly quota and this rule: **never start work you would have to abandon halfway.** Keep recording every GPU session in `registry/v20-gpu-ledger.jsonl`, together with the running total.
2. **Six Kaggle accounts are allowed:** `aajayagh`, `lquangnhtt`, `sirvesta128`, `mnhcutephoomaique`, `vientaifjs`, `tietietie`. The last four are already registered in `~/.config/sc203/kaggle-profiles.json` and documented in `docs/v16/KAGGLE_ACCOUNTS_20261110.md`.
   - Select each by explicit profile name through `src/sonic_panel/kaggle_accounts.py`, and verify its identity.
   - Never print tokens. Never use any other Kaggle credential on the Mac.
   - Before running a job on a new account, create and verify that account's private asset mapping, with the same pinned assets and hashes as `aajayagh`.
3. **S2-lite FAD tolerance.** For the 9 FAD cells only, the reproduction tolerance becomes absolute ≤ 1e-6. These are documented deterministic sqrtm/covariance numerics, and FAD is not one of the 7 criteria. All other tolerances are unchanged.
4. **Causal ablation study (§3) is approved.** It runs before M1 gate G2.

Write all four into `docs/v20/AUTHORIZATION.md` as an addendum, cite the user's chat approval on 2026-11-10 at 08:40Z, and commit **before** doing anything else.

## 2. Step 1: finish S2-lite (Mac CPU, cheap)
1. Commit the FAD-tolerance amendment **before** reading any B1 number.
2. Re-check the baseline reproduction under the amended tolerance. It must pass, and all other cells must stay exact.
3. Run S2-lite **once** on B1-0 and B1-C, and write the **confirmatory** fixed-B1 verdict:
   - the 7 criteria for All, Single/Double/Triple and every type;
   - source-bootstrap CI (1000 resamples, seed 20261108) and Holm;
   - B1 vs residual λ=1 and the 0.5 blend;
   - the RMS note.
4. Then run C* through the same code (label EXPLORATORY; validation-absent stratum shown separately).
5. Update `B1_TEST_REPORT.md` and `FIDELITY_BUDGET.md` from result files only.
6. If it fails for an operational reason before any group is computed, one diagnosed fix is allowed. After that, stop.

## 3. Step 2: why does Mel-SSIM drop after SonicMaster? Causal ablation on Kaggle
The design is fully contained in this section and §8 (the user's team agreed; that design file is not in the repo). So far the cause is only *observed*. This study must give interventional evidence. Copy §8's references into `docs/v20/CAUSAL_ABLATION.md` and cite them where they motivate a step.

**Data:** 40 sources from the **48 train dev sources** (official train split). Select them with seed 20261110, stratified by type, and commit the manifest. Never use official-test audio here, except the D(E(C)) jobs already running on the 200 baseline sources, which stay descriptive.

**Fixed pipeline:** same as run1400 (commit ab32b2d, seed 0, Euler 10, guidance 1, fp32, `vae_mode=mode`), and the same evaluator and pinned Kaggle environment.

### 3a. Intervention chain
Each step adds exactly one component. Compute every metric against clean C on the common support.

| Code | Signal | Component added |
|---|---|---|
| R0 | C | reference |
| R1 | C after length cut to 1,320,960 frames + PCM16 export | framing/export |
| R2 | D(E(C)) | codec (reuse the running job's output) |
| R3 | SonicMaster(C, empty prompt), seeds 0/1/2 | generation |
| R4 | SonicMaster(C, the prompt of each of the 7 variants) | correcting a defect that is not there |
| R5 | X | degradation |
| R6 | V = D(E(X)) | codec on X |
| R7 | S = SonicMaster(X, correct prompt) | full pipeline |

Also run these side interventions:
- **R3 with 25 Euler steps** (seed 0).
- **Float vs PCM16-clamped** export for R3 and R7.
- **Lag-corrected Mel-SSIM** for every row: best integer lag within ±2,048 samples, shared across L/R. The original metric stays official; the lag-corrected value is extra.
- **Latent test:** save the generated latent ẑ (before decoding) for R3 and R7. Report, per sample:
  - ‖ẑ − E(C)‖ vs ‖E(X) − E(C)‖ (L2 and cosine);
  - Mel-SSIM of D(ẑ) vs C, compared with D(E(C)) vs C.

  If ẑ is close to E(C) but the output is still poor, the decoder is to blame. If ẑ is far from E(C), generation is to blame.

### 3b. Hypotheses (locked now; Δ = Mel-SSIM difference with a 95% source-bootstrap CI, 1000 resamples; Holm across H1–H4)
- **H1 (codec ceiling):** SSIM(R2) ≤ SSIM(R5) − 0.10, with the CI excluding 0.
- **H2 (generation adds loss):** SSIM(R3) ≤ SSIM(R2) − 0.02, with the CI below 0.
- **H3 (timing):** lag correction raises SSIM by ≥ 0.02.
- **H4 (over-correction):** SSIM(R4) ≤ SSIM(R3) − 0.02.

**Decision tree (locked):**
- If the codec share (R0→R2) is ≥ 70% of the R0→R3 loss: the bottleneck is the codec, and M1/B2 stay the main direction.
- If the generation share (R2→R3) is ≥ 50%: the bottleneck is sampling. Propose SDEdit-style initialization from a partially noised E(X) as the next method (design only), and report this to the user before G2.
- If timing explains most of the drop: report that part of the "SSIM loss" is a metric artifact, and re-state the earlier conclusions.

**Stop / extend rules:**
- If R6 on these sources deviates from the run1400 pattern by more than 0.05, fix the measurement first.
- If any of H1–H4 lands within ±0.01 of its threshold, extend **once** to about 100 train sources.

### 3c. Metric validity (CPU, runs in parallel)
1. **ViSQOL** (audio mode, the 48 kHz model on resampled input, version pinned). Compute it for R0–R7. Report the Spearman rank correlation between Mel-SSIM and each of ViSQOL, LSD, MR-STFT and PQ across all rows and samples, and per row pair.
2. **Controlled sensitivity on 40 clean C:** time shifts of 1, 5 and 20 ms; gain changes of ±1 and ±3 dB; MP3 and AAC at 128 kbps; ±1 dB shelving EQ; white noise at 40 dB SNR. Report how much each metric moves. A metric that heavily penalises changes that are close to inaudible is a warning sign.
3. Write `docs/v20/METRIC_VALIDITY.md`.

### 3d. Codec-ceiling comparison (analysis only; nothing is plugged into SonicMaster)
- Round-trip the 40 clean sources through DAC 44 kHz, Encodec, the Stable Audio Open VAE (= R2), and GenAE or SAME-L **only if public weights exist** (check, and record if they don't).
- Report every metric. This answers "if SonicMaster used a better codec, how high could the ceiling go".
- **M/S robustness:** round-trip the same 40 clean sources through the Stable Audio Open VAE in L/R form vs encoded as mid/side (then converted back), and report the metric difference. GenAE (arXiv 2602.15749) reports this VAE's mel L1 rising from 0.686 to 0.751 for M/S, which may matter for the stereo degradation type. This is descriptive only.
- Literature anchor: in the Stable Audio Open paper (arXiv 2407.14358, Table 4, instrumental music), SI-SDR is 6.28 dB for its VAE vs 11.30 dB for DAC.

**GPU estimate** at 7.83 s/clip: R3 ×3 seeds + R4 ×7 + R3 at 25 steps + R7 reruns that save latents ≈ 40 × 18 ≈ 720 clips ≈ 1.6 T4-h. Spread it over the accounts.

**Deliverable:** `docs/v20/CAUSAL_ABLATION.md`, containing:
- the R0–R7 table, with and without lag correction;
- the latent test;
- H1–H4 verdicts;
- the decision-tree branch, with each component's share and CI;
- metric validity;
- the codec comparison;
- a figure of the chain.

## 4. Step 3: M1 (continue v20b as written, with one change)
Let G1 and generation finish. **G2 must wait until §3's decision tree is written.**
- If the branch says codec: run G2/G3 as planned.
- Otherwise, report and wait for the user before G2.

Fresh test scoring (G4) is still **not** authorized.

## 5. Keep-alive and memory (Codex forgets: follow this strictly)
- **Watcher.** Keep the status-only watcher alive (restart only if dead). It must never launch, resubmit or kill anything.
- **Polling.** Check every ≤ 9 minutes; do not end the turn while jobs are running.
- **Handoff and progress.** Every ≤ 60 minutes:
  - update `docs/v20/HANDOFF_v20.md` with the state, the next step and the exact running kernel IDs/PIDs;
  - commit and push.

  The handoff must also restate §1 (authorizations) and the §3 decision tree, so a new chat can continue.
- **Before the chat ends:** write the handoff and print this resume line:
  > Resume SC203 v20c. Read docs/v20/HANDOFF_v20.md, docs/v20/AUTHORIZATION.md (incl. v20c addendum), docs/v16/WATCH_STATUS.md and WAKE flags; continue msr-rescope v20c steps in order: S2-lite → causal ablation → M1 G2 only per decision tree. No GPU cap except real account quota; 6 accounts allowed. Never duplicate running kernels or rescore existing results.
- **Lean documentation:** one prereg per experiment, one registry line per run, one report, with operational events logged in `OPERATIONAL_DEVIATIONS.md`.

## 6. Unchanged rules
- No official-test sample is ever used to choose, tune or route anything.
- Never repeat a metric request that already has a result; no imputation; never drop samples.
- No second controller while a lock is held.
- PR #4 stays private, draft and open; no merge, publish or outside message.
- Every commit holds the shared git lock; no absolute `<absolute-home-path>` paths.
- No model training.

## 7. Final message when §2–§4 are done (Vietnamese, short)
1. The fixed-B1 verdict (7 criteria, key CIs).
2. The C* exploratory result.
3. The causal-ablation answer: which component causes the Mel-SSIM drop, with its share and CI, the latent test, and the decision-tree branch.
4. The metric-validity verdict on Mel-SSIM.
5. The codec ceilings.
6. The G1/G2 status.
7. GPU used per account, and the total.
8. Deviations.

## 8. Literature this follow-up relies on (verified title/authors/abstract by the reviewer; read the full text before citing any claim in the paper)
- **Stable Audio Open** (Evans et al., 2024, arXiv 2407.14358). SonicMaster's VAE: 64 channels, 21.5 Hz latent. Table 4 (instrumental Song Describer), SI-SDR / mel distance: SAO 6.28 dB / 0.77, Stable Audio 2.0 7.65 / 0.72, DAC 11.30 / 0.53. Lower latent rate reconstructs worse. This anchors H1 and §3d.
- **GenAE** (Casebeer, Zhu, Wang, Bryan, Adobe, arXiv 2602.15749, 02/2026). Beats SAO on all metrics at a lower latent rate. SAO mel L1 is 0.686 in L/R and 0.751 in M/S. This anchors the M/S check.
- **End-to-End Historical Music Restoration in Latent Space** (Cho, Koo, Mitsufuji, ..., Moliner, arXiv 2610.00607, 2026). Picks the SAME-L codec for its reconstruction quality; the codec limits fidelity; hallucinations are noted. This is independent support for the codec-bottleneck question.
- **Audio Editing with Non-Rigid Text Prompts** (Paissan et al., arXiv 2310.12858). Edit strength trades off against input fidelity through the interpolation and timestep parameters. This motivates the SDEdit-style branch of the decision tree (design only).
- **What You Hear Is What You See** (Namgyal et al., arXiv 2305.11582, preprint). Image-quality metrics on spectrograms show "promising" correlation with music ratings. This is thin evidence: no validation of Mel-SSIM for restoration was found, which is why §3c exists.
- **ViSQOLAudio** (Sloan, Harte et al., Google Research). A full-reference audio metric validated against listening scores for low-bitrate codecs. This is the §3c reference metric.
- **M1-related precedents, for the novelty notes:** ITO-Master (Koo et al., arXiv 2506.16889), ST-ITO (arXiv 2410.21233), DeepAFx-ST (arXiv 2207.08759), LLM2Fx-Tools (arXiv 2512.01559), LOUDAR (arXiv 2608.01972), Black-box DRC inversion (Sun, Fourer, Maaref, arXiv 2607.19645), dasp-pytorch.
- **Known from this repo:** Mel-SSIM is nearly level-insensitive. The EQ oracle scored 0.9999 at SNR 13 dB with a −3.7 dB level error (`docs/v16/C_ORACLE_FIDELITY_DIAGNOSTIC.md`). The compression attribute `dynamic_range_std` is level-sensitive (`docs/v16/RMS_LEVEL_NOTE_v19.md`).
