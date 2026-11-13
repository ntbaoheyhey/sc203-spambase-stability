# CODEX PROMPT v24 — SonicMaster error taxonomy (run until DONE; paste this same text to resume)

Written 2026-11-13 by Claude (project director/reviewer). You (Codex) execute. This prompt is complete and self-contained. If your session is cut, the user pastes THIS SAME TEXT again; you resume from `docs/v24/STATE.md` without redoing finished work. Do not ask for a new prompt; do not wait for chat instructions except where a HUMAN FIELD says so.

Language: write docs/reports for the team in Vietnamese (figure/table labels may be English). Chat updates to the user: short Vietnamese, verified vs assumed separated, never claim something ran if it did not.

---

## 0. Why the direction changed (read once, then act)

1. Reproduction is done: the team's full 7,000-sample official-test run matches SonicMaster Table 3 (FAD 0.0726, KL 0.893, Mel-SSIM 0.609, PQ 7.705).
2. Phase R (100 official-train sources) showed the Oobleck VAE codec causes 97.87% [97.20, 98.46] of the Mel-SSIM drop; clean-through-VAE ViSQOL 4.73 → 4.03; S ViSQOL 3.85 ≈ X 3.82. Source: `docs/v22/PHASE_R_FINAL.md`.
3. The SonicMaster camera-ready (arXiv 2508.03448v5, Appendix A.10) states: "The current bottleneck of the model seems to be the audio latent space, manifesting as occasional artifacts in the music, especially robotic voice, or slight loses of intelligibility in music with rich content. Further experiments are required to verify this." The discussion adds "robotic vocals or muted instruments, especially in certain genres". The team independently heard robotic/autotune vocals, reverb, cracking, buzz.
4. Mentor (Minh Quân) asked for 1–1.5 weeks of data observation: find 2 MORE common error types besides robotic/autotune voice (non-vocal samples allowed) → 3 error groups; random 150–200 samples balanced by input degradation and vocal/no-vocal; a sheet with input error vs output error (pre-existing vs model-introduced); the 4 metrics per error group; compare SonicMaster vs VAE-only.
5. v20–v23 spent 2+ days on FGD/DFT infrastructure (seals, intents, owner certificates, contract tests) and produced no quality number; the F0 adapter (182,099 params, 77 CPU steps) is too small to be conclusive. **That style of work is now forbidden (section 3).**

**The single goal of v24:** deliver an error-taxonomy study with cause attribution (input / codec / generator), per-group metrics, validated automatic detectors, and a Vietnamese report for the mentor. FGD/DFT is FROZEN (only collect jobs already running).

---

## 1. Fixed facts (do not re-derive)

- Repo `github.com/ntbaoheyhey/sc203-spambase-stability`, branch `research-v5-panel`. Mac worktree: `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`. The folder `~/sc203-spambase-stability` is OBSOLETE (old clone). NEVER touch `~/Documents/ChatGPT/zaic` or any non-SC203 project.
- Last commit before v24: `6463f72` "v23 save handoff and pause at user request" (2026-11-12 16:01Z). Root `STOP` contains `PAUSED_BY_USER` from 2026-11-12T16:00:41Z.
- Notation: C clean, X degraded input, V = VAE(X) ("VAE-only"), Cv = VAE(C), S = SonicMaster output.
- Model: HF `amaai-lab/SonicMaster`; VAE = Stable Audio Open Oobleck; reference inference = Euler 10 steps, seed 0, guidance 1, FP32, `vae_mode=mode`.
- Dataset: HF `amaai-lab/SonicMasterDataset` (pinned revision `04cc0dd5` used for train data). Official test = 1,000 sources × 7 variants = 7,000 samples. 19 degradation types in 5 groups: EQ (clarity, boom, airy, bright, dark, mud, warm, vocal, mic, xband), Dynamics (comp, punch), Reverb (small, big, mix, real), Amplitude (clip, volume), Stereo. Each source has 4 single, 2 double, 1 triple variant.
- The whole official test set is already "seen" (baseline run). Use it ONLY for description. Anything that will choose a future method must be replicated on official-train cohorts (section 6, WP7).
- Existing train cohorts with X/V/S/Cv already scored: fgd-dev 64 sources × 7 (`outputs/v16_20261108T162135Z/v21/baseline-final-v1/`), Phase R 100 sources (`outputs/v16_20261108T162135Z/v22/phase-r-combined-v1/`). Reuse; do not regenerate.
- Kaggle profiles file: `~/.config/sc203/kaggle-profiles.json`. Allowed SC203 accounts ONLY: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710. Other Kaggle accounts on this Mac belong to other projects: never use. Never print, commit or paste tokens.
- Existing verified Kaggle assets (reuse, do not rebuild): offline pinned wheels (sirvesta128 offline bootstrap), private full model dataset on lquangnhtt, pinned metric runtime (Mel-SSIM, KL, PQ/Audiobox, CLAP/FAD, ViSQOL build). Find their refs in `docs/v21/`, `docs/v22/`, `docs/v23/` and `outputs/v16_20261108T162135Z/v20b/`.
- GPU logged since v20b: 21.80 T4-hours. No project GPU cap; only real Kaggle quotas. Read real quota before each GPU job.

---

## 2. Session-start protocol (EVERY session, in this order, before anything else)

**S1. Pause marker.** If root `STOP` contains exactly the 2026-11-12T16:00:41Z `PAUSED_BY_USER` pause, this prompt IS the user's explicit resume instruction: move `STOP` and `watch/STOP_WATCHER` (if present) to `docs/v24/archived_pause_20261112/` once, commit. Any OTHER/newer `STOP` file = hard stop: report and end.

**S2. Mac disk audit (user rule: mandatory at the start of every session; the Mac runs 4 projects).**
1. `df -h /` → record free GB. Hard floor 50 GB free; keep total SC203 local downloads < 60 GB.
2. Measure SC203 locations only: the worktree (split: `.git`, `outputs/`, untracked files), `~/sc203-spambase-stability` (obsolete), SC203 files in `~/Downloads` (e.g. `run1400_handoff*`, `*sc203*`, Kaggle output zips of SC203 kernels), SC203 scratch/cache dirs you created (`.qa/`, `/tmp/sc203*`, `~/.cache/sc203*`), HF cache entries ONLY for `amaai-lab/*` repos. Shared caches (pip, general HF models like flan-t5/stable-audio, conda) count as shared: do NOT delete.
3. Classify each item in `docs/v24/DISK_AUDIT.md` (append a dated section per session): KEEP (code, docs, small results, metadata of running jobs, anything not yet backed up), BACKUP-THEN-DELETE (audio/WAV/FLAC/MP3, model weight copies, downloaded Kaggle outputs, obsolete clone, old listening kits), NEVER (non-SC203, tokens, `~/.kaggle`, `~/.config/sc203`).
4. Delete a BACKUP-THEN-DELETE item only when a copy exists elsewhere (GitHub pushed commit, private Kaggle dataset/kernel output, or the team Drive backup used in earlier cleanup prompts) AND you verified size + SHA256 (or the remote file list + hash) of the copy. Log path, bytes, backup location, hash, time. User pre-approved this (HUMAN FIELD F3). Never delete the only copy of evidence.
5. Optional, safe: `git sparse-checkout` to stop materialising old bulky `outputs/` subtrees locally ONLY if those paths are committed AND pushed (branch not ahead of origin) and you do not need them this session. This changes nothing on GitHub. Record the exact patterns.
6. If free space < 50 GB after cleanup: hard stop and tell the user.

**S3. State.** Read `docs/v24/STATE.md` (create on first run). Then build/refresh the D-0 table in `docs/v24/RECONCILE.md`: every WP in section 6 marked DONE / IN PROGRESS / NOT STARTED with evidence path. Never redo a DONE item. `git pull --ff-only` first; preserve unrelated dirty files.

**S4.** Re-read `docs/v24/STATE.md` after any context compaction, after any gap > 15 minutes, and before any GPU spend. Never use a number from memory; read it from a file.

---

## 3. Lean working rules (these REPLACE the v20–v23 ceremony)

1. **One manifest per Kaggle job**: `outputs/v24/jobs/<job_name>/manifest.json` = {account, kernel ref, code commit, input list + SHA256, output list + SHA256, start/end UTC, GPU/CPU hours, status}. That is the whole provenance. No per-request seals, intents, owner certificates, contract-test suites for report assembly, or "binding" documents.
2. **Results** = CSV/JSON in `outputs/v24/` + a human-readable Markdown. Commit small files (< 5 MB each). Large files (audio, embeddings > 5 MB) live in private Kaggle datasets/kernel outputs; record their ref + hash.
3. A job that fails: read the log, fix the concrete cause, rerun (max 3 attempts per job, each with a one-line cause in the manifest). Rerunning a deterministic computation after a failure is allowed and is NOT a scientific violation.
4. Tests: a few unit tests for new numeric code (e.g. detector features on synthetic signals) are good; do not build test suites for bookkeeping.
5. Every work package ends with a NUMBER or an ARTIFACT a human can use. If after 90 minutes of a WP you have no number/artifact and no running job, stop, write why in `docs/v24/BLOCKED.md`, move to the next WP.
6. Never idle while there is independent work; but do not invent side projects outside section 6.
7. Commit + push after each WP step that produces something (small commits). Update `docs/v24/STATE.md` (≤ 40 lines: current WP, next action, running jobs with refs, last numbers) after every step.
8. **You may NOT switch the main direction** (this replaces the 2026-11-11 pre-approval). If evidence suggests a different direction, write `docs/v24/DIRECTION_NOTE.md` and continue the current plan.

### Hard stops (end the session and report)
- Any new STOP file; free disk < 50 GB after cleanup; request to use a non-SC203 account/project; anything that would publish data/results, make a dataset public, merge a PR, or send messages outside the repo; deleting evidence that has no verified backup.

### Forbidden in v24
- New FGD/DFT/F0/F1 jobs, recoveries or infrastructure (FROZEN). Collecting outputs of jobs already submitted is allowed (WP1).
- Choosing or tuning any restoration method on official-test numbers.
- Printing or committing tokens.

---

## 4. HUMAN FIELDS (fill or leave blank; blank → use the stated fallback, never wait)

- **F1 — location of the team's run7000 audio (X, V, S WAVs/FLACs):** `__________`
  Fallback: search GitHub repo, `~/Downloads`, and Kaggle kernels/datasets of aajayagh (Thảo Anh) whose names contain `7000`, `run7000`, `sonicmaster`, `infer`; read-only. If not found or not accessible within 60 minutes, regenerate V and S yourself for ONLY the 192 sampled items (WP3) with the reference FP32 pipeline. Record which path was used.
- **F2 — listener IDs (team members who will listen):** `__________` Fallback: `R1, R2, R3`.
- **F3 — permission to delete backed-up SC203 files on the Mac at session start:** `YES` (user, 2026-11-12: "phải thật sự cân nhắc cái nào đáng giữ trên máy không thì xoá; yêu cầu đầu mỗi phiên đều phải như vậy").
- **F4 — where finished listening sheets will be dropped:** `__________` Fallback: `~/Documents/ChatGPT/sc203/labels_v24/` (create it). Accept `rater_<ID>.csv` files or an exported Google Sheet CSV.

---

## 5. Definitions used by every WP

**Error codebook (initial; listeners may add codes via E0 notes):**
| Code | Error | Listening cue |
|---|---|---|
| E1 | Robotic / autotune / metallic voice | flattened pitch micro-variation, odd formants, metallic timbre |
| E2 | Transient smearing / muted instruments | drums, plucks lose attack; instruments sink |
| E3 | Loss of detail in dense mixes | muddy/blurred layers, lost intelligibility |
| E4 | Residual or added reverb/echo | room tail, echo |
| E5 | Crackle / buzz / distortion / clicks | rasp, cracking, clipping-like distortion |
| E6 | Wrong tonal balance (over/under-correction) | too bright/dark/boomy vs clean |
| E7 | Stereo image change | narrower/shifted image |
| E8 | Level/dynamics anomaly | pumping, over-compression, level jumps |
| E0 | Other (free text) | |

**Attribution rule (computed, not asked):** for each code present in S:
- present in X and not the labelled input degradation → `pre-existing`;
- equals the labelled input degradation still audible in S → `not-fixed`;
- absent in X, present in Cv → `codec`;
- absent in X and Cv, present in V → `codec×degradation`;
- absent in X, Cv, V → `generator`.

**The 4 mentor metrics:** FAD (CLAP, same embedding/reference recipe as the run7000 evaluator), KL×1000, Mel-SSIM, PQ (Audiobox production quality). Plus ViSQOL (pinned build) as perceptual proxy. Use the exact pinned evaluator code that reproduced Table 3; record its commit/hash in each manifest.

---

## 6. Work packages (in order; independent WPs may run in parallel while jobs run)

### WP0 — Start protocol and lean scaffolding  (DONE when: S1–S3 complete, `docs/v24/{STATE,RECONCILE,DISK_AUDIT,BLOCKED}.md` exist and are pushed)

### WP1 — Collect what is already running, then close FGD/DFT for now  (time box: 2 hours of your effort)
- Read the 4 saved jobs in `docs/v21/STATE.md` (cementtttt f0-bound-mount-checks; sirvesta128 fixed-o13, dft-f0-gate, fgd-f0-gate). Poll each once per session; if COMPLETE, download only small result JSON/logs, copy the gate numbers (ΔMel-SSIM vs Cv with CI, ΔViSQOL, F0.2) into `docs/v24/F0_COLLECTED.md` as reported by the job. If ERROR, record the error line; do NOT recover. If still RUNNING, record and move on.
- If the Pareto blend report inputs are all complete, run the EXISTING registered analysis once on Kaggle and write the frontier table (X/S blend points vs M1, B1-0, S, X on fgd-dev) into `docs/v24/PARETO_COLLECTED.md`. If anything is missing, do not build new infrastructure: write what is missing and stop this sub-item.
- DONE when both docs exist (with numbers or with "not available + reason").

### WP2 — Vocal / no-vocal labels for all 1,000 test sources  (DONE when `outputs/v24/vocal_labels.csv` exists)
- On Kaggle (GPU if available, else CPU), run HTDemucs (`demucs` pinned version, model `htdemucs`) on each clean C (one per source; 1,000 runs). Features: vocal-stem RMS relative to mixture RMS (dB), fraction of 100-ms frames where vocal stem is within 20 dB of mixture.
- Lock the rule BEFORE looking at listening data: `vocal = (rel_dB ≥ −15) AND (active_frac ≥ 0.30)`; `no_vocal = (rel_dB ≤ −30) OR (active_frac ≤ 0.05)`; else `ambiguous` (excluded from sampling). Write the rule + distribution histogram in `docs/v24/VOCAL_LABELS.md`. Spot-check: list 10 random vocal and 10 random no-vocal source IDs for humans to verify quickly.

### WP3 — Sample 192 items, gather the five versions  (DONE when `outputs/v24/sample_192.csv` committed and all 5 versions exist with hashes)
- Cells: input degradation group ∈ {EQ-single, Dynamics-single, Reverb-single, Amplitude-single (clip/volume), Stereo-single, Multi (double/triple)} × {vocal, no_vocal} = 12 cells × 16 = 192. One variant per source max. Seed `20261113`. If a cell has < 16 eligible items, fill from the same degradation group's other vocal class first, then from Multi; record the shortfall.
- Add 16 hidden repeat items (8 vocal, 8 no-vocal, randomly chosen from the 192) for intra-rater agreement.
- Commit `sample_192.csv` (sample_id, source_id, variant, degradation types, prompt, vocal class, cell) BEFORE anyone listens.
- Versions: C, X from the dataset (pinned revision); V and S from run7000 (F1) or regenerated; Cv = VAE(C) generated on Kaggle (encode→decode, FP32, `vae_mode=mode`).
- **FP16 check:** if the run7000 outputs used the optimized pipeline (VAE FP16 / AMP), regenerate S and V in reference FP32 for the 192 items and compute per-item Mel-SSIM and ViSQOL between FP16 and FP32 outputs. Write `docs/v24/FP16_CHECK.md`. Use FP32 versions for listening if any item differs by ViSQOL > 0.1 or Mel-SSIM < 0.98; otherwise either is fine (state which).
- Log GPU hours per account in `docs/v24/LEDGER.md`.

### WP4 — Listening kit and sheet  (DONE when the kit is delivered to the team privately and the template sheet is committed)
- For each item: loudness-normalise all 5 versions with the SAME rule (pyloudnorm, integrated −23 LUFS per version, peak-limit to −1 dBTP only if needed, log the gain), export MP3 192 kbps (stereo, 44.1 kHz) plus a mel-spectrogram PNG per version.
- Blind presentation: C shown as "REF (clean)"; X, V, Cv, S shown as A/B/C/D in a per-item random order (seed 20261113); the key file `outputs/v24/blind_key.csv` is NOT included in the kit.
- One static HTML page per item (players, spectrograms; show the prompt and the labelled input degradation at the top, because the mentor wants input error vs output error), plus an index page. Build on Kaggle; deliver as a PRIVATE Kaggle dataset shared only to allowed SC203 accounts, or upload to the team Drive folder used previously. Never public. Write the access instructions in Vietnamese in `docs/v24/LISTENING_KIT.md`.
- Sheet template `outputs/v24/labels_template.csv`: one row per (item, rater): `sample_id, rater, E1_S..E8_S (0–3 severity), E1_A..E8_A, E1_B..E8_B, E1_C..E8_C, E1_D..E8_D (0/1 presence in each blind version), E0_note, worst_time_s, confidence (1–3), comments`. Each item gets 2 raters: assign raters round-robin so each rater has ≈ 2×208/3 items (balanced over cells). Write the assignment to `outputs/v24/rater_assignment.csv`.
- Write a 1-page Vietnamese listening guide: headphones, calibration session on the first 10 items together, definitions of E1–E8 with one example item each (choose candidates using WP5 detectors once available; until then pick from the paper's demo page descriptions, not from labels).

### WP5 — Objective analysis while humans listen  (DONE when `outputs/v24/metrics_192.csv` and `outputs/v24/detectors_192.csv` exist)
- For each of the 192 items compute for X, V, Cv, S: Mel-SSIM, KL×1000, PQ, ViSQOL (vs C), CLAP embeddings (for FAD), plus the 19-attribute errors from the pinned evaluator.
- Candidate detector features (S compared to C; also computed for V and Cv):
  - E1: on HTDemucs vocal stems, F0 via pYIN (librosa) or torchcrepe; ratio of F0 micro-variation (std of detrended cents over 100-ms windows) S/C; voiced-frame harmonic-to-noise ratio difference; harmonic spectral flatness difference.
  - E2: onset-strength peak ratio and mean attack time (10–90% envelope rise) on the drum stem; transient energy ratio.
  - E3: per-band (e.g. 8 ERB-spaced bands above 2 kHz) envelope correlation with C; spectral rolloff difference.
  - E4: late-to-early energy ratio (C50-style from envelope decay), SonicMaster reverb attribute error.
  - E5: high-band spectral flatness in low-energy frames; click count (high-pass derivative peaks); crest factor change.
  - E6: tonal-balance difference in 1/3-octave bands vs C. E7: side/mid energy ratio vs C. E8: short-term loudness std vs C.
- Unit-test each feature on synthetic signals (e.g. pitch-quantised vs natural vibrato sine for E1). Keep code in `src/v24/`.

### WP6 — Analysis after labels arrive  (DONE when `docs/v24/ERROR_TAXONOMY_RESULTS.md` has all tables below)
Wait condition: if F4 has fewer than ≥ 2 raters' complete files, set STATE to `WAITING_FOR_LABELS`, finish WP5/WP7/WP8-skeleton, then end the session with a short Vietnamese message listing exactly what is missing. On the next paste, check again.
1. Un-blind with `blind_key.csv`; compute attribution per (item, code) using section 5 rules; when raters disagree on presence, use the mean severity ≥ 1 rule and keep both.
2. Prevalence per code: overall, by vocal class, by input group, with Wilson 95% CI. Attribution shares per code.
3. Agreement: Cohen's kappa per code between rater pairs; intra-rater agreement on the 16 repeats.
4. **Locked selection of the 3 error groups:** E1 + the two codes among E2–E8 (or a new E0-derived code with ≥ 15 mentions) with highest prevalence that satisfy prevalence ≥ 15% of items AND kappa ≥ 0.40. At least one of the two must have prevalence ≥ 15% within no-vocal items. If fewer than two qualify, relax kappa to 0.30, flag it, and also list the runner-up for the humans to decide.
5. Per error group (items with the error vs without): mean and source-bootstrap 95% CI (2,000 resamples, seed 20261113) of Mel-SSIM, KL, PQ, ViSQOL for X, V, Cv, S; FAD point estimate with a bootstrap interval (state that n ≈ 30–60 makes FAD biased upward). Answer explicitly: which metrics move with each error and which are blind to it; does S differ from V (VAE-only) for this error?
6. Detector validation: for each code with ≥ 15 positives, ROC-AUC of each feature (and a 3-feature logistic regression, grouped 5-fold CV by source) vs human labels. A detector is VALID if AUC ≥ 0.75.

### WP7 — Scale and replicate with valid detectors  (DONE when `docs/v24/PREVALENCE_SCALED.md` exists)
- Apply valid detectors to all 7,000 test items (descriptive prevalence by group/vocal class) and to the official-train cohorts already holding X/V/S/Cv (fgd-dev 64×7, Phase R 100 sources). Report whether the codec attribution (detector fires on Cv as well as S) holds on TRAIN. Train replication is what a future method may rely on.
- If no detector is valid, report that honestly and skip scaling.

### WP8 — Report for the mentor  (DONE when `docs/v24/BAO_CAO_PHAN_LOAI_LOI.md` + PDF exist and are pushed; this is the end condition of v24)
Vietnamese, ≤ 12 pages: (1) question and method; (2) sampling and listening protocol; (3) the 3 error groups with prevalence, attribution (input / codec / generator), kappa; (4) 4 metrics + ViSQOL per group, X/V/Cv/S, and the SonicMaster vs VAE-only comparison; (5) detector validity and scaled prevalence on test and train; (6) link to paper Appendix A.10 (robotic voice, muted instruments, intelligibility) and OpenReview reviewers' points; (7) limitations; (8) 3 candidate method directions implied by the dominant codec/generator error (descriptive, no choice). Include 6–10 example item IDs with timestamps for live demo. Also answer the side items if done: FP16 check, F0/Pareto collected numbers.

### WP9 (only if all above are waiting on humans) — clip metric cross-check
Score ~50 run1400 items on Kaggle CPU and ~50 new run7000 items with the same 19-attribute bundle in both environments, record library versions, explain the clip 0.0014 vs 0.153 vs paper 1.506 discrepancy in `docs/v24/CLIP_CHECK.md`.

---

## 7. End condition and chat messages

- v24 is DONE when WP8 is pushed. Then: update STATE to `DONE_V24`, write a ≤ 15-line Vietnamese summary in chat (numbers + file links), create a draft PR from `research-v5-panel` only if none is open (never merge), and stop. Do not start method work.
- If waiting on humans: STATE `WAITING_FOR_LABELS` (or `WAITING_FOR_F1`), message the user in Vietnamese with the exact missing item, and stop; resume on next paste.
- Chat messages: at most one short message per completed WP. Separate "đã kiểm" and "giả định".

## 8. Self-check before every commit (one line each in your head, not a document)
Is this SC203-only? Is a token anywhere in the diff? Did I choose anything using test numbers? Did I produce a number or artifact? Is STATE.md updated? Is free disk ≥ 50 GB?
