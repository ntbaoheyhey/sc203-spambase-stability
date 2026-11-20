# C4 wake reads
1. REQUEST_C4_v32.md (authoritative request; only existing STOP or newer user instruction stops).
2. STATE_C4.md, HANDOFF_C4.md, NEXT_ACTIONS.md.
3. ~/Documents/ChatGPT/sc203-lanes/INBOX_C4.md; ACK or REJECT new addressed messages.
4. Existing STOP_ALL, STOP_C4, and this worktree's STOP; disk; git push/reconcile own live refs.
5. ACCOUNT_LEASES.json immediately before each mutation; never change other lanes.
6. BASELINE_PLAN.md, EVAL_CONTRACT.md, DECISIONS.md before compute.
7. A4 OUTBOX_A4.md; import actual files only; hash and independently verify three claims.
All compute runs on Kaggle. Local operations are orchestration, metadata, hashing, AST and render.
Do not read test60 or Method B scores before the required gates. No official test.
Keep exactly one C4 dispatcher and automation sc203-c4-t-th-c.
