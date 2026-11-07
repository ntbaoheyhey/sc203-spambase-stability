# Kiểm thử reminder v11b

- 1 syntax: **PASS** — bash -n rc=0; shellcheck not installed (conditional)
- 2 dry run: **PASS** — DRY-RUN: inspect STOP/DONE; acquire singleton; snapshot at start and every 45 min; fixed reminder every 60 min; stop after 14 h; release own lock. No files written.
- 3 once: **PASS** — rc=0; changed=1; 
- 4 singleton: **PASS** — INSTANCE_EXISTS
- W7 fixture cleanup: **PASS** — DONE stops first instance, exit=0
- 5 STOP: **PASS** — STOP fixture; no real STOP created
- W6 scope: **PASS** — ['docs/v11/handoff/AUTO_SNAPSHOT_20261107T134831401242Z.md', 'docs/v11/handoff/AUTO_SNAPSHOT_latest.md', 'docs/v11/handoff/DONE', 'docs/v11/handoff/reminder.log']
- 6 forbidden commands: **PASS** — grep return code 1

Nhịp 45/60 phút thực tế chưa được quan sát trong test ngắn; không suy ra W3/W4 đã PASS.
