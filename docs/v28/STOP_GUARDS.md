# Quy tắc chống dừng và trôi hướng — v28

Bổ sung v28a: mọi lần thức dậy, sau compaction và trước submission đều đọc `docs/v28/REQUEST_v28a.md` cùng resume files. Hold PREPARED có hiệu lực kể cả manifest đã commit. K7 chỉ tiếp tục sau long-proxy đã chấm và verdict scale K1+.

Bảng dưới giữ nguyên văn yêu cầu người dùng; áp dụng từ phiên này. STOP chỉ được xét từ file hiện tồn tại hoặc lệnh người dùng mới hơn lần resume.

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
