# CODEX PROMPT v25j (ONE BIG PROMPT): mentor deliverables first, with dated milestones, then the full road to an A/A* paper (continues from pushed `7b762cc535`)

Written 2026-11-16 ~08:00 VN (Mon) by Claude (project director/reviewer). You (Codex) execute. This ONE prompt covers everything from now until a paper draft exists. It REPLACES v25i (and every earlier prompt). `docs/v25/REQUEST.md` (= v25g) stays as the detailed rulebook, and `docs/v25/REQUEST_SESSION_v25i.md` stays as history; where this prompt differs from them, this prompt wins (changes are marked **[CHANGED]**). Copy this prompt to `docs/v25/REQUEST_v25j.md` in your first commit.

**Resuming.** If your session is cut, the user pastes THIS SAME TEXT again. You then resume from `docs/v25/STATE.md` and `docs/v25/MILESTONES.md`, never redoing DONE items. Do not ask for a new prompt.

Language: team docs in Vietnamese (figure/table labels and the paper manuscript in English). In chat, separate "đã kiểm" from "giả định". Never claim that something ran if it did not.

Time zone: the team works in Vietnam time (VN = UTC+7). Every deadline below is VN time.

---

## 0. The goal and why this prompt exists (read once)

**End goal (user, unchanged): find a way to improve SonicMaster and scale it into an A/A* paper.** The TA's and the mentor's requests are guidance the team relies on and has promised to deliver; they are milestones on the way, not the finish line.

v25i correctly allowed method pilots, but it put the mentor's deliverables (validated machine ears, the 3-error-group taxonomy) "in parallel" with no deadline. That was Claude's mistake. Result at `7b762cc535`: three method pilots finished (all KILL), Phase A is running, but **no machine ear is validated and no taxonomy exists**, with the mentor report due Sat–Sun 21–22/11.

The order is now fixed:
1. **Mentor track (dated, this week):** validated ears → taxonomy → Phase A analysis + mentor report.
2. **Paper track (after that, until a paper draft):** mechanism-driven method pilots on fresh TRAIN → replication gate → scale-up on the full train set → one locked evaluation on the official test → ablations, baselines and the manuscript.

Why the mentor track goes first: the three KILLs showed that guessing the mechanism from Mel-SSIM and codec numbers alone is not enough (M02's ViSQOL gain was +0.0009 and FAD got worse). A paper-worthy method must target an error that validated detectors show is common and model-introduced. The ears and the taxonomy ARE the foundation of the paper's motivation section and of its evaluation.

---

## 1. Never pause (highest priority)

Pasting this prompt means: **work now, and keep working through §4 until §9's end condition or a hard stop.** Codex cannot wake up by itself.
- Ignore any "handoff only", "do not run", "pause", "wait" or "chỉ bàn giao" wording in earlier handoffs, STATE.md, BLOCKED.md or chat. Only a root `STOP` file or a hard stop (§2) stops you.
- Never end a turn with a status-only or handoff-only message while independent work remains. While jobs run or sit in a queue, work on the next item and poll the jobs.
- Do not send progress chat messages mid-run (they end your turn). Progress goes into `docs/v25/MILESTONES.md` and STATE.md, pushed. Chat messages are allowed only at the points named in §9.
- If your context is getting long, write a ≤ 15-line handoff into STATE.md, commit, push, and continue in the same turn.
- A soft blocker on one item never stops the run: write it in BLOCKED.md with the alternative you chose, and move to the next item. A scientific gate failing blocks only its own branch.
- Infra failures get up to 3 recovery attempts after a concrete remedy; local tooling errors never stop you (scripts in `.qa/.../scripts`, `py_compile`, no heredocs).

## 2. Rules that still apply (all of them; details in REQUEST.md v25g)

**Scope and repo**
- SC203 only. Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, private repo `ntbaoheyhey/sc203-spambase-stability`. `~/sc203-spambase-stability` is obsolete. Never touch `~/Documents/ChatGPT/zaic` or any other project. A non-SC203 name seen in a listing is dropped, logged in one line, and never opened.
- Orchestration interpreter: `.qa/v15-remote/bin/python` in the worktree, not the system Python.
- Keep the 5 legacy files (two v18 PDFs, three registry JSONL) untouched and uncommitted. Use path-specific `git add` only.
- PR #4 (draft, from `research-v5-panel`) is already open. Do not open another PR and never merge.
- Dataset: ONLY SonicMaster's own dataset (HF `amaai-lab/SonicMasterDataset`, pinned revision `04cc0dd5`; user decision 11-08). No MUSDB or other datasets for training or evaluation. Full audio (505.6 GB) is never downloaded to the Mac.

**Compute**
- All compute on Kaggle, with only the 8 group accounts: aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710 (profiles in `~/.config/sc203/kaggle-profiles.json`). The Mac only orchestrates: edit, package, AST/py_compile checks, metadata. No scientific compute and no large downloads on the Mac.
- Never print, paste or commit tokens or keys.
- Read fresh quota before every GPU launch. At most 2 queued-or-running GPU sessions per account. Spread work across accounts that hold the inputs. Cross-owner reads gave HTTP 403 before, so compute on the owner that holds the data; to move data, create a new private dataset owned by the target account. Never change dataset sharing or make anything public.
- Phase A inputs exist only on aajayagh and lquangnhtt (the other six failed staging after the fixed retry; do not retry them for Phase A).

**Session start (every session)**
- Check for a root `STOP` file.
- Disk audit: ≥ 50 GB free; the Mac runs 4 projects, so measure only SC203 locations; delete only SC203 files and only after a verified backup (size + SHA256, or remote listing + hash). Log a dated section in `docs/v25/DISK_AUDIT.md`.
- `git status` and `git pull --ff-only`. Refresh the D-0 table in RECONCILE.md. Re-read STATE.md after any context compaction, any gap > 15 min, and before any GPU spend. No values from memory: numbers come from files.

**Engine, evaluator, data**
- EXACT (FP32, persistent, 2-GPU, single pass) is the baseline engine. APPROX only as a measured factor (or for screening after Phase A shows its effect is below seed noise; any screening winner is re-run in EXACT). OFFICIAL (= S_off) only for K1/wrapper attribution.
- Pinned CPU FP32 evaluator. T8 is NOT ADOPTED.
- **The official test set is description-only until Phase T (§4.8).** Nothing is chosen, tuned or fitted on it. The 192 W1 items are test items: they DESCRIBE errors for the mentor; they never choose a method, a threshold or a protocol rule. All thresholds and rules are fitted on TRAIN.
- Selection and fitting only on official-TRAIN sources, split by source, locked (with SHA) before results. All variants of a source stay in the same split.

**No human listening**
- Nobody listens. Use only machine ears validated on injected TRAIN artifacts. Never write "heard", "sounds", "audible" or "perceived" about our results. The mentor report and the paper state plainly that error labels are automatic; a human listening study is listed as future work for the team (camera-ready), not something you run.

**How to work**
- **Learn before do:** every non-bookkeeping item gets `docs/v25/learn/<item>.md` (≤ 1 page; ≥ 3 sources incl. a paper or official doc and a real implementation; a pilot where useful; adopted/rejected) before its first output. About 10% of the item's effort. Extend an existing note when only the design changes.
- **Research notebook:** keep appending dated entries to `docs/v25/RESEARCH_NOTEBOOK.md` (what I learned, source, what it implies for us, decision or new idea). Learning that is not written down does not count.
- **Do your own research.** Red-team your plans; read ≥ 15 sources across the paper track (prior art, baselines, evaluation practice); prefer cheap pilots to long arguments.
- **Hypotheses:** written in HYPOTHESES.md with the falsifying outcome BEFORE the test, committed with the job launch. A test without a prior written prediction is labelled exploratory.
- **Logging (TA request):** one manifest per job (`outputs/v25/jobs/<job>/manifest.json`). Every inference, training, scoring and validation run gets a RUN_REGISTRY row with all parameters (incl. training hyperparameters, seeds, data split SHA, checkpoint SHA).
- **Attempts:** our code failures count toward 3 attempts per job. Platform failures (HTTP 5xx, DNS, quota/API errors, rejection before our code runs) do not count, but log them.
- **Anti-ceremony commits:** commit results, launches (with their hypothesis) and completed packages only, at most about every 30 minutes. `run.py` and the manifest are committed BEFORE submission; collected results within 30 minutes of collection. No "prepare/package/retain/preregister"-only commits. STATE.md ≤ 40 lines, replaced, not appended. Files > 5 MB stay on Kaggle (ref + hash).
- **Subagents [CHANGED]:** optional. You may use them if they clearly speed up independent work; you are never required to. You stay responsible for every result.
- You may NOT switch the main direction on your own. If evidence points elsewhere, write `docs/v25/DIRECTION_NOTE.md`, keep following this prompt, and raise it in the next allowed chat message (§9).

**Hard stops (end the run and report)**
A root STOP file; free disk < 50 GB after cleanup; using a non-SC203 account or opening/running anything of another project; publishing anything (arXiv, a venue submission, a public dataset/model/repo, a blog), sending anything upstream or outside the repo (incl. reporting the SkipChunk bug upstream: that is Bảo's decision); opening a second PR or merging; deleting evidence without a verified backup; running the official-test evaluation without F8 (§3a).

---

## 3. State at `7b762cc535` (use it; never redo DONE items)

Claude read these files on GitHub at `7b762cc535` (2026-11-15 18:24Z): STATE, PILOTS, RECONCILE, MACHINE_LISTENING_VALIDATION, DETECTOR_SYNTHETIC, HYPERPARAM_IMPORTANCE, K1_SKIPCHUNK, W1_AUDIO, METHOD_CANDIDATES, SCALE_UP_PLAN. Job statuses are as of that commit. **Re-check every RUNNING/QUEUED job; it has been many hours.**

**DONE (verified in the repo):**
- Reproduction and K0: Table 1 matches the paper (S: FAD .0726, KL .893, Mel-SSIM .609, PQ 7.705). The 5,600 run7000 outputs are single-pass S_on (20/20 items, 40/40 regions EXACT). The clip-metric gap (.153 vs paper 1.506) is still unresolved.
- T0 engine (EXACT 2.755 s/item session throughput on 2×T4), T1–T3, T6 (vocal labels: 1,000 test 530/317/153; 198 new train 119/57/22), T7; T8 closed (NOT ADOPTED). L0 docs, PAPER_ANATOMY (6 papers), RESEARCH_NOTEBOOK started, VENUE_CHECK.md.
- **K1:** short synthesis and long proxy COMPLETE. H-K1a PASS; H-K1c PASS on the point mean only, CI not inside margins (no equivalence claim); H-K1b and H-K1d INCONCLUSIVE until E9 is adopted. S_off tail vs S_on: PQ −0.293 [−0.469, −0.140], ViSQOL −0.166 [−0.227, −0.113]. The long proxy shows a lag span of about 8,160 samples (≈ 4 × 2,040). Side contribution (engineering bug finding), not a gain over the baseline.
- **W1:** 192 test sources (12 cells × 16) + 16 repeats, with C/X/V/Cv/S (S in EXACT, V/Cv FP32), on aajayagh, sample SHA `fb708e2b…`. W3 scoring pilot COMPLETE (25 whole clips, 150 segments, 5 repeats identical).
- **T5 assets r2** COMPLETE: 40 vocal TRAIN sources with C, Cv and stems (cohort SHA `387dac02…`).
- **E9** (comb at 2,040 samples) focused validation on 40 C + 40 Cv: AUC 1.0 at all 3 strengths, swap 1.0, self false alarms 0/40. But harmless-control false alarms on the **Cv substrate are 29.5%** (5% on C), and no independent-family agreement yet. `adopted_ears = []`.
- Machine-listening protocol v1 DESIGN_LOCKED (`MACHINE_LISTENING_PROTOCOL.md`), 8 calibration fixtures PASS. Qwen2-Audio pilot not yet run (it was waiting for T5 assets, which are now ready).
- **Method pilots v25i:** M02, M03, M05 all COMPLETE and **KILL** against the full frontier (S, M1 DSP, X, X/S blends α = .10/.25/.50/.75) with FAD. M02 vs S: ΔViSQOL +0.00093, CI99.17% [+0.00028, +0.00180], but ΔFAD +0.0444 [0.0255, 0.0669], above the +0.02 margin. M03 and M05 failed the necessary gain gate. Post-hoc: M02 changes the output much less than M03 (RMS(Y−S)/RMS(S) .0103 vs .0521). The 24 fgd-dev dev sources are now "seen"; the 10 reserve sources are unopened. METHOD_CANDIDATES.md has 12 candidates (M01–M12) with prior-art queries; SCALE_UP_PLAN.md v1 exists.
- A-stats tests 6/6 PASS; FP16 repair smoke 16/16 PASS; budget guard 8/8 PASS. Registry ≈ 5,888 rows.

**IN PROGRESS at `7b762cc535` (re-check):**
- **Phase A** (TA hyperparameter importance): 62 locked configs × 64 TRAIN sources, 13 allocations. 5/13 submitted: p03 COMPLETE (128 outputs), p02-r2 RUNNING, p00/p01/p05 QUEUED, 8 PREPARED. Dispatcher (PID 78586) started a 12-hour watch at 18:17Z on 15/11, so **it expires about 06:17Z (13:17 VN) on 16/11**. Conservative reservation 29.203 of 32 quota hours. p03 scoring p0/p1/p2 RUNNING. No importance numbers or H-A1–7 verdicts yet.
- **E1 pilot** `t5-focus-e1-pilot-r1` (4 sources, feasibility/coverage) RUNNING.

**NOT STARTED:** W2 (automatic presence labels on the 192), W3 full scoring, W4 analysis, W5 train replication, R1 mentor report.

**Reported by the user from your last chat, not visible in the repo yet ("giả định" until checked):** checkpoint `7b762cc535` pushed; "dispatcher still alive". Anything uncommitted on the Mac after `7b762cc535`: commit it first (§4.0).

**Facts from earlier phases (do not re-derive):** Oobleck VAE causes 97.9% of the Mel-SSIM drop (Phase R, 100 train sources; ViSQOL C 4.73 vs Cv 4.03); other codecs reconstruct better (Mel-SSIM EnCodec .781, DAC .764, Oobleck .653). B1: moving toward X raises Mel-SSIM but lowers PQ and worsens KL; never optimise Mel-SSIM alone. M1 DSP vs S on train-dev: Mel-SSIM +0.131, ViSQOL +0.124, PQ −0.073, FAD .245 vs .435, KL 2.33 vs .69. APPROX vs EXACT: ViSQOL −0.049 [−0.107, −0.005]. Paper A.10 (arXiv 2508.03448v5) names the latent space as the bottleneck: robotic voice, intelligibility loss, muted instruments. OpenReview T0HjpdCPxU: accept (3, 3, 4); weaknesses = scope/language, synthetic data, no architectural novelty. Closest prior art for codec-side ideas: DisCoder (2502.12759), AudioGAR (2610.05691), StableSR-style feature wrapping. Train pool ≈ 23,500 sources. Thảo Anh's notes on ~100 clips (human, unverified, not citable as our measurement): vocals worst (reverb, cracking, buzz, autotune/robotic).

### 3a. HUMAN FIELDS (blank → fallback, never wait)

- **F8 — the team approves the ONE official-test evaluation of the frozen method (Phase T):** `__________`. Fallback: do not touch the test set; finish everything else in §4 (ablations and baselines on the locked TRAIN holdout, the manuscript with test tables marked "pending"), then send the §9 message asking Bảo for F8. This is the only item that may end the run while waiting.
- **F9 — target venue chosen by the team:** `__________`. Fallback: use the top venue from your verified venue table (§4.9) and say so.

---

## 4. Plan, in priority order, with deadlines [CHANGED]

Keep `docs/v25/MILESTONES.md` (≤ 40 lines): one row per milestone/gate with deadline, status (ON TRACK / AT RISK / DONE / DONE WITH GAPS / KILLED), evidence links, and what is missing. Update it whenever a status changes.

**Deadline rule (mentor track).** At each deadline you freeze what exists, write the honest status in MILESTONES.md and STATE.md, and start the next milestone using the fallback written below. A milestone may slip by at most 12 hours, and only if the next one is not put at risk. **R1 (the mentor report) is delivered by Fri 20/11 23:59 VN no matter what**, with every gap marked. The fallbacks are decided now, before any result, so using one is not a protocol change.

**GPU priority while Phase A runs.** Phase A keeps its slots on aajayagh and lquangnhtt. Machine-ear validation and W-phase jobs use the other six accounts (stage what they need there via a private dataset owned by that account) or CPU sessions. If a mentor milestone needs a slot that Phase A holds, the milestone wins: pause the dispatcher (never cancel running jobs), launch, then resume the dispatcher.

---

### MENTOR TRACK

### 4.0 Reconcile (Mon 16/11, ≤ 45 min)

1. STOP check, disk audit, `git status`. Commit any uncommitted collected results (path-specific). Push.
2. Poll every job that was RUNNING or QUEUED at `7b762cc535`: p02-r2, p00, p01, p05, the three p03 scoring jobs, `t5-focus-e1-pilot-r1`. Record the true status in each manifest. Collect what finished (hash-verify, registry rows).
3. **Phase A dispatcher:** check whether PID 78586 is still alive. Its 12-hour watch ends about 13:17 VN today. If it is dead or will expire, restart it with the same locked packages, the same projection SHA, the same ≤ 2 sessions/account rule and the same 32 quota-hour ceiling, with a watch long enough to finish the 8 PREPARED allocations (e.g. 72 h). It runs unattended; check it only between other tasks (about every 2 hours). Each completed shard: collect, hash-verify, registry, then submit its CPU scoring job on the same owner.
4. Create `docs/v25/MILESTONES.md` (all milestones and gates of §4) and replace STATE.md.

### 4.1 Milestone M1 — validated machine ears. **Deadline: Tue 17/11 23:59 VN**

Goal: for each error code that could become one of the mentor's 3 groups, know whether we have a detector that passed validation AND a second, independent ear that also passed. These ears later become the paper's targeted evaluation metrics.

**Priority codes** (paper A.10, the team's notes, the mentor's request): E1 robotic/autotune/metallic voice (vocal stem); intelligibility loss (pinned Whisper ASR on the vocal stem); E2 smeared attacks / muted instruments (per-stem attack and loudness); E4 residual or added reverb; E5 crackle/buzz/clipping; E3 loss of high-band detail. Then the cheap DSP codes E6 tonal balance, E7 stereo image, E8 level/dynamics. E9 is done (see the Cv caveat); E10 has fixtures only.

**Steps**
1. Collect the E1 pilot. If it passed feasibility, launch the full E1 validation on the 40-source T5 cohort (40 C + 40 Cv × 3 strengths + WORLD sham + harmless controls), as designed in DETECTOR_SYNTHETIC.md.
2. Launch validation for the other priority codes the same way: CPU jobs, one per code family, with the locked injections and strengths in DETECTOR_SYNTHETIC.md. Where a code has no injection designed yet (intelligibility, E2 muted-instrument subcode, E3), write the injection in the learn note first (e.g. intelligibility: formant smearing or a low-bitrate vocoder roundtrip of the vocal stem at 3 strengths; muted instrument: −3/−6/−12 dB on one non-vocal stem), lock it, then run.
3. **Second ears.** An agreement pair must come from two DIFFERENT feature families: pitch (F0 trackers); spectral envelope/timbre (LPC, MFCC, formants, HNR); temporal envelope/onset; energy decay; level/loudness; impulsive/HF-noise; spatial; ASR; learned quality models (Audiobox axes, ViSQOL, DNSMOS/NISQA/UTMOS); audio-LLM; CLAP. pYIN and CREPE are the same family; MFCC and Mel-SSIM are not independent by default.
   - Run the Qwen2-Audio-7B-Instruct pilot (≤ 80 calls, protocol §3 prompt verbatim, FP16 on 2×T4, cap 3,600 s). If it passes memory/schema/swap/identical-pair checks, run its full validation on the same 40-source cohort. If it fails, drop it after at most one fixed retry (platform failures excepted) and record why. Do not edit the prompt to force a pass.
   - In parallel, validate a DSP or quality-model second ear from a different family for each priority code. For example: E1 pitch + spectral-envelope/HNR or vocal-stem DNSMOS SIG; intelligibility ASR + spectral envelope; E2 onset + stem loudness; E4 energy decay + level/loudness or audio-LLM; E5 impulsive/HF-noise + quality model.
   - If adding second ears needs a protocol change, write `MACHINE_LISTENING_PROTOCOL.md` v2 now, with reasons taken from TRAIN results only, BEFORE anything runs on the 192. Version it; do not edit v1 in place.
4. **Gate (unchanged):** per code and ear, AUC at medium strength ≥ 0.85, order-swap consistency ≥ 0.90, identical-pair false alarms ≤ 10%, on both C and Cv substrates with ≥ 40 valid paired sources. Report n valid, CI, hit rate at 10% FPR, harmless-control false alarms and cross-artifact confusion.
5. **Cv-substrate false alarms (E9 showed 29.5%).** For every code, report harmless-control false alarms on C and on Cv separately. When an ear fires on harmless Cv, it is either a real codec artifact or non-specificity. Decide it with the matched contrast (injection on Cv vs Cv sham) and the second ear; write the decision rule in the learn note before W2. In the taxonomy, a Cv-only firing counts as "codec" presence only when the second ear agrees; otherwise it is NA.
6. Output: `docs/v25/MACHINE_LISTENING_VALIDATION.md` rewritten as one table: code × ear × substrate → AUC [CI], swap, identical FA, harmless FA, verdict (ADOPTED / FAILED / UNVALIDATED), plus the list of codes with an adopted PAIR.

**Fallback at the deadline:** freeze the table. Codes with an adopted pair go to W2 as "confirmed". Codes with only one adopted ear go to W2 as "single-family", reported descriptively with `present = NA`, and cannot be one of the 3 groups. Codes with no adopted ear are listed as not measurable yet (validation may continue in the paper track). Never lower the AUC/swap/FA gates.

### 4.2 Milestone M2 — taxonomy with 3 error groups. **Deadline: Thu 19/11 23:59 VN**

1. **W3 full scoring (start Mon 16/11; it does not depend on M1):** pinned CPU FP32 evaluator on the 192 items × X/V/Cv/S (vs C): FAD (set-level with bootstrap), KL×1000, Mel-SSIM, PQ, ViSQOL, all Audiobox axes, per-segment versions (T2), on the owner holding W1 audio. Re-score the 16 repeats independently (determinism check; results must be identical).
2. **W2 automatic presence:** as soon as a code has an adopted pair (do not wait for all codes), run both ears on the 192 + 16 repeats for X, V, Cv, S. Apply the TRAIN-locked thresholds (τ_E = 95th percentile of C′ vs C) and severities. Outputs: `outputs/v25/w2_presence.csv` (item × version × code: score, present, severity, ear) and the mentor's sheet `outputs/v25/w2_input_vs_output.csv` (per item: labelled input degradation, codes in X, codes in S, attribution per code: pre-existing / not-fixed / codec / codec×degradation / generator / wrapper-NA). Wrapper attribution is NA for these items because the run7000 set is S_on (K0); say so.
3. **W4 analysis → `docs/v25/TAXONOMY.md`:**
   - Prevalence per code in S (overall, vocal / no-vocal, by input group), Wilson 95% CI. Agreement per code between the two independent ears (Cohen κ ≥ 0.40 or Spearman ≥ 0.50 over the 192; n eligible and CI). This replaces human κ.
   - **Locked selection of the 3 groups:** E1 + the two codes with the highest S-prevalence ≥ 15% that passed validation and agreement, at least one of them with prevalence ≥ 15% among no-vocal items. If fewer qualify, relax to 10% and flag it. If still fewer than 3, report the ones that qualify, list the runner-ups with their reason for failing, and never fill a slot with an unvalidated code. If E1 itself fails validation or agreement, say so plainly and report it as "not confirmed by machine ears", with its single-family scores.
   - Per group: the 4 mentor metrics + ViSQOL for X, V, Cv, S with source-bootstrap 95% CI (FAD point estimate + bootstrap interval, flagged as biased at small n); which metrics move with each error and which are blind to it; **SonicMaster (S) vs VAE-only (V)**; input-caused vs model-introduced shares.
4. **W5 train replication (by Thu 19/11 if time allows; otherwise first task after R1):** run the adopted pairs on TRAIN cohorts NOT used for calibration: Phase R (100 sources) and fgd-dev (64 × 7, all with X/V/S/Cv). Do the prevalence ranking and codec attribution hold on TRAIN? Applying ears to all 7,000 test items is descriptive and optional, after R1.

**Fallback at the deadline:** freeze. R1 reports the codes and tables that exist, the W3 metrics for all 192 (which do not depend on ears), and what is missing with a date.

### 4.3 Milestone M3 — Phase A analysis + mentor report R1. **Deadline: Fri 20/11 23:59 VN (hard)**

1. **Phase A analysis → `docs/v25/HYPERPARAM_IMPORTANCE.md`.** Cut-off for R1: shards scored by **Thu 19/11 18:00 VN**. Later shards go into an addendum after R1, never a silent rewrite. Report:
   - OFAT main effects with paired source-bootstrap 95% CI, seed 0–4 as the noise floor (an effect smaller than seed spread = "no effect").
   - fANOVA (and PED-ANOVA if quick) per outcome only if all 40 joint configs are complete; otherwise "fANOVA pending, n joint = k/40".
   - Runtime per config (speed is an outcome).
   - H-A1–H-A7 verdicts. Hypotheses that need a detector (E1, E5, E6, …) use only adopted ears; otherwise "INCONCLUSIVE: ear not validated".
   - What it implies for where the errors come from, and which inference-time knobs deserve a method pilot (M01-type).
2. **R1 → `docs/v25/BAO_CAO_MENTOR.md` + PDF** (Vietnamese, ≤ 14 pages). Learn note `learn/R1.md` first.
   - **Page 1:** a checklist ticking every request with a link to the evidence, and the sentence that all error labels are automatic (validated machine ears; no human listening).
     - Mentor Minh Quân: (1) 2 more COMMON error types besides robotic/autotune, non-vocal allowed → 3 groups; (2) a random 150–200 sample set balanced by input degradation and vocal/no-vocal (our 192); (3) the input-error vs output-error sheet (pre-existing vs model-introduced); (4) the 4 metrics per error group; (5) SonicMaster vs VAE-only; (6) reading OpenReview T0HjpdCPxU, incl. the robotic-voice limitation in the paper.
     - TA: every run and parameter logged (RUN_REGISTRY row count and schema); hyperparameter importance (Phase A); target venue A/A* (verified CORE rank and deadline).
   - Content: question and method; how the machine ear was learned, built and validated (M1 table); K0/K1 SkipChunk findings; Phase A; the 3 groups with prevalence, attribution, agreement, metrics per group, S vs V; train replication if done; the honest negative result of M02/M03/M05 and what it taught us; the paper plan in one page (from §4.4–4.9); link to paper A.10 and OpenReview; limitations; 6–10 example item IDs with timestamps and spectrogram figures (for anyone who wants to listen later).
   - Every number comes from a committed file. Mark each claim "đã kiểm" or "giả định".
3. **METHOD_CANDIDATES.md v2:** update from the M2/M3 evidence. Each candidate names the error group and the pipeline stage it targets (codec / generator / inference knob / wrapper) and the evidence. ≥ 12 candidates, ≥ 4 new ideas, ≥ 3 prior-art searches each (closest paper named). Re-score /20 (evidence 6, novelty 5, gain 4, cost 3, A/A* fit 2). Cover at least three families: inference-time (from Phase A), codec-side (decoder/latent/codec swap with adaptation), output-side refiners or guidance targeted at the localized error. Pick the top 3 for §4.4. M02, M03 and M05 are not re-run with tweaks; the codec-residual idea may return only as a NEW registered hypothesis with a different mechanism, fresh sources and the full frontier.

**Fallback:** R1 ships on Fri 20/11 with whatever is frozen, gaps marked, and a dated plan for each missing item.

---

### PAPER TRACK (starts when M3 is pushed; earlier only if M1–M3 are all DONE early)

The paper track has 5 gates. A gate is passed only by locked criteria written before the data that decides it. Record each gate in MILESTONES.md with its evidence. Target dates are planning targets (the team can shift them); the gates are not negotiable.

| Phase | What | Gate to leave it | Target |
|---|---|---|---|
| P | Mechanism-driven pilots on fresh TRAIN | G1: a pilot WINS | 21/11 – 30/11 |
| Q | Replication on new TRAIN sources (+ second seed/config) | G2: the win replicates | 1/12 – 10/12 |
| S | Scale-up on the full train pool, method frozen | G3: holdout confirms, FREEZE.md written | 11/12 – 31/12 |
| T | One official-test evaluation (needs F8) | G4: run exactly once | after G3 + F8 |
| D | Ablations, baselines, analysis, manuscript | G5: full draft + reproducibility package | in parallel from Q; draft by mid-Jan 2027 |

### 4.4 Phase P — mechanism-driven method pilots

- **Learn first:** `learn/PHASE_P.md` — how strong papers in audio restoration/enhancement/codecs went from a localized failure to a method (reuse PAPER_ANATOMY and CASE_STUDIES; add ≥ 3 new papers that target the same error groups we found, e.g. pitch/robotic artifacts, codec reconstruction loss, transient smearing, reverb).
- **Data:** fresh official-TRAIN sources not used by K1 (12), T5 (40), Phase A (64), the v25i pilots (16 fit + 24 dev) or W5, taken from the 198 new train sources and/or newly staged ones (the fallback pool `lquangnhtt/sonic-boost-speed` train items is allowed). Split by source into fit/dev, locked with SHA before any result. The 10 v25i reserve sources stay closed (kept for a later confirmation).
- **Controls (all of them):** S EXACT, V/Cv, X, M1 DSP, the X/S blend frontier, and the best inference-time config from Phase A at matched compute (chosen on TRAIN).
- **Endpoints:** PQ or ViSQOL as primary, plus the adopted detector of the targeted error group as a co-primary where one exists. Success and non-inferiority as locked in PILOTS.md (family-wise CI excluding 0 on every comparator for the same endpoint; ΔPQ ≥ −0.10, ΔMel-SSIM ≥ −0.01, ΔKL×1000 ≤ +0.10, ΔFAD ≤ +0.02, ViSQOL guard ≥ −0.05), restated in each pilot's spec before running. Report effect sizes, not only pass/fail: a paper needs a gain that matters, so also state the minimum effect you consider worth scaling (e.g. ΔPQ ≥ +0.10 or a ≥ 25% relative drop in the targeted error's prevalence) BEFORE running.
- **Kill rule:** if the prediction fails, stop, write why in the notebook, move to the next candidate. Never rescue a candidate by tuning on its dev set.
- **Budget:** ≤ 10 Kaggle quota hours per pilot, ≤ 40 per round of 3 pilots (separate from Phase A's 32), plus CPU wall hours logged. Cheapest decisive pilot first: inference-time before training, small adapters before large fine-tunes. Training is allowed (adapters, decoder fine-tunes, post-processors) within the budget; log every training hyperparameter.
- **If a round of 3 ends with no WIN:** write the lessons, regenerate candidates (METHOD_CANDIDATES v3, using what the KILLs taught), and run the next round. After 2 rounds with no WIN, also write `DIRECTION_NOTE.md` with the evidence and 2–3 options for the paper (for example: a diagnosis/benchmark contribution built on the validated ears + taxonomy + SkipChunk; or a codec-side method with larger capacity), keep running round 3, and raise the note in the next §9 message. Do not switch direction yourself.

### 4.5 Gate G1 → Phase Q — replication

- The winner (exact code + config hash, no changes) runs on a NEW source-disjoint TRAIN replication set (size chosen from the pilot's effect and variance with a written power calculation, typically 100–200 sources, balanced vocal/no-vocal and by degradation group), plus the 10 v25i reserve sources as an extra check. Methods with randomness: 2 seeds. Locked criteria = the pilot's criteria + the minimum worthwhile effect.
- Budget: ≤ 24 GPU quota hours, ≤ 3 per account, CPU scoring ≤ 48 wall hours (from SCALE_UP_PLAN v1).
- **G2:** the gain replicates with CI excluding 0 on the primary endpoint and all non-inferiority margins hold. If not: KILL, lessons into the notebook, back to Phase P.

### 4.6 Phase S — scale-up on the full train pool

- **Learn first:** `learn/SCALE_UP.md` (data pipelines, training recipes, compute planning on Kaggle T4s, checkpointing across 12-hour sessions).
- Build a source-disjoint manifest of the ~23.5k train sources: fit / validation / locked holdout (e.g. 80/10/10, decided before metrics), all exploratory sources excluded from the holdout. HF revision `04cc0dd5`, hash manifest; audio streamed or staged on Kaggle, never on the Mac.
- **Compute plan first:** a timing job (≤ 2 quota hours) on the same sample distribution, then `SCALE_UP_FORECAST.md`: quota hours per account per week from fresh quota, number of sessions, checkpoint/resume plan (sessions are ≤ 12 h), 20% retry reserve. A stage may launch when its forecast is ≤ 60% of the group's remaining weekly GPU quota (so other work keeps running); otherwise split it over weeks. No separate approval is needed inside these rules.
- Train/fit the method at scale if it learns anything; choose any remaining choice ONCE on validation; confirm ONCE on the holdout. Every checkpoint gets a SHA and a registry row.
- **G3:** holdout confirms the replicated effect (same criteria). Then write `docs/v25/FREEZE.md`: code commit, config, weights SHA, baselines and their configs, metric protocol (evaluator pins, ears and thresholds), test item list, analysis script hash, and the exact tables to be filled. Commit FREEZE.md BEFORE Phase T.

### 4.7 Phase D (runs in parallel from Phase Q) — baselines, ablations, analysis

- **Baselines:** SonicMaster (S, EXACT), VAE-only (V), M1 DSP, the X/S blend frontier, the best Phase A inference config, codec swaps (DAC/EnCodec) with adaptation at matched budget, and prior-art methods (DisCoder, AudioGAR, others found) where code/weights/licence exist and the protocol is compatible; if not, say why.
- **Ablations:** one per component of the method, plus capacity-matched and data-matched controls, on the TRAIN validation/holdout (never on test).
- **Analysis:** per error group (validated ears), per degradation group, vocal / no-vocal; Phase A hyperparameter importance as a paper section or appendix (TA request); compute cost and speed; failure cases.
- **Statistics:** source-level paired bootstrap, multiplicity correction stated, FAD set-level with bootstrap.

### 4.8 Phase T — the one official-test evaluation (only with F8)

- Pre-conditions: G3 passed, FREEZE.md committed, F8 filled by the team. Without F8 → follow the F8 fallback (§3a).
- Run exactly once: the frozen method and all frozen baselines on the full official test (1,000 sources × 7 = 7,000 clips), the 4 paper metrics + ViSQOL + validated ears, paired source bootstrap. Fill the tables named in FREEZE.md. No re-runs except for a platform failure (then the identical frozen job, logged); never after looking at numbers.
- Report whatever comes out, positive or negative.

### 4.9 Phase D (writing) — the manuscript

- **Venue:** verify 3–4 candidate CORE A/A* venues (and Q1 journals such as IEEE/ACM TASLP) with CORE rank, deadline and page limit from their official pages; record in VENUE_CHECK.md; use F9 if filled, else the best fit by deadline and scope.
- **Manuscript** in `paper/` (LaTeX, the venue's official template; English): title, abstract, introduction (problem from our taxonomy: validated, model-introduced, common errors), related work (≥ 25 references, all actually opened), method, experimental setup (data splits, metrics incl. the validated ears and how they were validated, baselines, compute), results (test tables only after Phase T; before that marked "pending"), ablations, hyperparameter importance, analysis by error group, limitations (no human listening yet, synthetic degradations, single dataset), broader impact, reproducibility checklist. Figures from committed data with scripts.
- **Paper outline first:** `docs/v25/PAPER_OUTLINE.md` (1 page: claim, contributions, figures, tables) as soon as G1 passes; refine after G2/G3.
- Address the OpenReview weaknesses of SonicMaster explicitly (scope, synthetic data, novelty), and state our own.
- Human listening study: write the plan (MUSHRA-style, items, raters, analysis) for the team as future/camera-ready work; you never run it.
- Nothing is submitted or posted anywhere (hard stop): the team decides.

---

## 5. Budgets (summary)

- Phase A: the existing ≤ 32 Kaggle quota-hour ceiling (29.203 reserved). Do not exceed it.
- Mentor-track diagnosis (M1 ears, W2/W3/W5): no fixed cap beyond real Kaggle quotas (user: be generous with Kaggle), but prefer CPU sessions; Qwen2-Audio ≤ 8 GPU quota hours unless its pilot passed. Log everything.
- Phase P: ≤ 10 quota hours per pilot, ≤ 40 per round. Phase Q: ≤ 24 GPU quota hours, ≤ 48 CPU wall hours. Phase S: per the forecast rule in §4.6. Phase T: as needed for one run.
- Report GPU work in Kaggle quota hours as Kaggle reports them (read before/after), plus GPU-hours (quota hours × number of GPUs) for reference.

## 6. Mentor-week rhythm (guideline, not ceremony)

- **Mon 16/11:** §4.0; E1 pilot collect → full E1 validation; launch the other priority codes' validation; Qwen pilot; W3 full scoring launched; Phase A dispatcher restarted if needed.
- **Tue 17/11:** finish validation, second ears, Cv decision rule, protocol v2 if needed → **M1 by 23:59**. Start W2 per code as soon as its pair is adopted.
- **Wed 18/11:** W2 and W3 complete, W4 started; Phase A shards collected and scored as they land.
- **Thu 19/11:** W4 → TAXONOMY.md; W5 if time → **M2 by 23:59**. Phase A cut-off 18:00.
- **Fri 20/11:** Phase A analysis, R1 + PDF, METHOD_CANDIDATES v2 → **M3 by 23:59**.
- **From Sat 21/11:** W5 if not done, Phase A addendum, then the paper track (§4.4 onward).

## 7. Self-check before every commit

SC203 only? Any token in the diff? Anything chosen, tuned or thresholded on test numbers (incl. the 192)? Hypothesis and criteria written before the test? Number or artifact produced? Registry row for every run? MILESTONES and STATE updated? Disk ≥ 50 GB? Legacy files untouched? Test touched only in Phase T with F8?

## 8. What "DONE" looks like

The run is DONE when all of these are pushed:
- Mentor track: M1, M2, M3 DONE or DONE WITH GAPS (each gap explained), with MACHINE_LISTENING_VALIDATION.md, the w2 CSVs, TAXONOMY.md, HYPERPARAM_IMPORTANCE.md, BAO_CAO_MENTOR.md + PDF.
- Paper track: G1–G3 passed with evidence, FREEZE.md, Phase T results (if F8) or the F8 request, ablations and baselines, PAPER_OUTLINE.md, and a full manuscript draft in `paper/` that builds, with a reproducibility package (scripts, manifests, registry, hashes).
- RESEARCH_NOTEBOOK.md with dated entries throughout.

## 9. Reporting to the team

A chat message ends your turn, so a chat message is sent only when the run ends. Everything else goes into `docs/v25/CHAT_OUTBOX.md` (newest on top), committed and pushed; the team reads it there. All reports: Vietnamese, ≤ 20 lines, "đã kiểm" vs "giả định" separated, file links.
1. **Mentor report ready (after M3 is pushed, by Fri 20/11) → CHAT_OUTBOX.md, then keep working on Phase P:** M1/M2/M3 status; which ears are adopted; the 3 groups with prevalence and CI (or why fewer); Phase A in 3 lines; what the team must do before the mentor meeting (normally: read the PDF); the paper-track plan for next week.
2. **Each gate G1–G3 passed or a round KILLed → CHAT_OUTBOX.md**, then keep working.
3. **Chat message, then stop — only when** the only remaining work needs F8, or a hard stop applies, or the run is DONE: status of every gate, the best result with numbers and CIs, what the team must decide (F8, F9, a DIRECTION_NOTE).

If your session is cut before any of these, the user pastes this same prompt again and you resume.
