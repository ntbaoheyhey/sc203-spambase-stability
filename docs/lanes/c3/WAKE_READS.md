# C3-v32b wake order
1. Read REQUEST_C3_v32b.md first, then REQUEST_C3_v32.md, then STATE_C3.md and ~/Documents/ChatGPT/sc203-lanes/INBOX_C3.md.
2. Check existing STOP_ALL, STOP_C3 and worktree STOP; disk >=50GB. Below60GB no large new files.
3. Read HANDOFF_C3.md, DECISIONS.md, LEARNING_C3.md, NEXT_ACTIONS.md and current BLOCKED.md if any.
4. Push verified progress; reconcile actual Kaggle active refs before any submit. Only leases.C3; one dispatch_c3.py under caffeinate -i.
5. Read prereg before code. CLEAN_ROOM.md records the exact independent-code commit; do not read C1 analysis before it has been pushed.
6. Review inbox and ACK/REJECT by the same message ID using fcntl.flock. Test60 scores remain sealed until a C1 VERDICT; F8 is not permission.
7. Re-read this list, STATE and inbox after compaction, a15min gap, before compute and before reporting numbers.
8. Own prefixes: docs/lanes/c3, scripts/lanes/c3, src/lanes/c3, tests/lanes/c3, outputs/lanes/c3. Never modify other lanes' files or verdicts.

9. V32b: audit C4 harness on pinned merged commit before C2 confirm; check FREEZE precedes C2-result reads, BASELINE_PLAN parity and one confirm run. Read shared PROTOCOL_v32b.md and current lease. STATUS_C3 updates every wake.
