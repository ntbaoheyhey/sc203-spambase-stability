# Codex prompt v15 (English, self-contained): resume from 6f1df45. Unblock R2 for real, close CLAP P13 with a clean metric version, build a deploy-ready listening kit, add a second model, and move toward the paper

> **Paste this file alone** into a new Codex chat. It supersedes v14 on every conflict. Prompts v11–v14 and their docs in the repo are background only.
> Write all user-facing reports in **Vietnamese** (code, file names and identifiers in English).
> **Do not modify the delivered Monday package** (`docs/v14/monday/`, `output/pdf/sc203_monday_v14_final.pdf`). New results go into a separate addendum (WS8).

---

## A. Confirmation block (quote verbatim into `outputs/v15_<UTC>/run-gate-<UTC>.json`)

Everything below except the last two fields was approved earlier by the user in writing (07 Nov 2026, 14:23:16Z, 14:23:50Z, 15:47:32Z). The last two fields are new and **must be filled in by the user before pasting**. A blank field, or anything other than `AGREED`, means **no**.

```
ACCOUNT_1 aajayagh (read API, PRIVATE upload, GPU): AGREED
ACCOUNT_2 lquangnhtt (read API, PRIVATE upload, GPU): AGREED
OTHER_KAGGLE_ACCOUNTS_ON_THIS_MAC (6, another project): FORBIDDEN — never read, use or count
RECOVERY (old refs; ≤1 extra attempt per shard; sequential): AGREED
BUDGET (total cap 60 T4-h over both accounts, reserve 2, gate 58, per-account cap = fresh quota − 1): AGREED
SCOPE (partial reproduction on the locked 474-source cohort; negative results accepted): AGREED
NEW_PRIVATE_REF (one new private dataset per shard, byte-identical locked archive, upload once, verify hash): AGREED
R2_ALT_ON_MAC (labelled DEVICE DEVIATION, never replaces Kaggle R2): AGREED
RUN_MODE: autonomous, continuous until 2026-11-09 07:00 Vietnam time (2026-11-09 00:00Z)

S1_CREATE_ONE_MORE_ATTEMPT (after reconciling the TypeError, at most ONE more dataset-create call for s1, only if no s1 dataset exists server-side): ______
MPS_FLOAT32_POSITIONAL_EMBEDDING (R2-alt only: cast the float64 positional embedding to float32 on MPS, locked in PREREG_v15, must pass 8/8 equivalence vs T4): ______
```

**Clarification of the existing approval (not a new permission):** `ACCOUNT_2 … PRIVATE upload` + `NEW_PRIVATE_REF` already allow uploading the **locally stored, hash-locked s2 archive** to a new **private** dataset owned by `lquangnhtt`. The v14 reading ("archive belongs to aajayagh, so cross-account access is needed") was too conservative. Only the old *remote ref* belongs to aajayagh. The local bytes are the project's locked artefact.

---

## B. Verified starting state (read from GitHub on 2026-11-07 ~23:45Z; re-check in WS0)

- Branch `research-v5-panel`, HEAD `6f1df45`, draft PR #4 open and unmerged. Monday package committed in `8b874b6`: 6-page PDF, QA 266/266 PASS, 299 tests PASS. Acceptance v14: Y1–Y14 = 10 PASS / 3 FAIL / 1 NA (Y1 history inventory, Y12 early stop, Y13 handoff cadence).
- Locks unchanged: PREREG_v11 `5771de80…`, PREREG_v12 `fc2502d7…`, split `7ea91bab…` (247/82/83, 62 quarantined). 474 sources / 948 FLAC verified. Archives: s1 3,151,064,995 B; s2 3,121,148,054 B.
- **R2 routes (from `docs/v14/REPRODUCTION_REPORT.md`, receipts under `outputs/v14_20261107T161546Z/`):**
  - s1 old ref: owner-token 403 (verified, final).
  - s1 new private ref: blob upload HTTP 200, then dataset **create raised TypeError**. The intent is consumed. Whether a dataset exists server-side is **unknown**.
  - s2 on lquangnhtt: was marked blocked for "no access to aajayagh's archive". See the clarification in A.
  - Mac MPS: positional embedding is float64, which MPS does not support.
  - Mac CPU: 2-source pilot within tolerance; full run estimated at 26.937 h > 14 h. Only 2/8 equivalence samples were run.
- Ledger: aajayagh 22.236672, lquangnhtt 1.456868, total 23.693540/60, gate 58. Both per-account caps were 29 from the v14 quota snapshot. Quotas reset 2026-11-14 00:00Z. Plan: about 3.5 T4-h per shard (2.8 × 1.25).
- CLAP P13: maximum deviation 1.0728e-4 > 1e-4 between the CPU recompute and the **T4 cache**. CPU is bitwise deterministic over 3 runs; two CPU paths agree exactly; the float64 arbiter still differs from T4 by 1.0768e-4. Suspected cause: GPU numerics (unverified).
- Science (64-source validation only, v5/F1/M3 reuse the same sources): copy-input beats SonicMaster per source on mel-SSIM 64/64, LSD 53/64, MR-STFT 48/64, SI-SDR 47/64; PQ only 28/64. PQ: copy 7.6885, SonicMaster 7.7808, M3 7.8332 (gain 0.0524 < 0.10). F1 0/48. FAD ranking flips between CLAP and MFCC (MFCC diagnostic only). Directions: M4 18/21 (primary), M3 13/21. Literature: 32 new sources (22 from 2024–2026), with v12's N1–N10 counted before that.
- Listening: design only (`docs/v14/LISTENING_DESIGN.md`), about 36 listeners × 24 clips planned, variance pilot required before N is locked.

---

## C. Why sessions keep stopping early, and the fix

Four sessions in a row (v11–v14) ended after 0.5–1.5 h because the backlog ran dry while R2 was blocked. v15 fixes this in three ways: (1) R2 now has concrete, approved routes (WS2); (2) the backlog has substantial work that does not need R2 (WS3–WS7: CPU FAD-CLAP, second model, listening kit with real SonicMaster outputs, M3 band oracle on validation, more research); (3) **no Final Z before 2026-11-09 07:00 Vietnam time**. "Out of work" requires every backlog line to be DONE or BLOCKED with a receipt in `docs/v15/BACKLOG_STATUS.md`, re-checked line by line.

---

## D. Hard rules (any violation = FAIL)

1. `STOP` file → finish the current unit, write state, run Final Z, exit. Check before every workstream and submission, and every 15 minutes while waiting.
2. GPU: submit only if `total + 1.25 × estimate ≤ 58` **and** `account_used + 1.25 × estimate ≤ fresh_quota − 1`. Never split below shard level. Never use accounts outside A.
3. Every Kaggle command sets `KAGGLE_CONFIG_DIR` explicitly to the SC203 token folder from `docs/v14/TOKEN_MAP.md`. Never print, copy or log a `key`. Never edit any `kaggle.json`.
4. 403 / 429 / hash mismatch: stop that branch, write a receipt, no retry with the same credential and call. Exceptions only as written in A and WS2.
5. Write an intent before every upload, create or submission. A recorded intent counts as sent: reconcile it, never resend it.
6. One process per type; at most 2 heavy CPU jobs (R2-alt counts as 2). Record PID + script SHA256 at launch.
7. Integrity: never delete or overwrite baselines, audio, receipts, intents, locks, original logs, registry lines, or the v14 Monday package. Registry append-only; pinned files are never edited in place (version a new file, or append `supersedes` in the same commit).
8. Science: no change to locked metrics, thresholds, cohort, split or selection rules; no reweighting; no selection on test; no re-tuning after seeing numbers; no tuning to match the paper. New metric versions or tolerances apply **prospectively only**, through PREREG_v15 committed **before** computing them. The old 128 test set and the 62 consumed sources are never used for selection. Test-83 is scored once, only after `FROZEN_SELECTION.json` is committed. "Improvement" only under the locked Pareto-dominance criterion (PREREG_v12).
9. No merge, no PR close, no GitHub comments, no publishing, no public datasets/kernels, no contacting or recruiting anyone. Commit/push only `research-v5-panel` (no force-push, no history rewrite) and update the draft PR #4 body.
10. No absolute paths in pushed files; redact token-like strings.
11. Separate **Verified** and **Assumed** everywhere. Never claim something ran when it did not. Never invent sources, numbers, ranks or deadlines.
12. Mandatory research: when anything is unclear or a direction is uncertain, research published work first and cite opened sources. Research may change the **next** round's plan, never this session's locks.

---

## E. Schedule (Vietnam time)

| By | Deliverable |
|---|---|
| T0 + 1 h | WS0; PREREG_v15 committed; WS1 started |
| Sun 08 Nov 12:00 | WS2: each shard either submitted on Kaggle, or every route BLOCKED with receipts; R2-alt decision made |
| Sun 08 Nov 18:00 | WS3 (CPU FAD-CLAP v2 + independent check) and WS5 listening kit done |
| **Sun 08 Nov 21:00** | **WS8 Monday addendum pushed** (only if there are new verified results; otherwise a one-line "no change" note) |
| Mon 09 Nov 07:00 | WS4, WS6, WS7 as far as possible; R2 analysis if outputs exist; Final Z |

Every ~3 h: Z-checkpoint (commit, push, PR body, `docs/v15/HANDOFF_v15.md` with per-account ledger, intents, next exact step, verified vs assumed). Restart the v11b reminder script (`tools/overnight_reminder.sh`, single instance, `caffeinate`) pointed at `docs/v15/handoff/`.

---

## F. Workstreams

### WS0: start-up and PREREG_v15 (≤ 30 min)
Write the run-gate JSON. Check `STOP`, HEAD (`6f1df45` or a descendant), lock hashes, running processes (send no signals). Rename an old `DONE` marker to `DONE_v14_<UTC>`. Commit `docs/v15/PREREG_v15.md` **before** any new metric or inference, containing:
- FAD-CLAP v2 definition (WS3): device = CPU, exact versions, preprocessing, crop/pad, batch order, tolerance for the independent check, and how it is reported next to the flagged T4 version;
- R2-alt MPS float32 rule (only if the field in A is AGREED): exact cast location, the 8/8 equivalence protocol on v5 sources with T4 outputs, and the tolerances (keep v14's locked tolerances);
- second-model protocol (WS4): candidate selection rule, metrics, sources (the same 64 validation sources, labelled as such), and no tuning;
- listening-kit clip-selection rule (WS5);
- band-oracle protocol on validation (WS6), labelled exploratory and not a substitute for P1-full.

### WS1: reconcile the s1 TypeError (no new create yet)
1. Read the v14 receipts `new-private-s1/upload-result.json` and the intent. Record the Kaggle client version, the API call, the metadata JSON (redacted), and the full traceback.
2. With the aajayagh token, **list the owner's datasets** (`kaggle datasets list --mine` or the equivalent API) and check whether an s1 dataset was created. Write the receipt.
3. Diagnose the TypeError from the code and the traceback, without calling create again. Typical suspects: client/library version mismatch, a malformed `dataset-metadata.json` (licenses/id/title), or a None return handled as a dict. Fix it in a local wrapper (at most 2 fix attempts), with a unit test against a mocked API response.
4. Outcomes:
   - **The dataset exists server-side:** do not create anything. Verify the remote file list and hash (download the metadata, or a hash of the file if the API exposes one; otherwise a ranged or full download to a temp folder and SHA256). Match → `verified.json`. No match → BLOCKED.
   - **No dataset exists and `S1_CREATE_ONE_MORE_ATTEMPT = AGREED`:** write a **new** intent "s1 create attempt 2/2 after TypeError fix", reuse the uploaded blob if the API allows it (otherwise one fresh upload of the locked archive), create **once**, then verify the hash. Any error → BLOCKED, no further attempts.
   - **No dataset exists and the field is not AGREED:** BLOCKED; add one line at the top of NEEDS_HUMAN.

### WS2: R2 per shard
- **s2 → lquangnhtt (approved route, see A):** write an intent, then create one **private** dataset owned by lquangnhtt holding the locked s2 archive. Upload once, verify the remote hash, write `verified.json`. Check that the model assets and locked driver are available to lquangnhtt (v14 receipts say they are; re-verify the hashes). Read lquangnhtt's fresh quota. Gate check. Submit the locked R2 driver for **s2 only**, with an intent first. Track it to completion, write the ledger row with real T4-h, download the outputs, verify the hashes.
- **s1 → aajayagh:** only after WS1 yields `verified.json`. Read fresh quota, gate check, intent, submit s1, track, ledger, download, verify.
- **One shard only finishes:** keep it as a partial result labelled "s2 only (237 sources)", **not** R2. The reproduction verdict for the full cohort stays "unavailable". Shard-level descriptive results may go into WS8, clearly labelled.
- **R2-alt (only if a shard is BLOCKED on Kaggle and `MPS_FLOAT32_POSITIONAL_EMBEDDING = AGREED`):** apply the PREREG_v15 cast, run the 8/8 equivalence check on v5 sources with T4 outputs. If 8/8 pass and the shard estimate is ≤ 10 h wall: run that shard on MPS, resumable, plugged in, under `caffeinate`, as DEVICE DEVIATION. Otherwise record the result and stop.
- **Both shards done (Kaggle, or Kaggle + R2-alt):** run `continue_analysis.py` → per-table reproduction verdicts → `docs/v15/REPRODUCTION_REPORT.md`, with the scope sentence "partial reproduction on the locked 474-source cohort" and separate device columns. Then P1-full on the 329 train+val sources (headroom, Pareto, band oracle K ∈ {4, 8, 16}). The M3 gate follows PREREG_v12. Test-83 is scored once **only** after FROZEN_SELECTION. If time runs out before that, stop at FROZEN_SELECTION; never rush test scoring.

### WS3: close CLAP P13 with FAD-CLAP v2 (CPU)
1. Recompute CLAP embeddings **on CPU** for every system that has FAD-CLAP on the 64 validation sources (copy, SonicMaster, the α blends, M3 OOF, target; plus the 48 F1 configs if they fit in ≤ 3 CPU-h, otherwise a locked subset).
2. Independent check: a **different CLAP implementation** (for example Hugging Face `transformers` `ClapModel` with the same checkpoint, if one exists, or another published CLAP checkpoint as a sensitivity check, clearly labelled) on ≥ 10% of clips; compare embeddings and FAD against the PREREG_v15 tolerance.
3. Report FAD-CLAP v2 with source-bootstrap CIs, next to the old flagged T4 version, and say whether the **ranking** changes. The old P13 stays FAIL in history. The new check is reported as `P13v2`.
4. Research (≥ 3 sources) on GPU vs CPU nondeterminism in embedding-based metrics and the FAD sample-size bias, and cite them in `docs/v15/CLAP_V2.md`.

### WS4: a second model (TA4 and the "only one model" objection)
1. Research (≥ 5 opened sources) for open-source music restoration/mastering models with usable licences and checkpoints that accept the same kind of degraded input. Candidates may come from v12/v14 LIT_REVIEW (for example generative equalizer / music restoration work, universal audio restoration, a classical DSP mastering baseline). Score each candidate: licence, checkpoint availability, CPU/T4 feasibility, task match.
2. Pick at most 2 (one neural, one non-neural DSP baseline such as reference-free loudness/EQ normalisation, if justified). Run them **without tuning** on the same 64 validation sources (CPU first; GPU only through the gate, at most 2 T4-h on the account with the most remaining quota). Score them with the same locked metrics plus FAD-CLAP v2.
3. Add them to the Pareto and no-op-reward analyses as new rows. Do not use them to re-select anything already locked.

### WS5: deploy-ready listening kit (no recruiting)
1. Select 24 fresh sources **outside** the 474 cohort, the 64 pilot, the old 128 test set and the 62 consumed sources, from the SonicMaster dataset's own `train` split. Check the licence and record IDs and hashes. Stratify by degradation type and severity (defined independently of any metric). The rule is locked in PREREG_v15.
2. Produce the conditions per clip: hidden reference (target), low anchor (documented), copy-input, SonicMaster (CPU inference with the locked config, about 165 s/source, so about 1.1 CPU-h), best fixed blend from validation, M3 (only if valid under its locked rule), and the WS4 model if available. Apply loudness matching (document the method and the target LUFS).
3. Package a webMUSHRA (or equivalent open-source) config with randomised, blinded file names, a training page, instructions in Vietnamese and English, a consent-form template, an attention-check plan, a data schema, and an analysis script (mixed-effects model or Wilcoxon with Holm, as in LISTENING_DESIGN) tested on **synthetic** data only.
4. Variance-pilot plan for 3–5 internal listeners (the team), plus the power calculation that will lock N after the pilot. Add one line to NEEDS_HUMAN: "who runs the pilot and when". Recruit nobody, send nothing.

### WS6: M3 band-oracle headroom on validation (exploratory)
On the 64 validation sources (labelled exploratory and selection-biased): per-clip and per-band oracle α for K ∈ {4, 8, 16} under the locked mixing transform. Report the headroom vs max(copy, SonicMaster) on each reference metric and PQ, with CIs. This only tells us whether M3 is worth the P1-full gate once R2 exists. Draw no method claim from it.

### WS7: research round 3 and the paper story
1. Add ≥ 15 new full-text sources (≥ 10 from 2024–2026) to `docs/v15/LIT_REVIEW_v15.md`. Focus areas:
   - meta-evaluation of audio/music metrics against human ratings;
   - no-op / identity baselines in restoration and enhancement evaluation;
   - perception–distortion frontiers in audio;
   - second-model candidates (WS4);
   - listening-test power analysis;
   - every work citing SonicMaster (arXiv 2508.03448), checked again.
2. Update `docs/v15/PAPER_ROADMAP.md`. Story A, "When doing nothing scores better: auditing music restoration evaluation", is primary. List exactly which planned results (R2 full cohort, FAD-CLAP v2, second model, listening study) each claim depends on, and mark each claim's current status (supported / pending / unsupported). Story B (M3) stays behind the P1-full gate.
3. Venues: re-check the ISMIR 2026/2027 call and other venues with sources. Never fill in from memory.

### WS8: Monday addendum (separate from the delivered package)
`docs/v15/monday_addendum/ADDENDUM.md` (Vietnamese, ≤ 2 pages) plus `QA_CHECK.json`. Include only **new verified** results since `6f1df45`: R2 shard status and any shard results, FAD-CLAP v2 and whether the ranking holds, second-model rows, readiness of the listening kit, and band-oracle headroom (exploratory). Every number goes through QA. No new verified results → a single line "Không có kết quả mới đã xác minh so với gói thứ Hai". Push by Sunday 21:00 Vietnam time.

---

## G. Backlog order (when one item is blocked, take the next)
1. WS0 + PREREG_v15
2. WS1
3. WS2 s2 upload/verify/submit
4. WS3
5. WS5.1–5.2 (SonicMaster CPU inference for the listening clips; do not run it in parallel with R2-alt)
6. WS2 s1 (after WS1)
7. WS4
8. WS6
9. WS5.3–5.4
10. WS8 (21:00)
11. WS2 analysis / P1-full / FROZEN_SELECTION when outputs exist
12. WS7
13. Final Z (after Monday 07:00)

---

## H. Final Z and acceptance (`docs/v15/ACCEPTANCE_v15.json`: PASS/FAIL/NA, evidence path, NA reason)

| # | Criterion | Minimum evidence |
|---|---|---|
| Z1 | Rules D.1–D.12 | Self-audit per rule; list of every Kaggle/network/GPU command run **in this session** |
| Z2 | Block A quoted; new fields honoured | run-gate JSON; no action under a blank field |
| Z3 | Ledger | Per account before/after, real T4-h per submission, total ≤ 58, fresh quota receipts |
| Z4 | s1 TypeError reconciled | Owner dataset listing, traceback analysis, fix + test, outcome per WS1 |
| Z5 | s2 on lquangnhtt | Intent, private dataset, remote hash verified, submission/outputs or a specific blocker |
| Z6 | R2/R2-alt analysis | Per-table verdicts and device columns, or "unavailable" with a reason |
| Z7 | PREREG_v15 before outputs | Commit order proven |
| Z8 | FAD-CLAP v2 + P13v2 | CPU recompute, a different implementation, tolerance, ranking comparison |
| Z9 | Second model | ≥ 5 sources, selection scoring, untuned run on 64, rows in Pareto/no-op tables |
| Z10 | Listening kit | 24 fresh licensed clips, conditions, loudness matching, webMUSHRA config, consent/instructions, analysis tested on synthetic data, pilot/power plan |
| Z11 | Band oracle | K ∈ {4, 8, 16} headroom with CIs, labelled exploratory |
| Z12 | Research | ≥ 15 new full-text sources, claim-status table in PAPER_ROADMAP |
| Z13 | Monday addendum | Pushed by 21:00 with QA, or "no new verified results" |
| Z14 | No early stop | Runtime, milestones, BACKLOG_STATUS line by line |
| Z15 | Handoffs and git | HANDOFF_v15 at most 75 min apart; pushed SHAs; PR #4 still draft and unmerged |

The top of `docs/v15/REPORT_v15.md` is a summary of ≤ 12 lines: R2 per shard (route, status, T4-h); P13v2 result; second-model result; listening-kit status; T4-h per account and total/60; Z1–Z15 counts; **exactly one question** for the user. Then separate **Verified** and **Assumed** sections.
