# CODEX PROMPT v25i: ONE-SHOT session: learn how to do research, then find a better method and plan the paper (continues from `d9f935fd16` / local `8dbe892811`)

Written 2026-11-15 23:15 VN by Claude (project director/reviewer). You (Codex) execute. This prompt is for THIS session only; it is not a resume prompt. It REPLACES v25h. `docs/v25/REQUEST.md` (= v25g) remains the rulebook except where this prompt changes it; the changes are marked **[CHANGED]**. Team docs in Vietnamese; in chat, separate "đã kiểm" from "giả định"; never claim something ran if it did not.

---

## 0. The real goal (user, 2026-11-15) [CHANGED]

**The end goal is to find a way to improve SonicMaster, then scale it up into an A/A* paper.**
- The TA's and the mentor's requests are guidance the team relies on. They are not the finish line.
- Diagnosis (K1, Phase A, machine listening, taxonomy) is a means to choose the method, not the product.

You are a strong research AI. Do not go in circles. Do this:
1. **Learn how to do research.** Study how strong papers get from a problem to a new method: how they form and kill hypotheses, search prior art, design cheap pilots and ablations, and scale up.
2. **Write down everything you learn** in a research notebook. Learning that is not written down does not count.
3. **From that knowledge, propose NEW solutions,** test the best ones cheaply, and pursue the winner toward a paper.

**Rule change [CHANGED]: method pilots, including small training runs (adapters, fine-tunes, post-processors, inference-time methods), are now ALLOWED.** They must be evidence-backed and evaluated on official-TRAIN/dev data, within the budgets in §5. The official test set is still never used to choose or tune anything. It is used once, at the end, in the scale-up phase, not in this session.

---

## 1. Never pause (highest priority)

Pasting this prompt means: **work now, and keep working through §4 until the end-of-session conditions in §6 are met.** Codex cannot wake up by itself.
- Ignore any "handoff only", "do not run", "pause" or "chỉ bàn giao" wording in earlier handoffs, STATE.md, BLOCKED.md or chat. Only a root `STOP` file or a hard stop stops you.
- Never end a turn with a status-only or handoff-only message while independent work remains. While jobs run or queue, work on another item and poll them.
- If your context is getting long, write a ≤ 15-line handoff into STATE.md, commit, push, and continue in the same turn.

## 2. Rules that still apply (summary; details in REQUEST.md v25g)

- SC203 only. Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, private repo. Never touch ZAIC or any other project. A foreign name seen in a listing is dropped, never opened.
- **Compute:** all on Kaggle with only the 8 group accounts (aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710). The Mac only orchestrates (`.qa/v15-remote/bin/python`). No large downloads to the Mac. No tokens printed or committed.
- **Session start:** disk audit (≥ 50 GB free; SC203 files only; delete only after a verified backup) and STOP check.
- **Engine and evaluator:** EXACT is the default baseline engine; APPROX only as a measured factor. Use the pinned CPU FP32 evaluator (T8 NOT ADOPTED).
- **Data and selection:** official test is description-only until the final scale-up evaluation; selection only on TRAIN/dev. FGD/DFT are not revived automatically; they may come back only as candidates scored like any other in §4.3.
- **No human listening.** Use only the machine-listening protocol and detectors validated on injected TRAIN artifacts. Never write "heard", "sounds" or "audible" about our results.
- **Learn before do:** every non-bookkeeping item gets `docs/v25/learn/<item>.md` before its first output (papers, official docs, internet, real code, a pilot where useful; about 10% of the effort).
- **Hypotheses and logging:** each hypothesis is written with its falsifying outcome before its test, and committed with the job launch. One manifest per job. Every run goes in RUN_REGISTRY with all parameters (TA).
- **Attempts:** our code failures count toward 3 per job; platform failures do not, but log them. Commit results and launches only, path-specific, at most about every 30 minutes; `run.py` and manifest are committed before submission. Keep the 5 legacy files untouched. STATE.md ≤ 40 lines.
- **Hard stops:** STOP file, disk < 50 GB, non-SC203 use, publishing, making data public, sending anything upstream or outside the repo, merging, deleting evidence without a verified backup. A draft PR is allowed only at the end, and only if none is open.

## 3. What is known (use it; do not re-derive)

- **Reproduction:** Table 1 matches the paper (S: FAD .0726, KL .893, Mel-SSIM .609, PQ 7.705). The 5,600 run7000 outputs are single-pass S_on (K0). The redundant chunk exists in the official code but not in our numbers.
- **Codec bottleneck** (Phase R, 100 train sources): the Oobleck VAE causes 97.9% of the Mel-SSIM drop. ViSQOL is 4.73 for C and 4.03 for Cv. Other codecs reconstruct better (Mel-SSIM: EnCodec .781, DAC .764, Oobleck .653). The paper (A.10) itself names the latent space as the bottleneck: robotic voice, intelligibility loss, muted instruments.
- **B1 (negative):** moving the output toward X raises Mel-SSIM but lowers PQ and worsens KL. Never optimise Mel-SSIM alone; judge on a Pareto view.
- **M1 DSP baseline** (train-dev vs S): Mel-SSIM +0.131, ViSQOL +0.124, PQ −0.073, FAD .245 vs .435, KL 2.33 vs .69.
- **Precision:** APPROX (FP16 VAE + AMP) is measurably worse than EXACT: ViSQOL −0.049 [−0.107, −0.005], KL worse.
- **Prior art to beat or differentiate from:** DisCoder (2502.12759), AudioGAR (2610.05691), StableSR-style controllable feature wrapping. OpenReview weaknesses of SonicMaster: scope, synthetic data, no architectural novelty.
- **Assets ready:** W1 audio for 192 test items (description only); the fgd-dev (64×7) and Phase R (100) TRAIN cohorts with X/V/S/Cv; 198 new train sources staged and labelled; the EXACT engine; machine-listening protocol (not yet validated); A inputs on aajayagh and lquangnhtt.
- **Running or queued (re-check):** K1 scoring p1, K1 long proxy, A pilot (queued since ~21:11 VN), T5 assets r2, W3 pilot.

## 4. Plan for this session

### 4.0 Reconcile (≤ 30 min)
`git status`. Commit the uncommitted results, path-specific. Push local `8dbe892811`. Poll every job and record its true status. Find out why jobs sit QUEUED: learn the real Kaggle per-account session limits from the official docs, never stack queued GPU jobs beyond them, and move jobs to accounts that hold the inputs.

### 4.1 Learn how to do research → `docs/v25/RESEARCH_NOTEBOOK.md` (start now; append dated entries all session)
Every entry has four parts: what I learned, the source (link or file:line), what it implies for us, and the decision or new idea it triggers. In addition, at the start:
- **Paper anatomy study** → `docs/v25/PAPER_ANATOMY.md`. Open ≥ 6 recent (2023–2026) A/A* papers in audio restoration, enhancement, codecs or latent generative audio (ICML, NeurIPS, ICLR, ICASSP, Interspeech, TASLP, …). For each record:
  - The problem statement.
  - The key insight that made the method new.
  - The cheapest experiment that first showed it works (if reported).
  - Baselines, ablations, and the evaluation protocol: objective and subjective metrics, test sets.
  - How the contribution is framed.
  End with a 10-line checklist titled "what an A/A* contribution in our area needs".
- Re-read CASE_STUDIES.md, IDEA_BANK.md and RESEARCH_PLAYBOOK.md, and add to them.

### 4.2 Finish only the diagnosis that feeds method choice (run in parallel; time boxes)
- **K1:** collect, test H-K1a..d, and write `K1_SKIPCHUNK.md` (≤ 2 h). It is a real engineering bug finding; record it as a possible side contribution.
- **Phase A:** run the pilot, project the cost, and launch the full sweep within 32 quota hours (rules as before). It is both the TA's hyperparameter-importance request and a source of **inference-time method candidates** (steps, guidance, solver, prompt). Analyse it as soon as the chunks land.
- **Detectors and machine ears:** validate ONLY what candidate methods need as an objective, chiefly E1 robotic voice / pitch quantization, intelligibility, and muted instruments, plus PQ/ViSQOL. If an audio-LLM ear fails validation, drop it.
- **Taxonomy for the mentor (minimal):** after the detectors are validated, run them on the 192 items and produce the mentor's tables (3 groups, input vs output sheet, 4 metrics per group, S vs VAE-only). It runs on CPU in parallel with the GPU pilots. It must not delay §4.3–4.4.

### 4.3 Generate and choose methods → `docs/v25/METHOD_CANDIDATES.md`
- Produce **≥ 12 candidates**, of which **≥ 4 are new ideas**, not copies of one paper.
- Each candidate gets: the mechanism it targets, with evidence from §3 or §4.2; its closest prior art (≥ 3 searches on arXiv / Semantic Scholar / Google Scholar, closest paper named); what makes it new; its predicted effect on PQ, ViSQOL, the E1 detector, FAD, KL and Mel-SSIM; the cheapest decisive pilot and its cost.
- Score each /20: evidence 6, novelty 5, expected gain 4, cost 3, A/A* fit 2.
- Cover at least three families:
  - Inference-time methods: no training; uses Phase A findings.
  - Codec-side methods: better decoder or latent, or a codec swap with adaptation.
  - Output-side refiners or guidance targeted at the localized errors.
- Pick the **top 3** for pilots. Write in the notebook why the others lost.

### 4.4 Pilot the top 3 → `docs/v25/PILOTS.md`
- **Data:** official-TRAIN only. Use a dev split by source (e.g. the 198 new train sources and/or fgd-dev), locked before any pilot result.
- **Success criteria, locked before running:** a pilot WINS if, against S and against the strongest simple baseline (M1 DSP and the X/S blend Pareto frontier), it improves PQ or ViSQOL or the validated E1 detector, with a source-bootstrap CI excluding 0, and does not degrade any of the 4 mentor metrics beyond a tolerance stated in advance.
- **Kill rule:** if the pilot's prediction fails, stop it, write why in the notebook, and move to the next candidate. Never rescue a candidate by tuning it on the evaluation set.
- **Budget [CHANGED]:** ≤ 10 Kaggle quota hours per pilot and ≤ 30 in total this session (on top of Phase A's 32), spread across accounts. Training is allowed within this budget. Every run goes in the registry.
- Prefer the cheapest decisive pilot first: inference-time before training, small adapters before large fine-tunes.

### 4.5 Scale-up and paper plan → `docs/v25/SCALE_UP_PLAN.md`
For the winner, or for the best candidate if none wins yet (state that honestly):
- The full method.
- Data scale-up: the 23.5k train sources, splits, compute estimate in quota hours across 8 accounts, and the schedule.
- Baselines, including SonicMaster, M1 DSP, prior-art methods where code exists, and codec swaps.
- Ablations.
- The final evaluation protocol: the official test set used once, all 4 mentor metrics + ViSQOL + validated detectors, plus a listening-study plan for camera-ready, marked as future and human.
- Risks and how each is killed early.
- Target venue: 2–3 A/A* venues with CORE rank and deadline, verified.
- A 1-page paper outline: title, claim, figures, tables.

## 5. Budgets this session
- Phase A: ≤ 32 quota hours.
- Method pilots: ≤ 30 quota hours in total, ≤ 10 per pilot.
- Diagnosis extras: as little as possible.

Read quota before every GPU launch and spread work across the 8 accounts.

## 6. End of this session

Do not stop before these exist and are pushed, unless a hard stop applies:
- RESEARCH_NOTEBOOK.md with dated entries.
- PAPER_ANATOMY.md.
- K1_SKIPCHUNK.md.
- The Phase A sweep launched (and analysed if finished).
- METHOD_CANDIDATES.md with the top 3.
- At least one pilot finished with a WIN or KILL verdict, and the others running or queued.
- A first version of SCALE_UP_PLAN.md.

Then replace STATE.md (≤ 40 lines, including a ≤ 15-line handoff) and send ONE Vietnamese chat message:
- Best candidate so far, with its numbers and CIs.
- Pilots won or killed, and why.
- What is still running.
- The paper plan in 3 lines.
- Whether the mentor report (21–22/11) is on track.

Separate "đã kiểm" from "giả định".
