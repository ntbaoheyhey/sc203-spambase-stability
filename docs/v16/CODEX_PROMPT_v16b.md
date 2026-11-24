# CODEX PROMPT v16b: keep v16 alive until all 5 B1 steps are done (follow-up to v16, from `de9eccb`)

Paste this into the **same** Codex chat that ran v16, or into a new chat together with `docs/v16/HANDOFF_v16_POST_FINAL_Z.md`. Every v16 rule still applies:
- branch `research-v5-panel` only, PR #4 stays a draft, no merge/publish/contact;
- only `aajayagh`/`lquangnhtt`, tokens never printed;
- gate 58 T4-h;
- STOP file respected;
- the seven win criteria are unchanged;
- selection happens on official val only.

The human has already approved the KL/PQ/lag amendment; do not ask again.

## 0. Why this prompt exists
Codex has no self-wake mechanism. If this chat turn ends, nothing checks the two running processes or starts the next step. You will therefore build a **watcher** that runs outside the chat, and a **resume path** that brings Codex back. You then keep working in this chat in bounded polling cycles until the end condition in Section 5.

State at 2026-11-09 13:22Z (from `HANDOFF_v16_POST_FINAL_Z.md`):
- the fixed B1 scorer (PID 92227) is at 1387/1400;
- the final-availability validation continuation (PID 80957, child 81306) is at 111/150 candidate indexes;
- there is no final selection, no freeze and no B1 verdict;
- 93 GiB is free; the ledger is 35.4955 T4-h.

## 1. Remaining work, in dependency order (do not reorder)
| Step | What | Starts when | Who may start it |
|---|---|---|---|
| S1 | Fixed B1 scoring finishes 1400/1400 with a controller completion receipt | already running | nobody; just observe |
| S2 | `b1_official_analysis.py` (all 23 groups, source bootstrap, Holm 4600, target guards, FAD, fidelity budget, lag strata), then review figures | S1 receipt = complete | **watcher may auto-launch** (deterministic, committed script, no choices) |
| S3 | The final validation comparison finishes 150/150; official selection + importance (fANOVA/PED-ANOVA), compared with the supplemental analysis | already running | nobody; just observe. On exit, Codex diagnoses |
| S4 | If the outcome is NO_NONTRIVIAL_SELECTION: report it, **no freeze, no selected test**. Otherwise: commit selection/runtime/importance, then `FROZEN_SELECTION_v16.json`, then **one** selected-test pass | S3 done **and** S1 done, plus a fresh storage preflight | **Codex only, never the watcher** |
| S5 | Update B1_TEST_REPORT, FIDELITY_BUDGET, the paper sections + review receipts, and a new `REPORT_v16_complete.md` + `ACCEPTANCE_v16_complete.json`. Keep the cutoff Final Z files unchanged | S2 (+S4 if applicable) | Codex |

The B1 verdict is written only from the complete S2 output (and S4 if it exists). Never draw it from partial cohorts.

## 2. Build the watcher (≤30 min; commit it)
Create `tools/v16_watch.sh` (or `.py`) and start it with `nohup … &`. Wrap it in `caffeinate -dimsu` so the Mac does not sleep. Every **10 minutes** it must:

1. Check `STOP`. If it exists, write its status and exit without launching anything.
2. Check that PIDs 92227, 80957 and 81306 are alive, read their progress counters and receipts, and check free disk. Append one JSON line to `outputs/v16_*/watch/status.jsonl` (UTC time, counts, alive flags, free GiB) and overwrite `docs/v16/WATCH_STATUS.md` with a 10-line human-readable summary.
3. **S1 → S2 auto-launch:** when the fixed controller's completion receipt says complete and no S2 intent exists:
   - write an intent;
   - launch S2 exactly as in HANDOFF step 2 (`.qa/v14-device`, `PYTHONPATH=scripts/v16:src`), detached, with its log in `local-only/`;
   - record its PID.

   Launch it at most **once**. If an S2 intent already exists, never relaunch, even if S2 failed: leave it for Codex.
4. **Event flag:** whenever any of these happens, create `docs/v16/watch/WAKE_CODEX_<event>_<UTC>` (an empty file plus a JSON reason):
   - a watched process exits, normally or not;
   - S2 finishes;
   - progress stalls (no counter change for 45 min while the process is alive);
   - disk falls below 20 GiB.
5. **Optional push wake (verify first, default off):** if `codex exec --help` on this Mac shows a non-interactive mode, then on each new WAKE flag run `codex exec` with the short resume prompt in Section 4, once per flag, logged, and never in parallel with a live Codex session holding the repo lock. Write `tools/v16_watch_PUSH_TEST.md` showing whether a test invocation actually worked. If it does not work, keep it off. The pull flags plus the human resume prompt then remain the mechanism.
6. Every 60 minutes: `git add` only the watch status files, commit `docs(v16): watch status <UTC>`, and push. Use a lock file so it never commits while Codex is committing.
7. The watcher **never** creates selections, freezes, test scores, report conclusions or GPU launches, and never kills processes.

Test the watcher before relying on it:
- with a fake PID and a fake completion receipt in a temp dir, it must launch a dummy S2 exactly once;
- it must refuse a second launch;
- it must honour STOP.

Commit the test receipts.

## 3. Your own loop in this chat (do not end the turn early)
Repeat this cycle until Section 5 holds:
1. Read `WATCH_STATUS.md`, `status.jsonl` and any new WAKE flags.
2. Act on what is due:
   - S2 output appears → review it (figures, every group, the 7 criteria table) and write the B1 verdict exactly per the locked rules;
   - S3 exits → diagnose the actual receipt. A known recoverable condition gets one documented continuation, never a replay of a lost metric call. A new error gets diagnosed before anything else. Then do S4 per its branch;
   - stall or crash → diagnose; never blind-retry.
3. If nothing is due, sleep in bounded chunks of ≤9 minutes per shell call (to stay under the tool timeout) and re-check. Use waiting time for useful non-blocking work:
   - prepare S5 report/paper templates that read numbers from the result files (no hand-typed numbers);
   - prepare the lag-strata and per-degradation figure scripts;
   - tidy the listening-kit README.
4. Semantic handoff `docs/v16/HANDOFF_v16b.md` + commit/push every ≤60 min, and update the PR #4 body (draft stays draft).

If the chat is about to end (context or session limit), first write the handoff, make sure the watcher is alive, and print the Section 4 resume prompt as your last message.

## 4. Resume prompt (also save it to `docs/v16/RESUME_v16b.txt`)
> Resume SC203 v16b. Read docs/v16/HANDOFF_v16b.md, docs/v16/WATCH_STATUS.md and any docs/v16/watch/WAKE_CODEX_* flags, then continue Section 3 of CODEX_PROMPT_v16b until Section 5 holds. Do not duplicate running PIDs; verify the watcher is alive and restart it only if dead (it must never re-launch S2 if an S2 intent exists).

## 5. End condition (only then stop the watcher and write the final message)
All of the following:
- S1 complete;
- S2 complete and reviewed;
- S3 complete;
- S4 resolved: either NO_NONTRIVIAL_SELECTION is reported, or a freeze plus one selected test is done and reviewed;
- S5 committed and pushed, with `ACCEPTANCE_v16_complete.json` (A1–A20 re-evaluated honestly, with the old FAILs kept as history);
- the watcher stopped cleanly, with its final status committed.

Final chat message, in Vietnamese and short:
- the B1 verdict against the 7 criteria, with key numbers and CIs (All + the strongest/weakest degradation types);
- the selection outcome;
- whether B1 beats the additive residual λ=1;
- what failed or is unavailable;
- the next step suggested by the evidence (e.g. B1-route, B2, or C-hybrid);
- the ledger.

## 6. Do not
- Do not peek at partial B1 numbers to "preview" a verdict, or to choose anything.
- Do not use the 140 confirmation or any official-test sample for selection.
- Do not change criteria, tolerances or the comparator set. Do not drop hard samples.
- Do not start B1-learned/B2 GPU training in v16b. The research-readiness gate is 14/21 FAIL; only propose it in the final report.
- Do not commit absolute paths (`<absolute local path>`). In handoffs, links must be repo-relative.
