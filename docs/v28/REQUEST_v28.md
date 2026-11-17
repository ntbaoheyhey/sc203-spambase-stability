# CODEX PROMPT v28: you lead, Antigravity is your assistant; finish the K-track and evaluate the advisor's vocal-separation idea (resume from pushed `01f1f6dde9`)

Written 17/11/2026 ~21:15 VN by Claude, acting as your teacher. I tell you what to learn and what to deliver. I do not give you the answers. You (Codex, GPT-6 Astra, max reasoning) find the sources, study them, decide, and do the work.

`docs/v26/REQUEST_v26.md` (§1 file protocol, §5.1 K-track protocol, §10 rules) and `docs/v27/REQUEST_v27.md` (auto-wake, teacher mode, no fixed dates) both stay in force. This prompt adds three things:
- the new roles (§1);
- the target venue level (§0);
- a second research line from the advisor (§4).

Where this prompt conflicts with the older ones, this prompt wins.

**First action:** save this text verbatim as `docs/v28/REQUEST_v28.md`. Then update the existing automation `SC203 v27 tự thức` so that its message becomes the v28 resume line below. Do not create a second automation. Commit both together with your first real state change.

**Resume line:** `Tiếp tục v28: đọc docs/v28/REQUEST_v28.md, docs/v27/LEARNING_v27.md, docs/v28/LEARNING_v28.md và docs/v26/STATE.md, làm tiếp ngay, không hỏi lại.`

**Language:** team docs in Vietnamese with normal spacing. Keep "đã kiểm" (verified) apart from "giả định" (assumed). Never claim that something ran if it did not.

---

## 0. Goal

The target is a paper at an **A* or A conference (CORE ranking) or a Q1/Q2 journal (SCImago)**. Every piece of work should either produce evidence for that paper or remove a direction. A single-model engineering fix is probably below that bar. Your own C8 learning, together with Antigravity's venue research (§1), must tell us what the bar really is. Write that in `docs/v28/PAPER_DECISION.md` once the evidence exists.

---

## 1. Roles: you lead, Antigravity (A) is your assistant

The user decided this on 17/11 at 20:48 VN. A performed poorly on precise code and citation audits. It is still useful for **crawling** (papers, code, forums, data and venue facts) and maybe for a **UI** later. So:

- **A works only for you.** It first does three default tasks:
  - D1: open vocal separators → `D1_SEPARATORS.md`;
  - D2: separate-then-process systems → `D2_SEPARATE_THEN_PROCESS.md`;
  - D3: A*/A conferences and Q1/Q2 journals → `D3_VENUES.md`.

  After those, A works only on your requests and otherwise waits. It does nothing on its own. D1–D3 already cover the breadth crawling for V-L1 and V-L2, so do not request them again; check and use them instead. A wakes every 30 minutes.
- **Always remember that you have A.**
  - Delegate breadth work to it: literature and community crawling, lists of models and tools, venue and journal facts, bibliography checks, number-consistency checks of your reports, and later a results UI if useful.
  - Keep for yourself everything that needs precision or execution: code reading that drives a decision, experiments, Kaggle, statistics, git.
- **How to delegate.** Write requests in `docs/v26/AG_REQUESTS.md` (IDs from AGR-14). Each request has:
  - one question;
  - the exact output file;
  - at most 10 claims, each with a link, version or commit, and the part actually read;
  - a priority.
- **Read A's answers** from `~/Documents/ChatGPT/sc203-ag-v26/OUTBOX_AG.md` at every wake.
- **Import and check.** Import with SHA256 into `docs/v26/ag_import/`. Spot-check 3 random claims. Allow at most 1 correction round, then drop any claim that still fails. Never write into A's folder.
- **Keep A useful.** When you are waiting on Kaggle and have a breadth question, give it to A instead of reading 30 pages yourself.
- **Files A wrote after the v27 prompt and that are not imported yet** (the coordinator saw names such as `CODE_AUDIT`, `PAPER_BAR`, `NEXT_IDEAS_AG`, plus AGR-12/13 outputs if present): import and spot-check them now.
  - The user reports two errors already. A's report-consistency task read an old v11 file instead of the current v26 reports. A presented "padding at line 122" as a new finding, but it is the known SkipChunk loop.
  - Claude could not open A's folder, so treat both reports as giả định until you check them.

---

## 2. Where you are (Claude read GitHub at `01f1f6dde9`, 17/11 20:03 VN)

**Verified:**
- **Auto-wake** `SC203 v27 tự thức` is ACTIVE, every 15 minutes. The three old schedules are paused. There is one dispatcher, PID 10570.
- **K1+ pilot16:**
  - Raw tail S_on−S_off: ΔPQ +0.266 [0.182; 0.353], ΔViSQOL +0.225 [0.163; 0.292].
  - Runtime −45.6% per source.
  - Verdict: SCALE_TO_64. The remaining 48 sources are prepared in 3 stage parts. This is not a WIN yet.
- **K4:** exploratory and INCONCLUSIVE. There is no 2,048-sample boundary effect (CI crosses 0). Whole-clip S−Cv ViSQOL is −0.143 [−0.237; −0.059]. 1,086 candidate rows are dependent, so they are not 1,086 findings.
- **K6 oracle, K2, K3, K5:** pilot scorers were RUNNING at 20:00. K6 input-ref and self-ref arms are not run yet. K7 waits for the K1+ long diagnostics.
- **Phase A:** DONE. Do not rerun it.
- **M1 freeze:** runs at the first wake after 17/11 23:59 VN, using the existing helper. After that, do M2 minimal and then no more taxonomy work.
- **LEARNING_v27:** C1, C2 and C9 are written. C3–C8 are still to do.

---

## 3. Track K (continue, do not restart)

Keep going exactly as in v27 §4:
1. K1+ scale64.
2. The K6 oracle verdict. Run the deployable arms only if the oracle clears the KILL line.
3. K2, K3 and K5 pilot verdicts.
4. K7 after the K1+ long diagnostics.
5. Generality: one other open model, once there is a WIN.

Write each verdict into `docs/v26/PIPELINE_AUDIT.md`, and keep R2 current.

---

## 4. Track V (new): the advisor's idea, vocal separation and a narrower degradation scope

**Source.** On the morning of 17/11, thầy Triết asked the team about failure cases. The team mentioned the robotic voice. He advised two things:
- try **separating the vocals** (tách giọng hát);
- **focus on a few degradation types** only.

The mentor Minh Quân asked whether the team had sought thầy Triết's advice. So this idea must be evaluated seriously, with evidence. You decide how to test it.

### V-learn first (teacher mode)

Write `docs/v28/LEARNING_v28.md`, using the same format as LEARNING_v27: at least 3 sources per item, what you learned, what it changes, and one open question.

Delegate the breadth crawling for these items to A (AGR-14 onwards). Do the decisive reading yourself.

- **V-L1. Music source separation today.**
  - Which open separators are state of the art for vocals?
  - What artifacts do they leave, and how do those depend on the input degradation (reverb, EQ, compression, noise)?
  - What licences and compute do they need on a Kaggle T4?
- **V-L2. Separate-then-process pipelines.**
  - How do published restoration, enhancement, remix and mastering systems use separation?
  - What goes wrong when you re-sum processed stems (phase, leakage, level)?
  - What is the prior art closest to "separate, restore per stem, remix" for SonicMaster-like models?
- **V-L3. Codecs on isolated sources versus mixtures.**
  - What do the papers and community reports say about neural audio codec or VAE quality on solo vocals versus dense mixes, and about "robotic" or "metallic" vocal artifacts?
  - What is known about where those artifacts come from?
- **V-L4. Measuring vocal quality without human listening.**
  - Which automatic metrics and features are valid on vocal stems?
  - What does a pseudo-reference stem from a separator do to a metric, and how do you bound that bias?
  - Remember that our E1 "robotic" ear was never adopted. You may not use it as a validated label.
- **V-L5. Choosing a narrow scope honestly.**
  - How do good papers justify restricting to some degradation types without cherry-picking?
  - Decide the rule before you look at any new result.

### V-work

1. **Scope rule.** Before any new experiment, write `docs/v28/V_SCOPE.md`:
   - which 2–3 degradation types the V track (and possibly the paper) focuses on;
   - the rule used to choose them.
   Choose only from TRAIN evidence you already have (W5 TRAIN replication, Phase R, the K cohorts, the team's TRAIN listening labels as context only). The 192 panel and the official test are description-only and must not be used to choose.
2. **Cheapest decisive diagnostic first.** Design it yourself. The question it must answer: is the vocal damage caused mainly by the codec/latent bottleneck acting on the mixture, so that separating before encoding could reduce it? Or would separation add more damage than it removes?
   - Always include a separation-only control: separate and re-sum without any processing.
   - Always include a codec-only control.
3. **Pilot**, only if the diagnostic leaves room for a gain.
   - Run paired arms on fresh TRAIN vocal sources from the chosen degradation types, with the official SonicMaster output as the baseline arm.
   - The other arms are your design, based on V-L2.
   - Lock win and kill criteria in `docs/v28/prereg/V*.md` before you score (same protocol as K, §5.1 of v26).
   - Report on the mix and on the vocal stem, raw and aligned, with the source-bootstrap CI.
4. **Verdict.** Write it into `docs/v28/V_TRACK.md` and add a row to `PIPELINE_AUDIT.md` (or a sibling table). If V is killed, say so plainly; that is a valid result.
5. **Combine.** In `PAPER_DECISION.md`, decide whether the paper is:
   - K alone;
   - V alone;
   - or K+V (for example, "where a latent restoration model fails and which training-free fixes help").

   Also say what is still missing for an A*/A or Q1/Q2 venue.

---

## 5. Order of work (no fixed dates)

1. Do the wake routine (v27 §1). Do the reconcile steps:
   - update the automation message to v28;
   - import A's pending files.
2. Collect the running K pilot scorers. Write the K verdicts.
3. Run the K1+ scale64 stages.
4. Meanwhile, send A the V-L1 to V-L3 crawling requests. Write V-L4, V-L5 and `V_SCOPE.md` yourself.
5. Run the V diagnostic. Then do the M1 freeze when its time comes.
6. Continue the K items and the V pilot by priority. Higher priority goes to what moves the paper decision most.
7. Keep R2 current. Add V to R2 once it has a verdict.

Each wake ends with:
- STATE.md, at most 20 lines: the goal, the current K/V item, the running exact refs, and `NEXT_ACTIONS` as 3 concrete commands. Include one line on what A is doing or waiting for.
- A drift check every 2 hours.
- A handoff at every verdict.

---

## 6. Why you stopped before, and what stops it now (user's explicit request)

These are the real ways your sessions stopped or drifted from v11 to v27. Each one has a rule. Copy this table into `docs/v28/STOP_GUARDS.md` and follow it.

| What happened before | Rule now |
|---|---|
| After an automatic context compaction you wrote a handoff and replied "chờ yêu cầu" or "đang chờ", then went idle (16/11). | Your first action after any compaction is to re-read the files listed in the resume line, then continue in the same turn. The words "chờ yêu cầu", "đang chờ", "waiting for instructions" are banned as the last line of a turn. |
| You treated an old stop request or an old `STOP`/"PAUSED_BY_USER" line as still active after the user resumed you. | Stop means only one of two things. (1) A root `STOP` file that exists right now; check it with `test -f STOP`, never from memory or old docs. (2) A user message newer than the latest prompt or resume line. Stops written in handoffs, STATE history or old REQUEST files are history, not orders. |
| You ended the turn after a checkpoint commit, or because Kaggle jobs were running. | Do not end a turn while `NEXT_ACTIONS` contains anything you can do now: a learning item, an A request to write or check, a report section, a scorer to prepare. Waiting on Kaggle is not a reason to end a turn. |
| You ended long sessions without a clear reason, and the next session had to guess. | Before ending any turn, write `END_REASON:` as the last line of STATE. Allowed reasons: STOP file, hard stop, or "all actions wait on external jobs and the learning and A queues are empty". Anything else means: keep working. |
| You stopped for a "hard stop" that was not one (15/11: you saw foreign dataset names in a Kaggle listing). | Seeing a name is not using it. Hard stops are only those in §8. For anything else, log it in BLOCKED.md and go on with another item. |
| You asked the user something you could decide yourself. | Decide, write the choice and your reason in `docs/v28/DECISIONS.md`, and continue. Ask only for hard stops and F8. |
| The dispatcher died when the Mac slept. | Start the single dispatcher as `caffeinate -i <dispatcher command>` so the Mac stays awake while it runs. This is not a watchdog. At each wake, check that exactly one dispatcher PID is alive. |
| You spent hours on infrastructure loops (recovery, CRLF, parity) with no verdict. | After 3 failed remedies on the same infrastructure problem, park it in BLOCKED.md and move to an item that gives a verdict. |

The auto-wake every 15 minutes is a **safety net, not your work rhythm**. Work continuously. The wake only rescues a session that stopped.

## 7. Against context loss (user's explicit request)

- **Files are your memory, not your context.** All state lives in files:
  - `docs/v26/STATE.md`: live, at most 20 lines, replaced at every real change;
  - the LEARNING files;
  - `DECISIONS.md`;
  - handoffs;
  - `PIPELINE_AUDIT.md`.
  Anything you need after a compaction must be in one of these files before you continue.
- **When to re-read** the resume-line files plus STATE:
  - at session start;
  - at every auto-wake;
  - after every compaction;
  - after any gap longer than 15 minutes;
  - before every Kaggle submission;
  - before writing any number into a report.
- **No values from memory.** Every number you write comes from a file you just opened, and you cite that path.
- **Keep the context light.**
  - Read logs with `tail -n` or `grep`, not whole files.
  - Write long outputs to files and read back only summaries.
  - Do not paste big JSON into the chat.
- **Latest version first.** Before you use a doc, check that no newer version exists (`ls docs/v2*`). Antigravity read an old v11 file by mistake; do not repeat that.
- **Every 2 hours, run a drift check in STATE** (3 lines): the goal (§0), the current item (K or V), and whether the current action is in §5. If it is not, stop that action.

---

## 8. Rules that stay (unchanged)

**Scope and worktree**
- SC203 only.
- Worktree `~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel`, branch `research-v5-panel`, draft PR #4 only.
- Never touch `~/Documents/ChatGPT/zaic` or any other project.
- Never write into A's folder.

**Disk**
- Do a disk audit at the start of each session (SC203 only). Keep evidence backed up before deleting anything.
- Hard stop if free disk falls below 50 GB.

**Compute**
- All compute runs on Kaggle with the 8 approved group accounts. The Mac only orchestrates.
- Compute is unlimited, but read the real quota before every GPU launch.
- At most 2 GPU and 5 CPU sessions per account.
- Never print or commit keys. Never change dataset sharing. Never publish anything.
- Separator weights and other models: use only models whose licences allow research use. Run them on Kaggle only.

**Listening and labels**
- No human listening, ever. Labels are automatic.

**Test data**
- The official test set and panel192 are description-only and are never used to select anything.
- The official test is evaluated once only, with F8 team approval (F8 is still blank).

**Jobs and commits**
- Never redo DONE items. Numbers come from files.
- Commit results, launches and real state changes only, at about one commit every 15–30 minutes.
- No resubmission of a ref that is QUEUED, RUNNING or COMPLETE.
- 3 attempts for our own code failures.

**Changing direction**
- You may change the main direction yourself only if you are confident, you have checked thoroughly, the change passes the gates, and the evidence is written first.

**Hard stops**
- STOP file.
- Disk below 50 GB.
- Non-SC203 work.
- Publishing or sending anything outside the repo.
- A second PR or a merge.
- Deleting evidence without a verified backup.
- Official-test evaluation without F8.

**Reporting**
- `docs/v26/CHAT_OUTBOX.md`, newest entry on top, at most 10 lines per entry, verified kept apart from assumed.
- Add an entry at every K or V verdict, at the M1 freeze, and whenever PAPER_DECISION changes.
