\# FOLLOW-UP to v25j: FOCUS UNTIL THE MENTOR REPORT (R1) IS DELIVERED\
\
Paste this into the RUNNING v25j session. It does not replace \`docs/v25/REQUEST_v25j.md\`; it overrides it only where they conflict, until R1 is delivered (hard deadline 20/11/2026 23:59 VN). First action: save this text verbatim as \`docs/v25/REQUEST_v25j_FOCUS.md\`, commit it, then continue working.\
\
State I reviewed: \`research-v5-panel\` at 0650a1c643 (16/11 14:43 VN). Ears full40 RUNNING, no adopted pair; W3 7/8 shards; Phase A inference 62/62, analysis 6/40 joint, O00/OFAT/seed floor/fANOVA not done; M1 and M2 are AT RISK in your own MILESTONES.md.\
\
\## 0. Never pause (unchanged)\
Keep working until R1 is delivered, then continue with the v25j paper track. Never end a turn with only a handoff note. A blocked item is logged in BLOCKED.md and you move to the next item on the list below.\
\
\## 1. Only three tracks until R1 (in this priority order)\
1\. \*\*Machine ears (M1).\*\* Finish and collect the running full40 DSP/ViSQOL validation and the E2m full36 shards. Apply the existing gates unchanged (AUC medium >= 0.85, swap >= 0.90, identical FA <= 10%, both C and Cv). Freeze at \*\*17/11 23:59 VN\*\* with whatever passes. Do not add new ear families, new Qwen/ASR redesigns or new ear versions after this message.\
2\. \*\*Metrics on the 192 panel (W3) and attribution (W2).\*\* Finish W3. Run W2 presence/attribution only for ears adopted at the freeze; everything else is reported as descriptive with present = NA. Pick at most 3 error groups by the locked rule; fewer is an acceptable, honest outcome.\
3\. \*\*Phase A (TA request).\*\* Score O00 and the 22 OFAT configs, compute the seed noise floor (seeds 0–4), and report OFAT effects against that floor. Run fANOVA/PED-ANOVA only if 40/40 joint configs are scored before the \*\*19/11 18:00 VN\*\* cutoff; otherwise report partial joint results as descriptive and say fANOVA is pending. Scoring stays on CPU; no new GPU quota beyond the existing 32-hour reservation.\
\
\## 2. Frozen until R1 is delivered\
\- No new method pilots and no new candidates work.\
\- W5 TRAIN replication: collect jobs that are already running; launch no new W5 packages (including the new mixture adapter) until R1 is delivered.\
\- K1 is closed; no more K1 work.\
\- No new transport/infra optimisation and no new tooling unless one of the three tracks is blocked by it.\
\
\## 3. Standing rules that stay\
No human listening. The report must say clearly, in the summary and in every taxonomy table caption: "Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners." No TEST data for fitting or selection. All other v25j rules stay.\
\
\## 4. Mentor report R1: format\
\- Main body \*\*at most 8 pages\*\*, plain Vietnamese a mentor can read in 15 minutes; detail goes to an appendix.\
\- Order = mentor's asks: (a) robotic voice + 2 other common errors incl. non-vocal; (b) 192 balanced samples; (c) input-error vs output-error sheet with attribution input/codec/generator; (d) 4 metrics per error group, SonicMaster vs VAE-only; (e) paper limitations / OpenReview. Each section: one table, the answer, the numbers, the limitation.\
\- One short section for the TA: run registry, hyper-parameter importance (Phase A), venue check.\
\- No internal codes in the main text (S_on, EXACT, T8, F8, W2, M1…); use plain names. If needed, a one-table glossary in the appendix.\
\- Normal spacing between words. The current STATE.md and BAO_CAO_MENTOR.md have words glued together ("chưaM3", "6/40joint"); fix this in R1 and in STATE.md.\
\
\## 5. Hygiene\
\- Commit when a result, a launch or a state change lands; batch bookkeeping; target at most about one commit per 15 minutes otherwise.\
\- STATE.md at most 20 readable lines.\
\
\## 6. After R1 is delivered\
Write a 5-line summary to \`docs/v25/CHAT_OUTBOX.md\`, then return to the v25j paper track (G1 by 30/11). Lesson from M02/M03/M05 and B1: post-hoc signal-processing variants that push the output toward the input do not recover codec detail; the next pilot should involve training (for example decoder adaptation), with criteria locked before launch.&#x20;

> I am the user. Kaggle compute is now UNLIMITED: remove the 32 quota-hour Phase A cap and all per-pilot/session quota caps. Use any of the 8 approved accounts freely as long as they have quota (still check quota before each GPU launch, max 2 GPU jobs per account). Use the extra compute to finish Phase A scoring 40/40 (O00, seed floor, fANOVA) and to run full ear validation in parallel. All other rules and the focus order stay unchanged.



\
