# C3-v32 wake order
1. Read REQUEST_C3_v32.md first, then STATE_C3.md and ~/Documents/ChatGPT/sc203-lanes/INBOX_C3.md.
2. Check existing STOP_ALL, STOP_C3 and worktree STOP; disk >=50GB. Below60GB no large new files.
3. Read HANDOFF_C3.md, DECISIONS.md, LEARNING_C3.md, NEXT_ACTIONS.md and current BLOCKED.md if any.
4. Push verified progress; reconcile actual Kaggle active refs before any submit. Only leases.C3; one dispatch_c3.py under caffeinate -i.
5. Read prereg before code. CLEAN_ROOM.md records the exact independent-code commit; do not read C1 analysis before it has been pushed.
6. Review inbox and ACK/REJECT by the same message ID using fcntl.flock. Test60 scores remain sealed until a C1 VERDICT; F8 is not permission.
7. Re-read this list, STATE and inbox after compaction, a15min gap, before compute and before reporting numbers.
8. Own prefixes: docs/lanes/c3, scripts/lanes/c3, src/lanes/c3, tests/lanes/c3, outputs/lanes/c3. Never modify other lanes' files or verdicts.
