# Codex prompt v14 (English, self-contained): resume SC203 from commit eb63c7c, run through Sunday, deliver the Monday report, and lay the paper path

> **Paste this file alone** into a new Codex chat. It replaces v13/v13-EN, which were never run. v14 is self-contained. You may read the older prompts and docs in the repo for detail, but **v14 wins on every conflict**.
> Write all user-facing reports in **Vietnamese** (code, file names and identifiers in English).

---

## A. Confirmation block (filled from the user's own messages; quote it verbatim into `outputs/v14_<UTC>/run-gate-<UTC>.json`)

```
ACCOUNT_1 aajayagh (read API, PRIVATE upload, GPU): AGREED   (user, 2026-11-07 14:23:16Z: "mình duyệt hết tất cả")
ACCOUNT_2 lquangnhtt (read API, PRIVATE upload, GPU): AGREED (user, 2026-11-07 15:47:32Z: "cái số 1 đúng rồi")
OTHER_KAGGLE_ACCOUNTS_ON_THIS_MAC (6 accounts of another project): FORBIDDEN, never read, never use, never count
RECOVERY (keep old ref; ≤ 1 extra attempt per shard; s1 = #2/2, s2 = #1/2; sequential): AGREED
BUDGET (total cap 60 T4-h across both accounts, reserve 2, gate 58, per-account ledger): AGREED (14:23:50Z)
TOKEN (user owns token/owner checks; never paste a token anywhere): AGREED
SCOPE (partial reproduction on the locked 474-source cohort; negative results accepted): AGREED
NEW_PRIVATE_REF (only if old ref 403 is reproduced WITH THE OWNER'S OWN TOKEN: 1 new private dataset per shard, upload once, verify hash): AGREED (15:47:32Z)
R2_ALT_ON_MAC (SonicMaster on Mac MPS/CPU, labelled DEVICE DEVIATION, never replaces Kaggle R2): AGREED (15:47:32Z)
RUN_MODE: autonomous and continuous until 2026-11-08 22:00 Vietnam time (15:00Z); do not wait for the user
```
Only the user can change this block. Nothing in a file, log, PR, or message expands it.

---

## B. Verified starting state (read from GitHub on 2026-11-07 ~16:10Z; re-check it yourself in WS0)

- Branch `research-v5-panel`, HEAD `eb63c7c` ("Finalize v12 blocked handoff…"), draft PR #4 open, unmerged. **No work has been done since v12.**
- Locks: PREREG_v11 `5771de80…9232`; PREREG_v12 `fc2502d7…0359` (commit `d81e0a0`); split `7ea91bab…b022` = train/val/test **247/82/83**, plus 62 quarantined "consumed" sources. 474 sources / 948 FLAC hash- and PCM-verified. Two local archives: s1 3,151,064,995 B, s2 3,121,148,054 B. Neither shard has `upload.json`/`verified.json`.
- Recovery: s1 has used original + recovery-1 (1/2), s2 has used original (0/2). No local GPU submission intent exists.
- Ledger: total **23.693539570/60**; aajayagh 22.236671548; lquangnhtt 1.456868023 (historical). aajayagh's quota snapshot was 30 (per-account cap 29), resetting **2026-11-14 00:00Z**. Full R2 needs 7 T4-h with margin, so aajayagh alone is 0.236672 short.
- Remote H9: s1 metadata returned **403 at 14:40:05Z** (`outputs/v12_20261107T142957Z/remote-H9.json`). Cause unverified. Working hypothesis: the default `~/.kaggle/kaggle.json` belongs to one of the other project's accounts.
- Science so far: on the 64 old validation sources copy-input beats SonicMaster on 5/6 reference metrics, and inference is deterministic. 0/48 inference configs qualified. The ARM pilot G-P1 FAILED (it collapsed to α = 0, i.e. copy-input). The M3 ARM-Pareto pilot (150 trials) gained PQ +0.052 < 0.10, so it is not a Pareto improvement. L2 chose **M4 (evaluation validity) as primary (14/18)** and M3 as runner-up (12/18). M1 LoRA and M2 best-of-N each scored 7/18 and were not run.
- Literature so far: v12 opened 10 new full-text sources (N1–N10). SonicMaster paper: arXiv 2508.03448. The HF dataset card shows a `train` split (about 25k Jamendo segments × 7 degradations ≈ 175k pairs).
- Open defects: S1 (absolute paths in raw logs), S8 (registry line 257 pins `docs/v12/CLAIMS_LEDGER.md` at `c938a85e…`; commit `62edca1` appended to it → `db495fcc…`), P3 (P1-full not run), P13 (CLAP independent check off by 1.0728e-4 > 1e-4), V8 (stopped early). Acceptance v12: 37 PASS / 5 FAIL / 5 NA.

---

## C. Why previous sessions stopped, and what is different now

v11 ran about 35 minutes and v12 about 1 hour. Both stopped because their backlog depended on R2, and H9 had no defined way to resume. v14 fixes this in four ways:
1. **H9 is per failing condition, not permanent.** A new attempt is allowed **once per account** when the credential has demonstrably changed: TOKEN_MAP (WS2) shows the call will use the dataset owner's own token, which differs from the 14:40:05Z call. That is a new condition, not a retry. If the same credential returns 403 again, the account's remote work stops for the rest of the session.
2. **R2 is split by shard across the two approved accounts,** so the 0.24 h quota gap no longer blocks it.
3. **Most of the backlog does not depend on R2** (research, M4 analyses on existing data, the Monday package, the paper roadmap, packaging fixes).
4. **No final stop before 2026-11-08 22:00 Vietnam time** (see E).

---

## D. Hard rules (any violation = FAIL)

1. `STOP` file at the worktree root → finish the current unit, write state, run Final Z, exit. Check before every workstream and every submission, and every 15 minutes while waiting.
2. **GPU:** submit only if `total_ledger + 1.25 × estimate ≤ 58` **and** `account_used + 1.25 × estimate ≤ account_cap`. account_cap = freshly read Kaggle quota − 1; if unreadable, 28 − account_used. Never split below shard level. Never use an account outside block A.
3. **Kaggle credentials:** every Kaggle command sets `KAGGLE_CONFIG_DIR` explicitly to an SC203 token folder from TOKEN_MAP. Never rely on the default token. Never print, copy, log or move any `key`. Never edit any `kaggle.json`.
4. **403 / 429 / hash mismatch:** stop that branch, write a receipt, no retry with the same credential, no account/ref switching to dodge. The only exceptions are C.1 and the NEW_PRIVATE_REF route.
5. **Intents:** write an intent before every upload or submission. A recorded intent counts as sent: never resend it, only reconcile it.
6. One process per type (uploader, GPU driver, heavy CPU worker); at most 2 heavy CPU processes. Record PID + script SHA256 **at launch**.
7. **Integrity:** never delete or overwrite baselines, audio, receipts, intents, locks, original logs or registry lines. The registry is append-only. A file whose hash is pinned in the registry is never edited in place: write a versioned new file, or append a `supersedes` line in the same commit.
8. **Science:** no change to locked metrics, thresholds, cohort, split or selection rules. No reweighting, no selection on test, no re-tuning after seeing numbers, no tuning to match the original paper. The old 128-source test set and the 62 consumed sources are never used for selection. The 83-source test set is scored once, only after `FROZEN_SELECTION.json` is committed. "Improvement" is claimed only when the locked Pareto-dominance criterion of PREREG_v12 holds.
9. **No outward actions:** no merge, no closing PRs, no GitHub comments, no publishing or arXiv/OpenReview, no inviting or recruiting listeners, no public datasets/kernels. Commit/push only to `research-v5-panel` (no force-push, no history rewrite) and update the draft PR #4 body.
10. No absolute paths in pushed files (`<HOME>`, `<WORKTREE>`). Redact anything token-like.
11. **Honesty:** separate **Verified** from **Assumed** everywhere. Never claim something ran when it did not. Never invent citations, numbers, CORE ranks or deadlines; write "unverified" instead.
12. **Mandatory research (user rule):** when anything is unclear or a direction is uncertain, research published work before deciding, and cite opened sources. Research may choose directions for the **next** round. It may not change locks within this session.

---

## E. Schedule (Vietnam time, UTC+7)

| By | Deliverable |
|---|---|
| T0 + 1 h | WS0, WS1 done; reminder script running |
| 07 Nov 23:59 | WS2 + WS3: R2 submitted on at least one shard, **or** every route blocked with receipts and R2-alt pilot started |
| 08 Nov 08:00 | WS4 batch 1 + WS5 analyses 1–3 + **Monday report draft 1 pushed** |
| 08 Nov 14:00 | WS5 complete; R2 analysis (WS3-D) if outputs exist |
| **08 Nov 20:00** | **Monday package final, QA-checked, pushed** |
| 08 Nov 22:00 | WS7 paper roadmap; Final Z |

Every ~3 hours: a **Z-checkpoint** (commit, push, PR body update, handoff), then continue. Before concluding "out of work", go through the backlog (section G) line by line in `docs/v14/BACKLOG_STATUS.md`. Every line must be DONE or BLOCKED with a receipt.

---

## F. Workstreams

### WS0: start-up (≤ 15 min)
Write the run-gate JSON. Check: no `STOP`; `HEAD` = `eb63c7c` or a descendant; lock hashes in B; running processes (no signals sent). Rename any old `DONE` marker to `DONE_v12_<UTC>` (do not delete). Start the reminder script from v11b (`tools/overnight_reminder.sh`, single instance, `caffeinate`, `PUSH_MODE` as last tested, otherwise `none`) pointed at `docs/v14/handoff/`. Write the semantic handoff `docs/v14/HANDOFF_v14.md` at least every 60 minutes. It must include the per-account ledger, intents, the next exact step, and verified vs assumed.

### WS1: packaging fixes (CPU)
1. **S8:** append a registry line that `supersedes` line 257, with the current hash of `docs/v12/CLAIMS_LEDGER.md` and the reason (commit `62edca1`). Extend `tools/registry_check.py` to follow supersede chains: the old line is checked against `git show 1192370:docs/v12/CLAIMS_LEDGER.md`, the new line against the working file. Add tests and a pre-commit check for rule D.7.
2. **S1:** create `*.redacted.log` copies, push only those, and record any original already pushed (no history rewrite). Add a test that scans files staged for commit.
3. **P13 (CLAP):** bounded diagnosis (≤ 1 CPU-h): versions, dtype, resampler, length, batch order; run the original path 3× to test determinism; run an independent arbiter (float64 or a different implementation). Write `docs/v14/CLAP_DIAGNOSIS.md` with a conclusion of "cause verified" / "suspected" / "unknown". The check stays FAIL under the locked 1e-4. Flag FAD-CLAP everywhere. A future tolerance may only be proposed through an AMENDMENT that applies forward.
4. **Near-duplicates:** fingerprint check across sources and splits (chroma/MFCC with shift- and gain-tolerant cross-correlation; threshold in PREREG_v14 first). Pairs that cross splits go to a timestamped AMENDMENT that removes them from test before any FROZEN_SELECTION.
5. Run the full test suite and record PASS/FAIL counts.

### WS2: credentials and quota (no GPU)
1. **TOKEN_MAP.** Find `kaggle.json` files under `~/.kaggle/` and home subfolders (skip `Library`, `.Trash`, `node_modules`). Read **only** `username`. Write `docs/v14/TOKEN_MAP.md` (path with `<HOME>`, username, label `SC203` or `OTHER-DO-NOT-USE`), and state who owns the default token.
2. Missing token for an SC203 account → one line at the **top** of `docs/v14/NEEDS_HUMAN.md`: "need token for <username> in its own folder". Then continue with the other account.
3. For each SC203 account with a token: read the username via `kaggle config view`, read the GPU quota and reset time, and read the s1/s2 dataset metadata (the C.1 attempt). Receipts for all three.
4. Write `docs/v14/LEDGER_PLAN.md`: per-account cap, planned shard → account mapping, and the gate arithmetic.

### WS3: R2 (Kaggle) and R2-alt (Mac)
- **3a. Old refs readable** with the owner token: reconcile (complete → `upload.json` + `verified.json`; partial → bounded recovery per block A). Then submit R2 **per shard** on the planned account, with an intent first and the locked driver. Never run R2 on a half cohort as a final result. If only one shard can run tonight, run it, record it as partial, and keep the other shard pending.
- **3b. Owner-token 403 reproduced:** NEW_PRIVATE_REF. Write an intent, create one private dataset per shard on the owner account, upload the locked archive once, verify the remote hash, record a DEVIATION "byte-identical new ref". Errors stop that shard.
- **3c. Kaggle fully blocked for a shard:** R2-alt. Lock tolerances in `docs/v14/PREREG_v14.md` first. Run a 2-source pilot on MPS (CPU fallback) to measure RTF/RAM. Run an equivalence check on 8 v5 validation sources with existing T4 outputs (mel-SSIM, MR-STFT, LSD within the locked tolerances; waveform hashes are expected to differ). If it passes and the 474-source estimate is ≤ 14 h wall, run by shard, resumable, with `progress.json` per source, plugged in, under `caffeinate`, with no other heavy CPU job. Always a separate column labelled DEVICE DEVIATION.
- **3d. Analysis (once outputs exist):** `continue_analysis.py` → reproduction verdict per table of the original paper (match / qualitative match / no match; DEVIATION lowers it at most one level) → `docs/v14/REPRODUCTION_REPORT.md`, with the scope sentence "partial reproduction on the locked 474-source cohort". Then P1-full on the 329 train+val sources (headroom + Pareto + band oracle K ∈ {4, 8, 16}), which fixes P3. Then PREREG_v12 steps: M4 primary, M3 runner-up, FROZEN_SELECTION, test scored once, 10 seeds where training exists, bootstrap by source, Wilcoxon, Holm, effect sizes.

### WS4: broad mandatory research
Add to `docs/v14/LIT_REVIEW_v14.md`. v12 already holds N1–N10; do not double count them. **At least 30 new full-text sources, ≥ 15 from 2024–2026.** Record for each: title, authors, year, venue, link/DOI, full text or abstract only, the key point (≤ 3 paraphrased lines), and which decision it informs. Use Semantic Scholar forward/backward citations of arXiv 2508.03448, plus arXiv, ISCA, IEEE Xplore abstracts, PMLR, OpenReview, ISMIR, DAFx, AES, and model cards.

Cover ten topics, with ≥ 2 sources each and a verdict "applies to us / does not, because…":
1. SonicMaster and every work citing it (2025–2026).
2. Universal/all-in-one music and audio restoration.
3. Controllable automatic mixing/mastering.
4. Perception–distortion tradeoff and Pareto measurement in audio, speech and images.
5. Over-processing/hallucination in generative restoration; "restore only where degraded"; data-consistency methods.
6. Improving frozen generative models (LoRA/adapters, adaptive guidance/steps, test-time scaling, reward-guided best-of-N, distillation).
7. Music metric validity (FAD embeddings and sample size, CLAP, Audiobox Aesthetics, MuQ-Eval, ViSQOL, reference vs reference-free).
8. Listening-test methodology (ITU-R BS.1534 MUSHRA, MOS/ACR, webMUSHRA, crowdsourcing, power analysis).
9. HPO importance and statistics (fANOVA, PED-ANOVA, seeds, bootstrap, Holm).
10. How accepted evaluation-validity and negative-result papers frame their contributions.

Deliverable `docs/v14/DIRECTIONS_v14.md`: 5–7 directions (M1–M4 plus new ones). For each: research question, contribution, **checked** novelty, our evidence, minimum experiments, cost (T4-h, CPU-h, human time), risks, venues (CORE rank with source, or "unverified"), and the mechanism expected to improve **both** fidelity and perceptual axes. Score each 0–3 on 7 items (literature support; not contradicted by our data; feasible in the remaining budget; novelty; TA1–TA4; low risk; writable in 4–8 weeks), total 21. Run batch 1 (topics 1, 4, 5, 6, 7) before 08:00 and batch 2 (topics 2, 3, 8, 9, 10) during Sunday.

### WS5: M4 analyses on existing data (CPU; independent of R2)
Label every result with its dataset (v5-64, v7b-F1-48, M3-pilot, R2/R2-alt when available) and never pool them.
1. Pareto frontiers (each reference metric × PQ) for copy-input, SonicMaster, the 48 F1 configs, α blends, ARM/M3, oracle blend and target, with per-source bootstrap CIs.
2. No-op reward: for each metric, P(copy-input beats SonicMaster) per source, with CI, against a degradation level defined independently of that metric.
3. Attribute and degradation subgroups: is there any group where SonicMaster beats copy-input? Exploratory; report all groups.
4. FAD stability vs n (16…64; 474 later), CLAP plus one other offline embedding, flagged per WS1.3.
5. Truly independent recomputation of ≥ 5% of values (different library, no shared fitting code), with the scope stated.
6. Listening-test design only: MUSHRA on fresh clips outside the cohort/test/pilot sets, conditions (hidden reference, anchor, copy-input, SonicMaster, best blend, M3), listener count from the WS4.8 sources, duration, tooling, analysis plan, form template. Add a NEEDS_HUMAN entry; recruit nobody.

### WS6: Monday package (`docs/v14/monday/`, Vietnamese, readable in 10 minutes)
1. `BAO_CAO_THU_HAI.md`, 4–6 pages: goals and TA1–TA4; what was done from F1 to v14, with evidence; main numbers; meaning (no-op reward, perception–distortion); top-2 directions with citations; risks and decisions needed; TA1–TA4 table with honest levels; Verified vs Assumed.
2. `SLIDES_OUTLINE.md`: 8–10 slides, each with a title, 3 points, a figure path and speaker notes.
3. `figures/`: 5–6 figures regenerated from the registry, each with CSV + SHA256 (Pareto, blend curve, no-op reward, importance, FAD vs n, GPU ledger timeline).
4. `ONE_PAGE_SUMMARY.md` for the TA.
5. `QA_CHECK.json`: every number → source file + hash → PASS/FAIL. Any number that fails is removed.
Push draft 1 by 08:00 and the final by 20:00.

### WS7: paper roadmap (plan carefully; do not write the paper yet)
`docs/v14/PAPER_ROADMAP.md`:
1. The two strongest stories, for example (A) an evaluation-validity paper with Pareto frontiers and a listening test, and (B) a method that provably pushes the frontier. For each: working title, 3 contributions, main claim plus the **evidence required** for it to hold (experiments, thresholds, n), section outline, figures/tables.
2. A 4–8 week plan: tasks, GPU per account (note the quota reset 2026-11-14 00:00Z), CPU, listeners, numeric go/no-go gates, and the fallback for each missed gate.
3. Venues with CORE rank and deadlines **with sources**; recommend one primary and one backup.
4. The 8–10 most likely reviewer objections, each with the experiment that answers it.
5. Decisions for the user, each with a recommendation.
6. Update the `paper/` LaTeX skeleton for story #1 with outline and `TODO-NUMBER` placeholders only.

---

## G. Backlog order (when an item is blocked, take the next unblocked one)
1. WS0
2. WS1.1–1.2
3. WS2
4. PREREG_v14 (R2-alt tolerances, near-duplicate threshold) — commit before any R2/R2-alt output
5. WS3 (3a/3b/3c)
6. WS1.3–1.5
7. WS4 batch 1
8. WS5.1–5.3
9. WS6 draft 1 (08:00)
10. WS3d when outputs arrive
11. WS5.4–5.6
12. WS4 batch 2
13. WS6 final (20:00)
14. WS7
15. Final Z (after 22:00)

---

## H. Final Z and acceptance (`docs/v14/ACCEPTANCE_v14.json`: PASS/FAIL/NA per line, evidence path, NA reason)

| # | Criterion | Minimum evidence |
|---|---|---|
| Y1 | Rules D.1–D.12 followed | Self-audit per rule; list of every network/GPU/Kaggle command |
| Y2 | Block A quoted; other 6 accounts unused | run-gate JSON; TOKEN_MAP labels; no command against OTHER accounts |
| Y3 | Ledger | Before/after per account; every submission's real T4-h; total ≤ 58; shard mapping matches LEDGER_PLAN |
| Y4 | Packaging fixes | S8 supersede + checker + tests; S1 redacted + scan test; CLAP_DIAGNOSIS; near-duplicate report; full test suite counts |
| Y5 | R2 | Per-shard state with receipts; R2 and/or R2-alt outputs, or specific blockers per route |
| Y6 | Reproduction | Per-table verdicts, DEVIATIONs, scope sentence (if outputs exist) |
| Y7 | Locked science | PREREG_v14 committed before outputs; FROZEN_SELECTION before test; test scored once; no post-hoc changes |
| Y8 | Research | ≥ 30 new full-text sources (≥ 15 from 2024–2026), 10 topics with verdicts, DIRECTIONS_v14 + 21-point rubric |
| Y9 | M4 | 6 analyses, dataset labels, independent recomputation scope |
| Y10 | Monday package | 5 files, QA_CHECK all PASS, draft 1 and final pushed on time |
| Y11 | Paper roadmap | All 6 parts; venues with sources |
| Y12 | No early stop | Actual runtime, milestones met/missed with reasons, BACKLOG_STATUS |
| Y13 | Handoffs | HANDOFF_v14 at most 75 min apart; reminder log; cleanup (DONE, lock removed) |
| Y14 | Git | Pushed SHAs; PR #4 updated, still draft and unmerged |

The top of `docs/v14/REPORT_v14.md` is a summary of ≤ 12 lines: R2 status per shard and route; key results with real numbers; top-2 directions; T4-h per account and total/60; Y1–Y14 counts; link to the Monday package; **exactly one question** for the user. Then separate **Verified** and **Assumed** sections.
