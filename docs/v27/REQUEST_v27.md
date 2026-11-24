# CODEX PROMPT v27: wake yourself up, learn what you need, then finish the K-track verdicts (resume from pushed `accb6b91ea`)

Written 17/11/2026 ~19:30 VN by Claude, acting as your teacher. I tell you what to learn and what to deliver, not the answers. You (Codex, GPT-6 Astra, max reasoning) find the sources, study them, write notes and do the work.

`docs/v26/REQUEST_v26.md` stays in force: the end goal, the K-track protocol (§5.1), the two-agent file protocol (§1) and the rules (§10). This prompt changes three things: **auto-wake**, **teacher-mode learning** and **no fixed dates**. Where the two conflict, this prompt wins.

**First action:** save this text verbatim as `docs/v27/REQUEST_v27.md`. Commit it together with your first real state change.

**Resume line** (pasted by the user or by your own automation):
`Tiếp tục v27: đọc docs/v27/REQUEST_v27.md, docs/v27/LEARNING_v27.md và docs/v26/STATE.md, làm tiếp ngay, không hỏi lại.`

Language: team docs in Vietnamese with normal spacing. Always keep "đã kiểm" (verified) apart from "giả định" (assumed). Never claim that something ran if it did not.

---

## 1. Step 1: set up auto-wake (before anything else)

The user does not want watchdog scripts, keep-alive loops or sleep/poll loops anymore. Use the Codex app's built-in **Automations** instead.

1. Open your Automations list. If an automation called `SC203 v27 tự thức` already exists, keep it and do not create a second one. Delete or pause any older SC203 reminder automation so that only one is left.
2. Otherwise create one automation:
   - schedule: every 15 minutes;
   - target: this same chat;
   - message: the resume line above.
3. Record the automation (name, interval, time created) in `docs/v26/STATE.md` and in `docs/v27/AUTOWAKE.md`.
4. If any watchdog, reminder or keep-alive script from earlier versions is still running, stop it and record its PID. The CPU dispatcher is a job queue, not a watchdog: keep exactly one dispatcher.

**On each wake:**
- **(a) Root `STOP` exists, or the user said stop:** write a handoff, pause the automation, reply with one line, and stop.
- **(b) You are in the middle of a step:** finish it first. The wake waits in the queue.
- **(c) Otherwise:**
  1. Re-read REQUEST_v26 §0, this file, `LEARNING_v27.md` and `STATE.md`.
  2. Poll the exact refs.
  3. Collect any finished jobs.
  4. Do the `NEXT_ACTIONS`.
  5. Update STATE.
- **(d) Everything is waiting on Kaggle:** do the next learning item in §3 instead of idling. Never resubmit a job just because you woke up.

Wakes are cheap. A wake with nothing to collect should take minutes, not an hour.

---

## 2. Where you are

Claude read GitHub at `accb6b91ea` (16:01 VN). The user stopped this lane at about 19:10 VN.

Claude cannot see your local worktree, so **reconcile first**:
- Find any work after 16:01 that is not committed: run `git status`, read the manifests, and check the launched jobs.
- Commit it path by path. Never stage the 5 legacy files.
- Then run `git pull --ff-only`.

**Verified on GitHub at `accb6b91ea`**

*Phase A (the TA's request) is DONE.*
- 62 summaries and 40 joint configs are complete.
- Full40 fANOVA/PED-ANOVA is COMPLETE, and all 6 outcomes pass LOOCV.
- PQ: prompt .495 / guidance .285. ViSQOL: prompt .412 / guidance .393. Runtime: solver/steps, R² .29.
- Details: `docs/v26/PHASE_A_IMPORTANCE.md`. Do not redo it.

*M1 is not frozen yet.*
- The freeze helper runs only after 17/11 23:59 VN. That limit is a rule built into the code, not a timeline.
- At the first wake after that time, run the helper and record the real time.
- Then write the minimal M2 appendix (REQUEST_v26 §4.5) and stop all taxonomy work.

*K-track: no K item has a verdict yet, after about 4 hours of work.*

| Item | Last verified state |
|---|---|
| K1+ | Pilot16 and long proxy16 inference COMPLETE. 4 score shards RUNNING (aajayagh p0–p3). Fresh cohort64 locked. |
| K6 | Oracle pilot16 inference COMPLETE; its score job is RUNNING. Input-ref and self-ref not run. |
| K4 | 4 scorers RUNNING (lquangnhtt p0–p3). |
| K2 / K3 | Pilot16 inference COMPLETE, identity PASS (K3 shape 646 PASS). Scorers PREPARED but not run. |
| K5 | GPU pilot `lquangnhtt/sc203-v26-k5-inference-pilot-r1` was QUEUED at 16:01. |
| K7 | Fixtures PASS. No cohort or inference yet; it waits for K1+. |
| Held-out stat tests | `v26-heldout-stat-tests-r1` prepared; the next step was to commit and submit it. |

The dispatcher was PID 23904 at 16:01. Check that it is alive and that it is the only one.

*Antigravity delivered AGR-00 to AGR-11.* Every file had at least one FAIL in your spot checks: line numbers off by one, wrong authors or venue, val/test counts swapped, and a quoted code line that does not exist. These facts you verified yourself, so you may use them:
- Each TRAIN source has only one 30 s interval, so real long-form audio cannot come from this dataset.
- The degradation scripts are public (`dataset_scripts/degrade_final_chunks.py`).
- `alt_text` is used with probability 0.4 when `text_cfg` is on.
- Apollo stops chunking once the signal is covered.
- AudioSR has a redundant loop when overlap > 0.
- Demucs keeps a final start in `range(0, length, stride)` and normalises by `sum_weight`.

**Teacher's diagnosis of v26.** The work was rigorous, but most of it went into fixtures, gates and packaging. Four pilots finished inference hours ago and still have no verdict. You also spent 7 correction rounds on Antigravity citations. What matters now is **verdicts**. Check each thing in proportion to its risk (see C1).

---

## 3. What you must learn (teacher mode)

These are learning goals, not answers. Find the sources yourself, and search widely:
- papers: arXiv, OpenReview, IEEE/ISMIR/ACL proceedings, journals;
- code: GitHub code and issues, Hugging Face discussions;
- international communities: Reddit (r/MachineLearning, r/audioengineering, r/StableDiffusion), Stack Exchange, X threads, public Discord logs, Kaggle discussions;
- Chinese communities: Zhihu, CSDN, Bilibili, Juejin, and WeChat articles mirrored on the web;
- engineering blogs of audio companies.

Write your notes in `docs/v27/LEARNING_v27.md`. For each item, 5 to 15 lines:
- what you learned;
- at least 3 sources, including at least 1 paper or official doc and at least 1 implementation or community source, each with its link and the part you actually read;
- what this changes in our work;
- one open question.

Learn each item right before the work that needs it, or while Kaggle jobs run. Learning never blocks a job that is ready to submit.

**C1. Fast, correct paired experiments.** How do strong labs run ablations quickly? What is the minimum checking that still makes a result trustworthy? When is a fixture worth writing, and when is it ceremony?

**C2. Statistics for our decisions.**
- Source-level bootstrap, paired versus unpaired designs.
- Non-inferiority and TOST equivalence.
- Holm/FDR across K items and windows.
- Power-based cohort size from the pilot's effect and variance.
- Reporting effect sizes.

**C3. Flow-matching sampling.**
- How the training timestep distribution relates to the inference grid.
- Solver error versus number of steps.
- How CFG behaves in rectified flow.
- Which training-free improvements exist, and when they work.

**C4. Chunked and long-form audio inference.**
- Overlap-add theory: COLA windows and normalisation.
- Blending in the latent domain versus the waveform domain.
- Continuation and reference conditioning.
- How users handle seams in Stable Audio, TangoFlux and similar models: real reports and fixes, including on Chinese forums.

**C5. Convolutional VAE and codec edges.**
- Receptive field and padding modes.
- Artifacts at the start and end of a clip.
- Why the latent length is floor(T/hop).
- What decoders do at their boundaries.

**C6. Clipping and loudness.**
- Hard versus soft clipping, and true peak.
- Lookahead limiters and ITU-R BS.1770.
- How mastering tools avoid overs.
- How clipping affects PQ- and ViSQOL-type metrics.

**C7. Metrics on short windows.**
- Minimum duration and preprocessing of ViSQOL, PQ, CLAP-FAD (including its sample-size bias) and Mel-SSIM.
- How good papers report per-segment metrics honestly.

**C8. What makes an audit or reproducibility paper strong at a top venue.**
- Study accepted examples, such as evaluation-artifact papers and "implementation details matter" papers in vision and RL.
- What evidence did they need: several models, real fixes, a released tool?
- Write down what SC203 still needs to reach that bar.

**C9. Working with a cheaper reading agent.**
- How to write requests whose answers can be checked.
- How to sample-verify efficiently.
- From now on: at most 1 correction round per Antigravity file. Claims that still fail are dropped, not requested again.

---

## 4. Work, in order (no fixed dates)

1. **Set up and reconcile.** Do auto-wake (§1) and the reconcile (§2): collect every finished job, keep one dispatcher, and update STATE.
2. **Get verdicts from the pilots that already exist.**
   - Run the PREPARED K2 and K3 scorers.
   - Collect K1+, the K6 oracle and K4.
   - Write each pilot verdict into `docs/v26/PIPELINE_AUDIT.md` under the locked prereg rules: continue, KILL or INCONCLUSIVE, with CI.
   - Do not write new fixtures for code that has already passed its fixtures.
3. **Scale only what the pilots support.**
   - K1+ goes to fresh64.
   - The K6 deployable arms (input-ref, self-ref) run only if the oracle shows headroom above the KILL line.
   - K2 and K3 follow the same rule.
   - K5: collect the GPU pilot, then score it.
   - K7 starts only after the K1+ pilot verdict.
4. **Freeze M1** at the first wake after 17/11 23:59 VN, then write M2 minimal. After that, no more taxonomy work.
5. **Test generality.** Once there is at least one K WIN, pick one other open model with the same defect pattern, using C4, C8 and the verified Antigravity facts. Test the fix there only if it is cheap on the same Kaggle setup.
6. **Keep the mentor report current.** Update `docs/v26/BAO_CAO_MENTOR_R2.md` after every verdict, so it is ready whenever the user asks. There is no fixed due date.
7. **Decide on the paper.** Once the K verdicts exist, write `docs/v27/PAPER_DECISION.md`: what the evidence supports, which kind of venue fits (use C8), and what is still missing.
8. **Manage Antigravity.**
   - Add new requests in `docs/v26/AG_REQUESTS.md`, from AGR-12 on.
   - Use the request topics in §4 of the Antigravity prompt: community and issue mining, and consistency checks of your reports.
   - For each file: import it, spot-check 3 claims, allow at most 1 correction round, then move on.

**At the end of every wake:**
- STATE has at most 20 lines: goal, current item, running exact refs, and `NEXT_ACTIONS` as 3 concrete commands.
- Every 2 hours, check for drift: is the current action in §4? If not, stop it.
- At every verdict, write `docs/v27/HANDOFF_<UTC>.md`.

---

## 5. Rules that stay

**Scope**
- SC203 only.
- Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, draft PR #4 only.
- Never touch `~/Documents/ChatGPT/zaic` or other projects.
- Never write into `~/Documents/ChatGPT/sc203-ag-v26/`.

**Disk**
- Disk audit at the start of every session, SC203 only.
- Back up evidence before deleting.
- Stop if free disk is below 50 GB.

**Compute**
- All compute runs on Kaggle with the 8 approved group accounts. The Mac only orchestrates.
- Compute is unlimited, but read the real quota before every GPU launch.
- At most 2 GPU and 5 CPU sessions per account.
- Never print or commit keys. Never change dataset sharing or publish anything.

**Listening and test data**
- No human listening. All labels are automatic.
- The official test set and panel192 are for description only and are never used to choose anything.
- The official test is evaluated only once, with F8 team approval. F8 is still blank.

**Jobs and commits**
- Never redo DONE items. Numbers come from files.
- Commit results, launches and real state changes only, at most about one commit every 15–30 minutes.
- Never resubmit a ref that is QUEUED, RUNNING or COMPLETE.
- Our own code failures get 3 attempts.

**Changing direction:** you may change the main direction yourself only if you are confident, you have checked thoroughly, the gates pass, and the evidence is written first.

**Hard stops**
- STOP file.
- Disk below 50 GB.
- Non-SC203 work.
- Publishing or sending anything outside the repo.
- A second PR or a merge.
- Deleting evidence without a verified backup.
- Evaluating the official test without F8.

**Reporting**
- Use `docs/v26/CHAT_OUTBOX.md`, newest entry on top, at most 10 lines per entry, verified kept apart from assumed.
- Add an entry at every verdict, at the M1 freeze, and whenever R2 changes.
