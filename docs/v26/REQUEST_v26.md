# CODEX PROMPT v26 — NEW SESSION from pushed `270bb8da79`: close v25l cheaply, then the SkipChunk line ("inference-pipeline audit"), with a second agent (Antigravity) doing reading and code audits

Written 2026-11-17 ~12:30 VN (Tue) by Claude (project director/reviewer). You (Codex, GPT-6 Astra, max reasoning) execute.
This prompt REPLACES the priorities of v25j/v25j_FOCUS/v25k/v25l. Their operating rules (§10) stay. Where anything conflicts, this prompt wins.

**First action:** create `docs/v26/` and save this text verbatim as `docs/v26/REQUEST_v26.md`. Commit it together with your first real state change (the reconcile in §4), not alone.

**Resuming after any cut.** The user pastes THIS SAME TEXT or this one line:
`Tiếp tục v26: đọc docs/v26/REQUEST_v26.md, docs/v26/LEARNING_NOTES.md và docs/v26/STATE.md, làm tiếp ngay, không hỏi lại.`
Both mean: work now. Never answer "đang chờ" or "chờ yêu cầu".

Language: team docs in Vietnamese with normal spacing between words; this prompt is English. In chat and in docs, separate "đã kiểm" (verified) from "giả định" (assumed). Never claim something ran if it did not. VN = UTC+7.

---

## 0. The end goal (read first, every resume)

Improve SonicMaster and turn the work into a paper. The mentor (meeting 16/11) gave almost no comment on the error taxonomy and said: **continue SkipChunk, read more related papers, and do anything else that can be done "like SkipChunk"**. He has no other idea. So the main line from now is:

> **Inference-pipeline audit of SonicMaster**: find defects and train/inference mismatches in the official inference code and pipeline (chunking, padding, decode length, stitching, clamping, conditioning, schedules, precision, export), measure each one on TRAIN with paired arms, fix it without retraining, and prove the fix with source-level confidence intervals. SkipChunk (K1) is the first member of this family.

Everything else (ears, taxonomy, Phase A) is closed out cheaply (§4) and kept as evidence. Phase A stays because the TA asked for hyperparameter importance.

---

## 1. Two agents now — who does what

The user also runs **Antigravity (Gemini 3.8 Flash-Lite, high reasoning)** on the same Mac. Claude researched both models (17/11):
- You (GPT-6 Astra, max): strongest on terminal/agentic coding and long tasks, lower hallucination at max effort, but expensive. You do **everything that runs**: Kaggle, engine code, experiments, statistics, reports, git.
- Antigravity: cheap, fast, ~1M-token context, reads PDFs well; but users report it loops on commands, invents files, and claims to have read documents it did not read. It does **reading only**: official-code audits with file:line, cross-repo audits, literature, and consistency checks of your reports. It never runs Kaggle, never writes to the repo, never uses git to write.

**File protocol (single writer per file, no locks needed):**
- Antigravity writes ONLY in `~/Documents/ChatGPT/sc203-ag-v26/` (outside git). You never write there.
- You write `docs/v26/AG_REQUESTS.md` in your worktree (numbered requests `AGR-01…`, each: question, files to read, expected output file, priority). Antigravity reads it read-only. Create it in §4 with AGR-01…AGR-04 from §6.
- To use Antigravity output: copy the file into `docs/v26/ag_import/<YYYYMMDD>/` with its SHA256 in `docs/v26/ag_import/IMPORT_LOG.md`, then **verify before use**: open ≥3 random claims per file (the cited file:line or URL/page) and record PASS/FAIL in `docs/v26/AG_VERIFY_LOG.md`. A file with any FAIL is used only for the claims you verified yourself. Antigravity text never becomes a fact in our docs without your check.
- Check `~/Documents/ChatGPT/sc203-ag-v26/OUTBOX_AG.md` at each STATE re-read (§9).

---

## 2. State at `270bb8da79` (Claude read it on GitHub 17/11 ~12:00 VN; re-poll everything)

- 17/11 10:06 VN the user asked "lưu handoff và dừng". Root `STOP` set 03:04:43Z; dispatcher 28295 exited; **no Kaggle job was cancelled**. Handoff: `docs/v25/HANDOFF_v25l_20261117T0305Z.md` (read it fully in §3).
- **Pasting this prompt is the user's resume order.** Remove the root `STOP` file only after writing a receipt `outputs/v26/provenance/resume_v26_<UTC>.json` (time, who ordered, HEAD).
- M1 ears: E1–E9 + E2m full40 COMPLETE with aggregates; **0 adopted** pairs (second ear failed or primary FA too high). `m1_review_complete.json` = READY_FOR_DEADLINE_FREEZE, frozen=false. Helper `.qa/v25j/scripts/freeze_m1_v25l.py` (byte-identical copy in `outputs/v25/provenance/freeze_m1_v25l_pending_20261117.py`) not run; it refuses before 16:59 UTC 17/11.
- W4 preflight PASS (14+8 fixtures), full package not created. M2 not done.
- W3 panel192 DONE. K0/K1 DONE (K1 = 12 TRAIN sources; tail 20–30 s S_off−S_on PQ −0.293 [−0.469, −0.140], ViSQOL −0.166 [−0.227, −0.113]; head 0–19.9 s unchanged; long proxy: 2,040-sample (46.26 ms) offset per seam, lag span ≈ 8,160 samples over 4 seams).
- Phase A: 32 configs / 11 joint analysed; recovery job `sirvesta128/sc203-v25-a-analysis-joint-reference16-r1` (logical attempt 3) RUNNING at pause; 9 score shards RUNNING, 5 PREPARED; O19 scored not analysed; 13 joint (J03/J07/J12/J22/J26/J27/J29/J30/J31/J32/J35/J37/J38) still need scoring/analysis.
- R1 draft 6 main / 13 total pages, not delivered. Registry 52,282 rows / 10 CSV. Disk 236.9 GB free at pause.

---

## 3. LEARN BEFORE DO (mandatory, before any submission; ≤ 2 hours)

The user's standing rule: first learn how to do the work, write it down so it survives a context loss, then execute. This is a written phase, not thinking in your head.

Write `docs/v26/LEARNING_NOTES.md` (Vietnamese, ≤ 4 pages). It must contain, each with file:line or URL evidence:
1. **Project in 10 lines**: end goal, mentor feedback 16/11, what is closed, what is open, deadlines (§8).
2. **How SkipChunk was found and measured** (from `docs/v25/K1_SKIPCHUNK.md`, `docs/v25/learn/K1.md`, `src/v25/engine/core.py`, `outputs/v25/provenance/upstream/infer_single.py`): the loop, why 30 s gives a 2nd chunk, the 2,040-sample decode shortfall, the stitch fix, the cohort, the scorer, the CI method. This is the template every new K item copies.
3. **The pipeline map** in your own words (read `docs/v25/PIPELINE_MAP.md` fully, then the upstream files it cites). List every stage with the exact line where a defect could hide.
4. **How to run one paired inference experiment on Kaggle end to end** with the existing v25 engine (EXACT FP32 mode, OFFICIAL mode, stitch=fix), packaging, exact-ref no-duplicate guard, collection, hashing, registry rows, pinned evaluator. Write it as a numbered recipe with the actual script names you will reuse. If a step is unknown, say so and find it before §5.
5. **How to read Antigravity output safely** (§1 protocol).
6. **Lessons from v11–v25 that cost the most time** (≤ 8 bullets, from STATE/BLOCKED/RECONCILE history): e.g. Mel-SSIM-chasing, ceremony, infrastructure loops, too-small pilots. For each, the rule you will follow now.
7. **Quiz (10 questions, answered with evidence)**: e.g. Why does a 30 s clip get two chunks? Where is the clamp before carry? What does the pooled audio branch receive in training vs inference (`official_model.py` ~420–430 and ~524–531)? Which entrypoint uses 100 Euler steps and an empty prompt? Which metrics are mono-only? Why is the seed floor zero?

Also one `docs/v26/learn/<item>.md` (≤ 1 page, ≥ 3 sources incl. one paper/doc and one implementation) before each K item starts. Learning is ~10% of an item's effort, not a gate that blocks forever.

Re-read LEARNING_NOTES.md at every resume and after every compaction.

---

## 4. Reconcile and close out v25l (start right after §3 items 1–4; time-boxed)

1. Disk audit (SC203 locations only; one dated line in `docs/v25/DISK_AUDIT.md`). `git status`; commit collected-but-uncommitted files (path-specific add; never the 5 legacy files); `git pull --ff-only`.
2. Resume receipt, remove `STOP` (§2). Poll the 10 active exact refs in the handoff table (read-only status). Collect every terminal job first (hash, registry rows). No resubmission of anything QUEUED/RUNNING/COMPLETE.
3. Restart **exactly one** CPU dispatcher with the same queue and rules; record PID.
4. **M1 freeze**: at or after 17/11 23:59 VN (16:59 UTC) run the existing freeze helper as is. If the session is not alive then, run it at the next resume and record the real time (never backdate). Do not add ears, versions, thresholds or second ears.
5. **M2 minimal**: after the freeze, create and submit the W4 full package once (`prepare_w4.py full --frozen-gap … --metadata-receipt …` as in the handoff), collect, `export_mentor_tables.py`, and write a ≤ 2-page descriptive taxonomy appendix (present = NA where no adopted ear; captions keep the "automatic labels" sentence). Then stop all taxonomy work.
6. **Phase A (TA)**: let the recovery job and the PREPARED score shards finish; analyse O19 and the remaining joint configs with the existing workers; importance (fANOVA/PED-ANOVA) only if 40/40 joint are scored before **19/11 18:00 VN**, otherwise descriptive + "importance pending". No new Phase A packages beyond those already designed.
7. Create `docs/v26/STATE.md` (≤ 20 lines, §9 format) and `docs/v26/AG_REQUESTS.md` (§6). One line in `docs/v25/RECONCILE.md`.

Close-out work runs in the background on the dispatcher. It must not block §5.

---

## 5. Main line: K-track inference-pipeline audit

### 5.1 Shared protocol for every K item
- **Cohort**: fresh TRAIN sources from `outputs/v25/cohorts/train_pool.json` minus every source in any existing cohort file (`outputs/v2*/cohorts/*.json`) and the registry. Balance: all 6 input-degradation groups, half vocal / half no-vocal. Lock the list by SHA256 rank with seed 20261117 into `outputs/v26/cohorts/<item>.json` **before** computing any metric. Official test and panel192: never used (F8 is still blank).
- **Arms**: paired, same audio, same config, EXACT FP32 engine unless the item is about precision. Always include the official behaviour as an arm.
- **Metrics**: pinned evaluator (Mel-SSIM, KL, CLAP-FAD, PQ, ViSQOL) + the official stereo attribute + **position-resolved** versions (1-s windows and the region the defect targets). Report raw and lag-aligned side by side; alignment must never hide an artifact. Primary decision metrics: ViSQOL and PQ in the targeted region; Mel-SSIM is secondary (lesson B1: chasing Mel-SSIM toward the input lowers PQ).
- **Steps**: learn note → pre-registration `docs/v26/prereg/<item>.md` (hypothesis, mechanism, arms, cohort, metrics, win/kill, budget) committed before submission → pilot 16 sources → if the pilot point estimate favours the fix, scale to 64 (128 if the effect is small but consistent) → report.
- **Default criteria** (lock per item in the prereg; change only before data):
  WIN = at scale, targeted-region ΔViSQOL or ΔPQ with source-bootstrap CI95 entirely > 0 (10,000 resamples, source is the unit), AND whole-clip non-inferior on all metrics (ΔViSQOL ≥ −0.02, ΔPQ ≥ −0.05, ΔMel-SSIM ≥ −0.005, ΔKL ≤ +0.05, cohort ΔFAD ≤ +0.02), AND runtime reported.
  KILL = pilot point estimate ≤ 0 on both primary metrics, or (for oracle-type items) oracle headroom below ΔViSQOL 0.05 and ΔPQ 0.10.
  When several variants are compared (e.g. limiters), choose on the first half of the cohort and confirm on the second half.
- No human listening; automatic labels only. Never write "heard/sounds/audible/perceived".
- Every K result goes into one table `docs/v26/PIPELINE_AUDIT.md`: finding → code evidence (file:line) → mechanism → test → verdict (WIN / NULL / KILL / INCONCLUSIVE) → effect with CI → runtime. Negative results stay in the table; they are part of the paper.

### 5.2 Items, in this order (start the next while the previous one runs on Kaggle)

**K4 — Position microscope (first; no new inference).** The method that found SkipChunk, generalised. On outputs that already exist on Kaggle for TRAIN sources (Phase A O00 = S, K1, T5 train40, W5 where X/C/V/Cv/S exist), compute every metric per 1-s window and per latent-frame grid (2,048-sample blocks; check the first and last 0.5 s, block edges, and any periodic pattern). Compare S, V, Cv against C, and S−Cv by position. Output: heatmaps + a list of position-dependent effects with CIs. Any new position effect becomes a new K item.

**K1+ — SkipChunk at scale and in long-form.** (a) 64 fresh sources, arms S_on (single pass), S_off (official loop), S_fix (official loop with true-start stitch), plus chunk-2-alone; tail and whole-clip metrics, runtime saving. (b) Long-form: first check (with AGR-03) whether the SonicMaster dataset has consecutive segments of the same song with offsets. If yes, build real 60–120 s inputs from contiguous segments; if the degradation code is public, apply one degradation consistently over the long input. If not, keep the concatenation proxy and say so. Measure per-seam drift, S_off vs S_fix vs a corrected long-form loop.

**K6 — Pooled audio reference (largest possible upside).** Code fact: training feeds the first third of the clean latent to `audio_cond` and keeps it 25% of the time; first-chunk inference always passes zeros. Arms on TRAIN: zero (official), oracle (encode C's first 10 s; upper bound, TRAIN only), input-ref (X's first 10 s; sanity), self-ref two-pass (encode pass-1 S's first 10 s, run again), and guidance 1 vs the CFG path the code builds when a reference exists. If the oracle headroom is below the KILL line, close K6 at once. If the oracle helps and self-ref recovers part of it, this is the best paper candidate: scale it.

**K2 — Hard clamp.** Count samples beyond ±1 before the clamp on S (per source, per group, vocal/no-vocal) and in the carry tail. Arms: hard clamp (official), peak-scale only if over 1, soft limiter (lookahead, choose on first half). Also check whether over-range correlates with the crackle feature (descriptive only; E3 is not validated).

**K3 — Decode-length shortfall.** Pad the input to a multiple of 2,048 (zero vs reflect) so the output covers all 1,323,000 samples; compare the last 0.5 s and whole clip vs official (which leaves 2,040 samples missing). Also check what the model saw in training (fixed 30 s → 645 frames?).

**K5 — Train/inference mismatches found by Antigravity (AGR-01).** Adopt only findings you verified at file:line. Candidates already visible: training timesteps sampled by `sample_linear_plus_uniform` vs inference uniform `linspace`; training alt-text prompts vs inference prompt; duration token; input level (training loader vs inference, `normalize_wav` defined but unused); entrypoint differences (`inference_ptload_batch.py` 100 steps + empty text; `inference_fullsong.py` no clamp before carry). Each verified mismatch gets a cheap paired test.

**K7 — Long-form stitching variants** (after K1+): linear vs equal-power crossfade, overlap length, carry ON/OFF, latent-domain overlap averaging at each step (MultiDiffusion-style) vs waveform crossfade.

**Generality (for the paper).** When AGR-02 returns, pick ≤ 2 other open models whose code shows the same defect pattern and, only if cheap (same Kaggle setup, < 1 GPU-h each), test the same fix there.

---

## 6. Initial requests for Antigravity (write these into `docs/v26/AG_REQUESTS.md`)

- **AGR-01 (P1)** Line-by-line audit of the official SonicMaster repository (inference AND training code, dataset loader, configs, README) at the pinned commit `ab32b2d` and at current upstream HEAD; list every train/inference mismatch and every SkipChunk-like defect, with file:line and quoted code; read the repo's GitHub issues. Output `AUDIT_SONICMASTER.md`.
- **AGR-02 (P1)** Cross-repo audit of chunked/long-form inference in other open audio models (at least TangoFlux, stable-audio-tools, AudioSR, Apollo, AudioCraft/MusicGen, Demucs as a correct overlap-add reference, plus any open music restoration/mastering model). Output `CROSS_REPO_AUDIT.md`.
- **AGR-03 (P1)** Dataset facts: does the SonicMaster dataset have consecutive segments of the same song (song id, offset)? Is the degradation code public? Output `DATASET_FACTS.md`.
- **AGR-04 (P2)** Literature map (≥ 25 opened sources, ≥ 10 from 2024–2026) on long-form chunked diffusion/flow audio inference, training-free inference fixes for flow matching, reference conditioning, evaluation artifacts from implementation details (e.g. the clean-fid "aliased resizing" paper), audit/reproducibility papers, music restoration/mastering. Output `LIT_MAP.md` + one note per paper.
Later requests: consistency checks of your K reports (numbers in Markdown vs CSV/JSON), drafts of related work.

---

## 7. Reporting

- `docs/v26/CHAT_OUTBOX.md` (newest on top, ≤ 10 lines per entry, Vietnamese, đã kiểm vs giả định): at the M1 freeze, at Phase A cut-off, at each K verdict, and when the mentor report is pushed.
- **Mentor report R2** (replaces R1; Vietnamese; ≤ 8 main pages, ≤ 14 total; PDF + Markdown in `docs/v26/`): due **22/11 23:59 VN** (assumption: next meeting 23/11; if the user gives another date in `docs/v26/STATE.md`, use it). Order: (a) SkipChunk at scale and long-form, (b) the pipeline-audit table with every K verdict including negatives, (c) related work read (verified only), (d) Phase A for the TA with the seed-floor sentence (inference is deterministic; the seed floor is not a noise estimate; source-bootstrap CI is the uncertainty), (e) ears/taxonomy appendix stated honestly (0 adopted ears; labels automatic), (f) next steps. Write the parts that do not depend on pending results early.

---

## 8. Milestones (VN time)

| Milestone | Due |
|---|---|
| LEARNING_NOTES + reconcile + AG_REQUESTS | 17/11 18:00 |
| M1 freeze (helper) | 17/11 23:59 (or first resume after; real time) |
| K4 microscope report | 18/11 23:59 |
| M2 minimal appendix | 19/11 23:59 |
| Phase A cut-off for importance | 19/11 18:00 |
| K1+ (64 sources) and K6 oracle verdict | 20/11 23:59 |
| K2, K3 verdicts; K5 first tests | 21/11 23:59 |
| Mentor report R2 pushed | 22/11 23:59 |
| Paper decision G1 (which K findings carry a paper; venue check with AG) | 30/11 |

The later paper gates (G2 replication on new sources, G3 freeze, G4 official test once with F8 team approval, G5 manuscript) stay as in v25j, now built on K-track results.

---

## 9. Anti-stop and anti-drift rules (the user's main complaint)

- **STATE.md** (`docs/v26/STATE.md`, ≤ 20 lines): line 1 time + HEAD; lines 2–4 the goal (§0) in one sentence, current milestone, current K item; then running jobs with exact refs; then `NEXT_ACTIONS:` the next 3 concrete commands. Replace it (do not append) at every real state change.
- Re-read `REQUEST_v26.md` §0/§5, `LEARNING_NOTES.md` and `STATE.md`: at session start, after every context compaction, after any gap > 15 minutes, and before every Kaggle submission. After compaction, re-open these files and continue in the same turn.
- **Drift check every 2 hours**: 3 lines in STATE: "Goal? Is my current action in §4/§5? If not, why?" If the action is not in the plan and not a fix for a blocker of the plan, stop it and log it in `docs/v26/PARKED.md`.
- **Handoff-proof**: at every milestone write `docs/v26/HANDOFF_v26_<UTC>.md` (≤ 1 page: state, exact refs, what not to redo, next 3 actions). No result exists only in chat or memory.
- **Never idle**: soft blockers → `docs/v26/BLOCKED.md` + alternative + continue another item. Infrastructure failures get at most 3 recoveries after a concrete remedy; after that, park and move on. Do not build new infrastructure unless a K item needs it.
- **User stop wins**: a root `STOP` file or a stop message ends the run; write a handoff first. Pasting this prompt or the resume line restarts work.

---

## 10. Rules that stay (unchanged)

- SC203 only. Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, draft PR #4 only. Never touch `~/Documents/ChatGPT/zaic` or any other project, and never write into Antigravity's folder.
- Start of every session: disk audit (SC203 only; keep evidence via GitHub/Kaggle/Drive before deleting anything). Hard stop if free disk < 50 GB after cleanup.
- All compute on Kaggle with the 8 approved group accounts; the Mac only orchestrates (edit, package, hash, metadata, AST/py_compile, render docs). Compute is unlimited by the user (no project quota caps), but read real quota before every GPU launch; at most 2 GPU and 5 CPU sessions per account. Never print or commit tokens/keys; never change dataset sharing or publish anything.
- No human listening, ever. Labels are automatic.
- Official test set and panel192: description only; never used to choose a method; official-test evaluation only once at G4 with F8 approval (still blank).
- Never redo DONE items; numbers come from files, not memory. Commit results, launches and real state changes only; about one commit per 15–30 minutes; never commit "still running".
- 3 attempts per job for our own code failures; platform failures and session-limit cancellations do not count but are logged. No resubmission of a ref that already has a QUEUED/RUNNING/COMPLETE version.
- Pre-approval (user 11-11): you may change the main direction yourself only if you are confident, have checked it thoroughly, it passes the gates, and the evidence is written first.
- Hard stops: STOP file; disk < 50 GB; non-SC203 work; publishing or sending anything outside the repo; a second PR or a merge; deleting evidence without a verified backup; official-test evaluation without F8.
