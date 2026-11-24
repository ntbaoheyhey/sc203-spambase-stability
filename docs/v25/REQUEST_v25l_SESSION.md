# CODEX PROMPT v25l: NEW SESSION from pushed `d21078804a` — finish the ears freeze (M1) today, then M2, Phase A and R1

Written 2026-11-17 ~08:15 VN (Tue) by Claude (project director/reviewer). You (Codex) execute.
This is a fresh session. `docs/v25/REQUEST_v25j.md`, `docs/v25/REQUEST_v25j_FOCUS.md` and `docs/v25/REQUEST_v25k_RESUME.md` all stay in force. This prompt adds the state at `d21078804a`, a concrete plan to make the M1 freeze, and what R1 must say about the stereo group and the seed floor. Where they conflict, this prompt wins until R1 is delivered.

**First action:** save this text verbatim as `docs/v25/REQUEST_v25l_SESSION.md`. Commit it together with your first real state change (the reconcile in §2), not as a commit of its own.

**Resuming.** If the session is cut, the user pastes THIS SAME TEXT, or this one line:
`Tiếp tục v25l: đọc docs/v25/REQUEST_v25l_SESSION.md, docs/v25/REQUEST_v25k_RESUME.md và docs/v25/STATE.md, làm tiếp ngay, không hỏi lại.`
Either one means: work now. After any context compaction, follow the compaction rule of v25k §0: re-open these files and continue in the same turn. Never reply "đang chờ".

Language: team docs in Vietnamese with normal spacing between words. In chat, separate "đã kiểm" from "giả định". Never claim that something ran if it did not. VN = UTC+7.

---

## 0. Why a new session

Your last session ended at `d21078804a` (17/11 01:30 VN) with a handoff after a stop request. The CPU dispatcher (PID 28295, 48-hour watch) and the Kaggle jobs were left running. That stop request is over: pasting this prompt means work now and keep working (v25j §1). Only a root `STOP` file or a hard stop ends the run.

---

## 1. State at `d21078804a` (Claude read it on GitHub at 08:00 VN; re-check every RUNNING job)

All statuses come from your manifests and STATE.md as last written (≈ 01:30 VN). Treat them as "giả định" until you poll Kaggle again; about 6.5 hours have passed.

**Ears (M1, freeze today 17/11 23:59 VN).**
- The nine full40 origin jobs E1–E9 hit the 12-hour session limit (CANCEL_ACKNOWLEDGED). Sources finished per code: E1 9, E2 18, E3 14, E4 20, E5 15, E6 18, E7 19, E8 19, E9 19 of 40. Checkpoints are preserved.
- Missing-source continuations (12-hour session limit each):

| Code | Owner(s) | RUNNING | PREPARED | COMPLETE |
|---|---|---|---|---|
| E1 | lquangnhtt | 5 (started 21:10–23:09 VN 16/11) | 0 | 0 |
| E2 | lquangnhtt | 0 | **5 (not started: lquangnhtt's 5 CPU slots are held by E1)** | 0 |
| E3 | cementtttt, mnhcutephoomaique, tietietie, tnpham1710, vientaifjs | 6 | 1 | 0 |
| E4 | same | 5 | 0 | 2 |
| E5 | same | 6 | 0 | 1 |
| E6 | same | 2 | 4 | 1 |
| E7 | same | 1 | 6 | 0 |
| E8 | same | 2 | 5 | 0 |
| E9 | same | 2 | 3 | 2 |

- E2m full40 COMPLETE: primary DSP passed; the ViSQOL second ear failed on Cv (AUC 0.6181). No adopted pair yet, vocal or no-vocal.
- Observed shard times so far: 40 minutes to 1 h 45 min for the completed E3–E9 shards; E1/E2 shards are budgeted at 12 h.

**Main risk for M1 (verified from the table).** E2 has not started. If it waits for E1 (E1 may run until ≈ 11:10 VN) and then needs most of a 12-hour session, it ends around 23:00 VN, right at the freeze. lquangnhtt's 14 Phase A score shards wait behind both, so Phase A on that account slips to 18/11.

**W3 (192 panel): DONE.** 192 sources, 96/96 per domain, 6 groups × 32, 16 repeats with 2,960 identical values.

**Phase A.** Inference and runtime 62 × 64 done. 28 configs analysed: O00, five seeds, 15 OFAT configs, 8/40 joint. Scoring shards: 44 COMPLETE, 5 RUNNING, 39 PREPARED. Your forecast: aajayagh done ≈ 17/11 12:30 VN, lquangnhtt ≈ 18/11 04:50 VN. H-A5 FALSIFIED (precision is not negligible: VAE FP16 raises FAD by +0.146); H-A7 NOT_CONFIRMED (input normalisation increases level error). Guidance is the largest OFAT effect so far (guidance 4.5: ΔPQ −0.63, ΔViSQOL −0.70); steps 5–100 barely move any metric.

**R1.** Draft PDF 6 main pages / 13 total, not delivered. Registry 34,956 rows / 7 CSV. `docs/v25/CHAT_OUTBOX.md` still does not exist.

---

## 2. Reconcile (≤ 20 minutes)

1. STOP check, disk audit (SC203 locations only; last value 342.9 GB free), one dated line in DISK_AUDIT.md. `git status`; commit anything collected but uncommitted (path-specific add); `git pull --ff-only`.
2. Dispatcher: confirm PID 28295 is alive, is the SC203 CPU dispatcher in the right worktree, and is the only one. If it is dead (for example the Mac slept), restart exactly one with the same queue and rules. Record the PID and receipt.
3. Poll every RUNNING job in §1 by its exact `kernel_ref` (read-only status API). Collect every finished job (hash-verify, registry rows) before doing anything else. Apply the v25k no-duplicate rule: read the Kaggle status of a `kernel_ref` before any submission; never resubmit something that already has a QUEUED, RUNNING or COMPLETE version.
4. Replace STATE.md (≤ 20 lines). Add one line to RECONCILE.md for this session.

---

## 3. M1 ears: make the freeze (top priority today)

**3.1 Get E2 moving now.** The M1 milestone beats Phase A for slots (v25j §4 "GPU priority" rule). Do these in order, and stop at the first that works:
- (a) If any E1 continuation shard has finished, the dispatcher should start E2 shards in the freed slots. Check that it does.
- (b) Run E2 continuation shards in **GPU-accelerator sessions on lquangnhtt** (up to 2; read real quota first). The accelerator stays unused; the code, inputs, image, runtime lock and gates stay exactly the same. Record `session_type` in each manifest. Before using records from such a session, compare one source that also exists in a CPU-session record (same code, same source, same arm). Identical records pass. Any difference means: keep the records separate, log it in BLOCKED.md, and do not merge them.
- (c) Use the same GPU-session route on the other owners for the PREPARED E6–E9 shards that have not started by 12:00 VN.
- Do not move ear inputs to new accounts (no new transport), and do not change shard sizes, codes, versions or thresholds.

**3.2 Aggregate as each code completes.** As soon as a code's union reaches 40/40 sources with matching hashes, run its full40 aggregate on Kaggle CPU with the existing aggregate package (no AUC summed across shards). Apply the gates unchanged: AUC (medium) ≥ 0.85, swap ≥ 0.90, identical and harmless false alarms ≤ 10% on both C and Cv, and an independent second ear that also passes.

**3.3 Freeze rule.**
- At **17/11 23:59 VN**, freeze every code that has its full40 aggregate. Write `outputs/v25/provenance/m1_freeze.json` and MACHINE_LISTENING_VALIDATION.md.
- v25j allows one slip of at most 12 hours if M2 is not put at risk. Use it only for codes whose union is still running at 23:59. **Hard final cut: 18/11 11:59 VN.** Codes still incomplete then are recorded as UNVALIDATED, with their coverage n/40 and present = NA. Report raw shard counts as coverage only, never as validation.
- Zero adopted pairs is an acceptable, honest outcome; the fallback is already decided. Do not add ear families, versions or second ears after this prompt.

**3.4 Note for the report (fact, not a rule change).** Every code's second ear is the same ViSQOL-headroom family, and on E2m that family failed on Cv (AUC 0.6181). If the same happens for E1–E9, write plainly in R1 that the detectors found a strong primary signal but no independent confirmation, so the error groups are reported descriptively.

---

## 4. M2 taxonomy (19/11 23:59 VN)

Right after `m1_freeze.json`: W2 presence/attribution (input / codec / generator) only for adopted ears; otherwise W4 descriptive tables with present = NA. At most 3 error groups by the locked rule; fewer is fine and must be said plainly.

---

## 5. Phase A (cut-off 19/11 18:00 VN)

- Keep the dispatcher draining the 39 PREPARED score shards. aajayagh continues as forecast; lquangnhtt's 14 shards start after E1/E2 release slots. If the lquangnhtt forecast passes 18/11 18:00 VN, run its score shards in lquangnhtt GPU-accelerator sessions after E2 no longer needs them (same identity check as in v25k §3.3 on one already-COMPLETE shard).
- Analyse in batches: remaining OFAT (O05, O09–O12 if not done, O19), then joint. fANOVA/PED-ANOVA only if 40/40 joint are scored before the cut-off; otherwise report the joint configs as descriptive and say importance is pending.
- **Seed floor wording (important).** The five-seed floor is 0 for every metric because SonicMaster inference is deterministic. Phase R found that the pinned `inference_flow` starts the Euler update from the encoded latent; its random latent initialisation is commented out, so seeds 0–4 give identical audio. In R1, say this plainly: seeds have no effect in this implementation; the seed floor is therefore not a noise estimate; the uncertainty that matters is the source-bootstrap CI. Do not describe effects as "above seed noise" without this sentence.

---

## 6. R1 mentor report (hard deadline 20/11 23:59 VN)

Keep the FOCUS §4 format: main body ≤ 8 pages, plain Vietnamese, the mentor's order (a)–(e), no internal codes in the main text, normal spacing. Write what does not depend on pending results now. Add these two points, which come from verified W3 data:

**6.1 The stereo group (section d).** On the 192 panel, SonicMaster beats VAE-only on all five metrics overall, and in 5 of 6 input groups. The stereo group is the exception: S − V Mel-SSIM −0.047 [−0.051, −0.043], ViSQOL −0.149 [−0.172, −0.129], KL×1000 +0.145 [+0.118, +0.174], in 32/32 sources and in both vocal and no-vocal. Explain it as follows:
- Mel-SSIM and KL are computed on the mono downmix (`scripts/v16/upstream_runtime.py`, `wave.mean(1)`). The CLAP embedding behind FAD is also mono (`scripts/v20/metric_runtime.py`). ViSQOL and PQ behave the same way in the data: the stereo-degraded input scores like the clean reference (Mel-SSIM 1.000, KL 0.000, ViSQOL 4.732, FAD 0.025). These metrics cannot see a stereo error or its repair.
- SonicMaster does repair the stereo image. With the official SonicMaster stereo attribute (|Side/Mid ratio − clean|; `stereo_energy_ratio` in the vendored evaluation script), the error is 0.492 for the input and for VAE-only, 0.143 for SonicMaster (32/32 sources improved, S − V −0.348 [−0.402, −0.299]), and 0.010 for clean-through-VAE.
- On the mono metrics, SonicMaster sits at the codec ceiling in this group (S − Cv ViSQOL +0.045 [+0.023, +0.068]). The "loss" against VAE-only is the fixed codec cost, visible here only because the input was already near-perfect in mono.
- Report the stereo attribute error as the primary metric for this group. This is a description of TEST data and selects nothing.
- Hypothesis, not tested: VAE-only scores above clean-through-VAE (ViSQOL 4.165 vs 3.971) because the stereo degradation narrows the image, so the codec spends its capacity on Mid. This can be checked later with signed Side/Mid on TRAIN (after R1, not now).

**6.2 Generator gap beyond the codec (section c, attribution).** S − Cv on the 192 panel is negative in 5 of 6 groups. It is largest in reverb (ViSQOL −0.261) and multi-degradation (−0.290), and S reaches the codec ceiling only in the stereo group. Use this table in the input / codec / generator attribution, marked descriptive.

Every taxonomy table caption keeps the FOCUS sentence on automatic labels. The TA section gets the Phase A results (guidance as the largest effect, steps negligible, VAE FP16 affects FAD only, input normalisation worsens PQ, ViSQOL, Mel-SSIM and FAD) with the seed-floor wording of §5.

---

## 7. Frozen until R1 is delivered (unchanged)

No new method pilots or candidates work. W5: collect only. K1 closed. No new transport or infrastructure, except the GPU-session route in §3.1 and §5, which reuses existing packages.

## 8. Rules that stay (short list; details in REQUEST_v25j.md and REQUEST.md)

- SC203 only. Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, PR #4 draft. Never touch `~/Documents/ChatGPT/zaic` or any other project. Orchestration interpreter `.qa/v15-remote/bin/python`. Keep the 5 legacy files untouched.
- All compute on Kaggle with the 8 group accounts; the Mac only orchestrates. Compute is unlimited by the user (no project quota caps), but read real quota before every GPU launch; at most 2 GPU and 5 CPU sessions per account. Never print or commit tokens or keys. Never change dataset sharing or make anything public.
- No human listening, ever. Labels are automatic; never write "heard", "sounds", "audible" or "perceived" about our results.
- The official test set, including the 192 panel, is description-only. Phase T only with F8, which is still blank.
- Never redo DONE items. Numbers come from files, not memory. Commit results, launches and real state changes only; at most about one commit per 15–30 minutes; do not commit "still running".
- Attempts: 3 per job for our code failures; platform failures and session-limit cancellations do not count but are logged.
- Hard stops: STOP file; disk < 50 GB after cleanup; non-SC203 work; publishing or sending anything outside the repo; a second PR or a merge; deleting evidence without a verified backup; official-test evaluation without F8.

## 9. Reporting

Create `docs/v25/CHAT_OUTBOX.md` (newest on top) at the M1 freeze, with ≤ 10 lines in Vietnamese (đã kiểm vs giả định): adopted ears, coverage per code, what R1 will say. Add entries at M2, at the Phase A cut-off and when R1 is pushed. Send a chat message only at the v25j §9 end conditions. After R1 is pushed, continue with the v25j paper track (G1 by 30/11) in the same turn.
