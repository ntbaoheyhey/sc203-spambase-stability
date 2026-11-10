# CODEX PROMPT v20b (REMAINING): S2-lite on the Mac, then develop M1 on Kaggle up to a frozen method

Paste this **after** v20a (`CODEX_PROMPT_v20a_SMALL_finish_Cstar_428.md`) has finished. v20a already completed the C* pass to 1400/1400 (see `docs/v20/V20A_CSTAR_COMPLETE.md`) and recorded `docs/v20/AUTHORIZATION.md`. Do not redo either.

Paste this file **alone** into Codex. It is self-contained.

- **Repo:** `ntbaoheyhey/sc203-spambase-stability`.
- **Branch:** `research-v5-panel`, starting from the latest commit after v20a. Pull first. If the remote moved, read the new commits before acting.
- **Language:** reply to the user in Vietnamese, short, separating *verified* from *assumed*.
- **Machines:**
  - Phase A runs on the Mac CPU, because it must share the runtime of the existing X/V/S scores.
  - Phase B runs on Kaggle (user rule: from now on, prefer Kaggle).

## User authorization (fill in before pasting; blank = NO)
The user approved all three items in writing on 2026-11-10 05:30Z ("mình duyệt"). Do not ask again.
- [x] **C1** (already used by v20a: C* finished to 1400/1400.)
- [x] **C2** Replace the fragile S2 pipeline with an independent minimal implementation of the locked spec ("S2-lite"), validated as in Phase A2, run once.
- [x] **C3** Use up to **12 T4-hours** of Kaggle GPU on `aajayagh` / `lquangnhtt` (project gate 58; current ledger 35.4955) for SonicMaster V/S generation on the dev set and the fresh test pool (Phase B).

If a box is blank, skip that part, write in the report that it was skipped, and continue with the parts that are allowed.

---

## 0. Verified context
- **Baseline run1400** (200 official-test sources × 7 variants), scored on the Mac canonical CPU: KL×1000 0.887, mel-SSIM 0.611, PQ 7.694. The VAE roundtrip costs −0.232 mel-SSIM (`docs/v16/FIDELITY_BUDGET.md`).
- **Fixed B1-0/B1-C:** scored 1400/1400. S2 failed three times, each time before any group statistic. The third failure was `KeyError: ready_for_B1` at `b1_official_analysis.py:117`, because the stored Step 0 summary lacks that convenience field (`docs/v16/V19_S2_STOP_DIAGNOSIS.md`). All 7 criteria are NA.
- **C\*** (frozen, label EXPLORATORY):
  - Config: `{"alpha": 0.7985620064527081, "clamp_factor": 30, "frequency_width": 5, "time_width": 3, "transfer": "B1-0"}`, SHA256 `d796ac1c…e22fe`.
  - Prereg: `docs/v16/PREREG_v18_CSTAR.md`. Freeze: `FROZEN_SELECTION_v18.json`.
  - Its single pass was completed to **1400/1400** by v20a (`docs/v20/V20A_CSTAR_COMPLETE.md`). No C* criteria analysis exists yet.
- **Descriptive RMS note** (`docs/v16/RMS_LEVEL_NOTE_v19.md`, test-derived):
  - volume group: X RMS 0.0023, S 0.176, B1-0 0.056, C 0.156. The fixed B1 ratio clamp prevents level restoration.
  - the locked compression metric `dynamic_range_std` is level-sensitive.
- **Validation compression guard failed as a real effect** (0.0845 > 0.05). Official validation lacks 7 labels: small, big, mix, real, volume, stereo, clip.
- **Mac vs GPU deviation** on 98 overlap pairs is small (SSIM MAE about 6.6e-5, PQ about 0.016; `OVERLAP_1400_vs_474.md`). Branches are still never mixed across machines.
- **STOP files:** v20a removed the user-stop flags and stopped its watcher cleanly via `STOP_WATCHER`. If `STOP_WATCHER` exists only from v20a's clean stop, remove it with a note before restarting the watcher. If a root `STOP` exists, it is a new stop: respect it and ask.

## 1. Hard rules
1. Never change locked scientific items:
   - the 7 criteria and thresholds;
   - the 23 groups, 1,000 source resamples, seed 20261108, Holm;
   - the approved KL/PQ/lag amendment;
   - C* and its prereg.
2. Never repeat a metric request that already has a result. Never impute, never drop samples.
3. Never use any official-test sample (run1400, cohort 474/329, the 140 confirmation set, or the fresh pool) to choose, tune or route anything.
4. Never start a second controller while one holds a lock. Never kill a process you did not start in this run.
5. One diagnosed restart per distinct operational failure, with an entry in `docs/v16/OPERATIONAL_DEVIATIONS.md` committed first. The same failure twice stops that step.
6. Kaggle:
   - use only `aajayagh` and `lquangnhtt`, mapped by username;
   - never print or commit tokens;
   - never use the Mac's other Kaggle accounts;
   - record every GPU session in `registry/v20-gpu-ledger.jsonl`;
   - stop GPU work at **12 T4-h new** or at ledger **58**, whichever comes first.
7. Repository hygiene:
   - PR #4 stays private, draft and open;
   - no merge, publish, comment or outside message;
   - every commit holds the shared git lock;
   - no absolute `<absolute-home-path>` paths in committed docs.
8. **Keep it lean.** One preregistration page per experiment, one registry line per run, one result report. Do not write a separate document for every operational event; log events in `OPERATIONAL_DEVIATIONS.md`.

## 2. Keepalive (Codex has no self-wake)
1. **Watcher.** Restart `tools/v16_watch.py` under `nohup caffeinate -dimsu`, with a v20 config listing the PIDs you launch:
   - status every 10 minutes;
   - WAKE flags on process exit, a stall longer than 45 minutes, or free disk below 20 GiB;
   - status commit every hour.

   It must never launch scoring, select, freeze, start GPU work or kill processes. For Kaggle runs, the watcher polls kernel status through the API every 10 minutes and writes it to the status file.
2. **Loop.** Do not end the turn early.
   - Read the status and the WAKE flags, then act on whatever is due.
   - If nothing is due, sleep in chunks of at most 9 minutes per shell call.
   - Use waiting time for non-blocking work: code, tests, report templates.
3. **Handoff.** Write `docs/v20/HANDOFF_v20.md` and add a progress line to `docs/v20/PROGRESS.md`. Commit and push at most every 60 minutes.
4. **Before the chat ends:** write the handoff, confirm the watcher is alive, save the resume prompt below to `docs/v20/RESUME_v20.txt` and print it as your last message:
   > Resume SC203 v20b. Read docs/v20/HANDOFF_v20.md, docs/v16/WATCH_STATUS.md and WAKE flags, then continue CODEX_PROMPT_v20b from the first unfinished step. Authorizations C1–C3 are as recorded in docs/v20/AUTHORIZATION.md. Do not duplicate running PIDs or Kaggle kernels; never rescore a sample with an existing result.

5. **First action of the run:** read `docs/v20/AUTHORIZATION.md` (written by v20a; C1–C3 approved). Do not rewrite it.

---

## Phase A: close B1 (Mac CPU)

### A1. C* (already completed by v20a)
1. Read `docs/v20/V20A_CSTAR_COMPLETE.md`. If C* is not 1400/1400 with a passing audit, stop and report: do not finish it here.
2. Do not rescore any C* sample. Its criteria analysis is run by S2-lite in A2 step 5, with the label EXPLORATORY, the validation-absent stratum shown separately, and the RMS note.

### A2. S2-lite (only if C2)
1. Write `docs/v20/S2_LITE_AMENDMENT.md`. It changes only the implementation, never the specification. Restate the locked spec verbatim, with its source documents: groups, metrics, the 7 criteria, the source bootstrap (1000, seed 20261108), Holm family, comparators (X, V, S, blend 0.5, residual λ=1), the target guard definition and normalizers, and the approved amendment. Commit it **before** reading any B1 test number.
2. Implement `scripts/v20/s2_lite.py`.
   - Plain pandas/numpy, ideally ≤ 400 lines.
   - It reads only the stored per-sample canonical scores for all branches. It never re-scores audio.
3. Validate in this order, committing each receipt:
   - **(a) Synthetic fixture.** Planted effects with known answers, including the clustered bootstrap, Holm and every criterion's pass/fail logic.
   - **(b) Exact reproduction of published baseline numbers.** Reproduce `FIDELITY_BUDGET.md` (X/V/S, codec V−X and restoration S−V CIs, same seed and groups) and the run1400 Table 3 baseline means from the same stored scores. Point estimates must match within 1e-9; CIs must match the committed values, or the difference must be explained by a documented RNG-consumption difference. If they cannot be reproduced, stop A2.
4. Run S2-lite **once** on B1-0 and B1-C, and write the **confirmatory** fixed-B1 verdict:
   - the 7 criteria for All, Single/Double/Triple and every type;
   - CIs and Holm;
   - B1 vs residual λ=1 and the 0.5 blend;
   - the RMS note.

   Update `B1_TEST_REPORT.md` and the B1 column of `FIDELITY_BUDGET.md` from result files only.
5. Then run the C* criteria analysis with the same S2-lite code (C* stays EXPLORATORY).

**Phase A deliverable:** `docs/v20/REPORT_PHASE_A.md`. It contains:
- the fixed-B1 confirmatory verdict;
- the C* exploratory result;
- a one-paragraph lesson on the B1 failure modes (ratio clamp vs volume, dynamics vs smoothing).

---

## Phase B: M1 on Kaggle (C3 needed for GPU steps; CPU steps can run regardless)

### B0. Pinned Kaggle environment and calibration
1. Build one Kaggle environment for all Phase B scoring:
   - pinned image, Python, numpy/scipy/librosa/torch versions;
   - the upstream evaluator, CLAP and Audiobox PQ;
   - record everything in `docs/v20/KAGGLE_ENV.md`.
2. **Calibration (CPU):** on 50 run1400 samples, score X/V/S on Kaggle and report the deviation from the Mac scores per metric. This is descriptive only: it is not a gate change and never mixes numbers.
3. **Codec-ceiling check: does the VAE really cap the output?** This step is descriptive and chooses nothing. Use the GPU or CPU on Kaggle, with the same Oobleck checkpoint and `encode.mode()`. Data:
   - the 200 clean run1400 sources;
   - the dev-set clean sources, once B1 exists.

   Steps:
   1. Compute **Cv = D(E(C))**, the clean signal passed through the VAE.
   2. Report mel-SSIM, PQ, KL, LSD and MR-STFT of Cv vs C, next to X, V and S (all on the same support).
   3. Interpret with this rule, fixed before the numbers are seen:
      - if mel-SSIM(Cv, C) <= 0.70, or Cv's PQ is below C's by >= 0.15, the codec is a verified ceiling for any decoder output, including S;
      - if mel-SSIM(Cv, C) >= 0.90, the codec is **not** the main bottleneck, and the S-X gap must come from the restoration model itself. In that case, report it and reconsider M1's motivation before G2.
   4. **Alignment sensitivity:** recompute mel-SSIM(V, X) and mel-SSIM(Cv, C) after the best single integer lag (searched within +/-2,048 samples, shared across L/R). This shows how much of the drop comes from timing rather than spectral loss. Report both values; the original metric stays the official one.

   Write the result to `docs/v20/CODEC_CEILING.md`.

### B1. Data
1. **Fresh test pool.** List the official test sources, and verify the total from the dataset (the expectation of about 1,000 sources is an assumption). Remove every source in run1400 (200), cohort 474/329 and the 140 confirmation set. Draw **100 untouched sources × 7 variants**, stratified by degradation type, with a seed. Commit the manifest with hashes. **Do not render or score anything on it in this run, except V/S generation (step 3).**
2. **Dev set.**
   - First check whether the VRG cohorts (280 samples / 40 sources and 140 / 20) come from the official **train** split and already have X/V/S. If yes and they cover all 19 types, reuse them.
   - Otherwise draw about 48 train sources × 7 variants, stratified across all 19 types (at least 8 sources per type where possible), source-disjoint from everything else.
   - Split by source into dev-1 and dev-2, half each.
   - Commit the manifests.
3. **Generation (only if C3).**
   - Generate V (VAE mode) and S (SonicMaster, the pinned run1400 settings: commit ab32b2d, seed 0, Euler 10, guidance 1, fp32, `vae_mode=mode`) for the dev set (if needed) and the fresh test pool, on Kaggle T4.
   - Shard the work across the two accounts, with checkpoints and SHA256 for every WAV.
   - Measure the real seconds per clip on the first shard and update the GPU estimate. If the projection exceeds 12 T4-h, generate the dev set and as many complete fresh-test sources as fit, then stop generation and report.

### B2. M1 method: project SonicMaster's edit onto a prompt-chosen DSP chain
- **Effect family from the prompt** (fixed table, locked before any dev result):

| Prompt labels | Chain f_θ |
|---|---|
| EQ (airy, boom, bright, clarity, dark, mud, warm, vocal, mic, xband) | 6-band parametric EQ + broadband gain |
| volume | broadband gain (no clamp) |
| comp, punch | compressor/expander + gain |
| stereo | M/S width + gain |
| small, big, mix, real (reverb), clip | **route to S** (non-invertible here) |
| multiple labels | concatenate the invertible blocks in a fixed order; if any non-invertible label is present, route to S |

- **Fit:** optimize θ so that f_θ(V) ≈ S, using a multi-resolution log-magnitude STFT loss, a loudness term and a frame-envelope term. Use Adam with a fixed step budget, on CPU, through `dasp-pytorch`, or simple torch implementations if a block is missing. **Output:** f_θ(X), exported with the same PCM16 path as everything else.
- **Rationale:** V and S share the codec, so codec error largely cancels in the fit. The output keeps X's detail. The gain is not clamped, which fixes the B1 volume failure.
- **Novelty boundary:** the method is close to ITO-Master (arXiv 2506.16889), ST-ITO, DeepAFx-ST and LLM2Fx-Tools. Read ITO-Master and LOUDAR (arXiv 2608.01972) in full and write `docs/v20/NOVELTY_M1.md` before G3.

### B3. Comparators and metrics (all scored in the pinned Kaggle environment)
- **Comparators:** X, V, S, B1-0, B1-C, C*, blend 0.5, residual λ=1, M1, plus oracle-C where true EQ parameters are known (as a ceiling, not a method).
- **Metrics:**
  - the 7 locked criteria and their metrics (KL, mel-SSIM, PQ, MR-STFT, LSD, the 19 target attributes);
  - FAD-CLAP at group level;
  - a **predeclared secondary** level-invariant dynamics metric: the standard deviation of frame RMS in dB, after normalizing each output to the clean integrated loudness;
  - the RMS note.
- **Multi-fidelity:** compute the cheap metrics first (mel-SSIM, LSD, MR-STFT, attributes), and PQ/CLAP only for configurations still alive.

### B4. Gates (locked now; write `docs/v20/PREREG_M1.md` before G2 data are scored)
- **G1, feasibility (10 dev-1 sources).** Fits converge on at least 90% of the invertible samples, and runtime is at most 60 seconds per clip on Kaggle CPU. This gate exists to catch bugs; no efficacy claim is made.
- **G2, efficacy (dev-1).** On the invertible types, all of the following:
  - ΔMel-SSIM(M1 − S) ≥ +0.02 with source-bootstrap CI > 0;
  - PQ not lower than S by more than 0.10;
  - normalized target worsening ≤ 0.05 per supported attribute;
  - M1 beats B1-0 on the volume group's target error.

  **Futility:** the upper CI of ΔMel-SSIM is below 0.02 → stop Phase B and report.
- **G3, freeze (dev-2).** Tune at most 3 knobs (step budget, envelope/loudness loss weights) with successive halving on dev-2. Run fANOVA. Freeze with hashes in `FROZEN_M1_v20.json`.
- **G4, fresh-test scoring: NOT in this run.** Stop and ask.

### B5. Power
Before G2, estimate the per-source paired SD of ΔMel-SSIM and ΔPQ from dev-1's first 10 sources. Report the number of sources needed for 80% power at δ = 0.02 (mel-SSIM) and a 0.10 margin (PQ). If dev-1 is too small for that, say so; do not enlarge it silently.

---

## 3. End condition and final message
Stop when:
- Phase A is complete, or each of its steps is stopped with a diagnosis;
- Phase B has reached G3 (frozen M1), the G2 futility stop, or the GPU cap;
- `docs/v20/REPORT_v20.md` and `ACCEPTANCE_v20.json` are committed and pushed;
- the watcher has stopped cleanly.

**Final Vietnamese message (short):**
1. The fixed-B1 confirmatory verdict, with key numbers and CIs.
2. The C* exploratory result.
3. The Kaggle calibration deviation.
4. The data manifests (dev and fresh test).
5. G1/G2/G3 outcomes, with numbers.
6. M1's novelty boundary.
7. GPU used, with the ledger.
8. Deviations.
9. The question: "Có duyệt chấm M1 đã freeze trên tập test sạch đúng một lần không?"

**Acceptance (`ACCEPTANCE_v20.json`; honest PASS/FAIL/NA, with evidence paths):**
- W1: authorization read from v20a; no stale stop flag ignored or deleted without a note.
- W2: C* not rescored; its criteria analysis comes from S2-lite (EXPLORATORY).
- W3: S2-lite amendment committed before any B1 test number was read; synthetic and baseline-reproduction receipts pass before the official run; one official run.
- W4: fixed-B1 verdict complete on all 7 criteria, or a documented stop.
- W5: one pinned Kaggle environment; calibration reported; no mixing of machines within a table.
- W6: fresh test manifest excludes every previously used test source; nothing scored on it.
- W7: dev set is train-only, source-disjoint, and covers the 19 types (coverage reported).
- W8: M1 prompt-family table and PREREG_M1 committed before G2 scoring.
- W9: GPU ≤ 12 T4-h new and ledger ≤ 58, with every session recorded.
- W10: no official-test data used for any choice.
- W11: watcher and handoffs ≤ 60 minutes apart; lean documentation (rule 8).
- W12: self-grade /10, one line per W1–W11.
