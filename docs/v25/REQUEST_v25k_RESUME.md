# CODEX PROMPT v25k: RESUME NOW after context compaction (continues v25j + FOCUS from pushed `0c7bc8e`)

Written 2026-11-16 ~17:15 VN by Claude (project director/reviewer). You (Codex) execute.
This prompt does NOT replace `docs/v25/REQUEST_v25j.md` or `docs/v25/REQUEST_v25j_FOCUS.md`. Both stay in force. This prompt adds (1) a live reconcile without duplicates, (2) the exact job picture at `0c7bc8e`, (3) a rule that stops you from idling after a context compaction. Where they conflict, this prompt wins until R1 is delivered.

**First action:** save this text verbatim as `docs/v25/REQUEST_v25k_RESUME.md`. Commit it together with your first real state change (the reconcile in §2), not as a commit of its own.

**Resuming.** If your session is cut again, the user pastes THIS SAME TEXT, or this one line: `Tiếp tục v25k: đọc docs/v25/REQUEST_v25k_RESUME.md và docs/v25/STATE.md, làm tiếp ngay, không hỏi lại.` Either one means: work now.

Language: team docs in Vietnamese with normal spacing between words. In chat, separate "đã kiểm" from "giả định". Never claim that something ran if it did not. Time zone: VN = UTC+7.

---

## 0. Why this prompt exists: you stopped again

Your last commit was `0c7bc8e` at 16:15 VN (09:15Z). After the automatic context compaction you wrote: "Đã nhận ngữ cảnh. Tôi chờ yêu cầu tiếp tục; chưa chạy thêm lệnh hay thay đổi job/dispatcher." That reply ended your turn while 21 Kaggle jobs were running and 65 scoring jobs were waiting. That is exactly what v25j §1 forbids.

**Compaction rule (new, highest priority after hard stops).** If you notice that your context was summarised or compacted, or you cannot remember what you were doing:
1. Do NOT reply in chat. Do NOT say you are waiting.
2. Open `docs/v25/REQUEST_v25k_RESUME.md`, `docs/v25/STATE.md`, `docs/v25/MILESTONES.md` and continue from the first unfinished step in §2–§5 below, in the same turn.
3. Before you write any chat message, ask yourself: "Is this one of the three end conditions in v25j §9 (run DONE, only F8 left, hard stop)?" If not, do not send it. Write it in STATE.md instead and keep working.

Never pause. A soft blocker goes to BLOCKED.md with the alternative you chose, and you move to the next item.

---

## 1. State at `0c7bc8e` (Claude read it on GitHub at 17:00 VN; re-check every RUNNING job)

Statuses below are from the job manifests as you last wrote them (last poll ≈ 16:14 VN). They are "giả định" until you poll Kaggle again.

| Track | Job(s) | Status at `0c7bc8e` | Started (UTC) | Session timeout | Ends at the latest (VN) |
|---|---|---|---|---|---|
| Ears full40 (M1) | `ear-pair-e1..e5-v2-r1` on lquangnhtt | RUNNING | 01:38–02:42Z | 12 h | 20:38–21:42 VN today |
| Ears full40 (M1) | `ear-pair-e6..e9-v2-tnpham1710-r1` | RUNNING | 03:03Z | 12 h | ≈ 22:04 VN today |
| E2m full36 (M1) | `ear-pair-e2m-full-p0..p5-r1` (cementtttt, tietietie, vientaifjs, tnpham1710, mnhcutephoomaique ×2) | RUNNING | 07:14–07:22Z | 5 h | ≈ 19:14–19:22 VN today |
| W3 aggregate (192 panel) | `w3-aggregate-full-r2` on tietietie | RUNNING (pinned-reference FAD) | 08:13Z | 4 h | ≈ 19:13 VN today |
| Phase A scoring | aajayagh: p08-score-p8, p10-score-p11..p14 | RUNNING (5) | 08:34–09:04Z | 3 h | ≈ 18:30–19:00 VN today |
| Phase A scoring | aajayagh 51 + lquangnhtt 14 score shards | PREPARED (65, not submitted) | — | 3 h each | — |
| Phase A scoring | 17 score shards | COMPLETE | — | — | — |
| Phase A analysis | O00 + 8 joint (J01, J02, J09, J11, J16, J20, J34, J39) | COMPLETE | — | — | — |

Other verified facts at `0c7bc8e`:
- Phase A inference is complete: 62 configs × 64 TRAIN sources, 13/13 allocations COMPLETE. Runtime 62/62 analysed. Only 9 of 62 configs are analysed; OFAT (O01–O21) vs O00 and the seed floor (seeds 0–4) are not done; fANOVA waits for 40/40 joint.
- O00 (64 sources): PQ 7.869, ViSQOL 3.917, FAD 0.321. No joint config beats O00 on all three so far. This is descriptive only.
- Ears: `adopted_ears = []`; no adopted pair for vocal or no-vocal. M1 and M2 are AT RISK in your own MILESTONES.md.
- Dispatchers per STATE.md: CPU dispatcher PID `42642` on the Mac, GPU dispatcher none. Whether PID 42642 is still alive is **unknown** (giả định).
- Mentor PDF draft exists (6 main pages / 13 total), with gaps.
- `docs/v25/CHAT_OUTBOX.md` does not exist yet.

**Slot picture (why Phase A is slow).** Phase A audio lives only on aajayagh and lquangnhtt, and Kaggle allows 5 CPU sessions per account. aajayagh's 5 slots are all scoring. lquangnhtt's 5 slots are all held by ears e1–e5, so its 14 score shards cannot start until those ears end (≈ 21:40 VN). Score shards take about 1–1.9 h each.

**Forecast if the CPU dispatcher keeps running:** aajayagh 56 shards / 5 slots ≈ 11 waves ≈ 17 h, so done around 10:00 VN on 17/11; lquangnhtt done around 03:00 VN on 17/11. That is well before the Phase A cut-off (19/11 18:00 VN). **If the dispatcher is dead, nothing moves.** This is the single most important thing to check.

---

## 2. Live reconcile without duplicates (do this first, ≤ 20 minutes)

1. Check for a root `STOP` file. Disk audit (SC203 locations only, ≥ 50 GB free), one dated section in DISK_AUDIT.md. `git status`; commit anything collected but uncommitted (path-specific `git add`); `git pull --ff-only`.
2. **Dispatcher.** Check whether PID 42642 is alive and is the SC203 CPU dispatcher (command line, working directory). Check there is no second dispatcher of the same kind.
   - Alive: leave it running. Do not start another.
   - Dead: restart exactly one CPU dispatcher on the same locked packages, same queue, same rules (≤ 5 CPU sessions per account, collect → hash-verify → registry → submit next on the same owner), with a watch long enough to drain the queue (e.g. 48 h). Record the new PID and the restart receipt.
3. **Poll every job in the §1 table** with the read-only Kaggle status API by its `kernel_ref`. Write the true status in each manifest. Collect every finished job (hash-verify, registry rows) within 30 minutes of finishing.
4. **No-duplicate rule (applies to every submission from now on).** Before submitting any kernel, read the Kaggle status of that exact `kernel_ref`. If a version is QUEUED, RUNNING or COMPLETE, do not submit; poll or collect it instead. A manifest that says PREPARED but whose kernel already has a version on Kaggle is fixed in the manifest, not resubmitted.
5. Replace STATE.md (≤ 20 readable lines) and add **one** line to RECONCILE.md for this session. Stop writing a "Tiếp tục" entry every 10 minutes (RECONCILE.md has 13 identical ones from today). One entry per session, plus one when a status really changes.

---

## 3. What to do, in order, until R1 is delivered (FOCUS order unchanged)

### 3.1 Ears (M1) — freeze Tue 17/11 23:59 VN
- The jobs end between 19:00 and 22:00 VN tonight. Plan to be collecting then.
- **Timeout risk.** The full40 ear jobs have run 6–8 h of a 12 h session. Check now, from each job's code and its remote log or output listing, whether it writes checkpoints or partial results as it goes. If a job hits the session limit without a final result: collect what it wrote, and run one missing-only continuation from those checkpoints (same code, same inputs, same gates; it counts as a new attempt only if our code failed). If it wrote nothing, record that in BLOCKED.md and do the continuation by source shards across free accounts (sirvesta128 has no SC203 jobs running; cementtttt, vientaifjs, tietietie have free CPU slots).
- As each ear lands, apply the existing gates unchanged: AUC (medium strength) ≥ 0.85, swap ≥ 0.90, false alarms on identical/harmless controls ≤ 10%, on both C and Cv. An ear is adopted for a code only with an independent second ear that also passes. No new ear families, versions, Qwen/ASR redesigns or threshold changes.
- At the freeze, write MACHINE_LISTENING_VALIDATION.md with the honest result. Zero or one adopted pair is an acceptable outcome; the fallback (present = NA, descriptive only) is already decided.

### 3.2 W3 metrics on the 192 panel and W2 attribution (M2) — Thu 19/11 23:59 VN
- Collect `w3-aggregate-full-r2` (expected by ≈ 19:13 VN). If it fails again, follow the BLOCKED.md remedy already written (evaluator unchanged, parity tolerance 1e-6 unchanged); do not relax parity.
- Run W2 presence/attribution (input / codec / generator) only for ears adopted at the freeze. Everything else: descriptive tables with present = NA.
- At most 3 error groups by the locked rule. Fewer is acceptable and must be stated plainly.

### 3.3 Phase A (TA request) — cut-off Wed 19/11 18:00 VN
- Keep the CPU dispatcher draining the 65 PREPARED score shards. If the dispatcher can reorder its queue without new code, put shards that contain OFAT configs and the seed-replicate configs first, so the OFAT-vs-O00 table and the seed floor are ready early. If reordering needs new tooling, keep the current order.
- Run the existing CPU analysis package in batches as configs become fully scored (not one Kaggle analysis job per config). Order: seed floor → OFAT effects vs O00 against that floor → joint descriptive → fANOVA/PED-ANOVA only if 40/40 joint are scored before the cut-off.
- Write the forecast (shards left, slots, expected finish time in VN) in MILESTONES.md each time you poll.
- **Conditional lever (only if the forecast says scoring will finish after 18/11 18:00 VN):** you may run the same locked score package in GPU-accelerator sessions on aajayagh and lquangnhtt (accelerator unused; the pinned CPU FP32 evaluator and image unchanged), at most 2 per account, after checking real quota. Before using any such result, re-score one already-COMPLETE shard this way and confirm per-item values match within the existing parity tolerance. Record `session_type` in the manifest. Do not move Phase A audio to other accounts.

### 3.4 Mentor report R1 — hard deadline Fri 20/11 23:59 VN
While jobs run, write the parts that do not depend on pending results, in the FOCUS §4 format (main body ≤ 8 pages, plain Vietnamese, mentor's order, no internal codes in the main text, normal spacing between words):
- (b) the 192 balanced samples (design, cells, repeats);
- (e) the paper's own limitations (camera-ready A.10) and the OpenReview summary, marked "chưa xác minh lại trực tiếp" because OpenReview is behind a browser check;
- the TA section: run registry, runtime table (62/62 done), Phase A design and the numbers so far, venue check.
Fill (a), (c) and (d) as ears, W2 and W3 land. Every taxonomy table caption carries the FOCUS sentence on automatic labels.

### 3.5 Frozen until R1 is delivered (unchanged)
No new method pilots or candidates work. W5: collect only. K1 closed. No new transport or infra work unless one of the three tracks is blocked by it.

---

## 4. Rhythm while jobs run

- Poll running jobs about every 20–30 minutes, between writing tasks. Do not commit "still running".
- Commit when a result, a launch, a collection or a real status change lands; about one commit per 15–30 minutes at most otherwise.
- Expected events tonight (VN): 18:30–19:00 five Phase A shards end and the dispatcher submits the next ones; ≈ 19:15 W3 aggregate and the six E2m shards; 20:40–22:05 the nine full40 ear jobs, which frees lquangnhtt for its 14 score shards. Be collecting at each.

## 5. Rules that stay (short list; details in REQUEST_v25j.md and REQUEST.md)

- SC203 only. Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, PR #4 draft. Never touch `~/Documents/ChatGPT/zaic` or any other project. Orchestration interpreter `.qa/v15-remote/bin/python`. Keep the 5 legacy files untouched.
- All compute on Kaggle with the 8 group accounts; the Mac only orchestrates. Kaggle compute is unlimited by the user (no project quota caps), but read real quota before every GPU launch, ≤ 2 GPU sessions per account, ≤ 5 CPU sessions per account. Never print or commit tokens or keys. Never change dataset sharing or make anything public.
- No human listening, ever. Labels are automatic; never write "heard", "sounds", "audible" or "perceived" about our results.
- The official test set (including the 192 panel) is description-only. Nothing is fitted, tuned, thresholded or selected on it. Phase T only with F8 (still blank).
- Never redo DONE items. Numbers come from files, not memory. Re-read STATE.md after any compaction, any gap > 15 minutes and before any GPU spend.
- Attempts: 3 per job for our code failures; platform failures do not count but are logged.
- Hard stops: STOP file; disk < 50 GB after cleanup; non-SC203 work; publishing or sending anything outside the repo; opening a second PR or merging; deleting evidence without a verified backup; official-test evaluation without F8.

## 6. Reporting

- Create `docs/v25/CHAT_OUTBOX.md` (newest on top) when M1 is frozen, with a ≤ 10-line Vietnamese entry (đã kiểm vs giả định). Add an entry at M2, at the Phase A cut-off and when R1 is pushed.
- A chat message ends your turn, so send one only at the v25j §9 end conditions. After R1 is pushed, write the 5-line summary in CHAT_OUTBOX.md and continue with the v25j paper track (G1 by 30/11) in the same turn.
