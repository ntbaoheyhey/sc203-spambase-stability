# Quy tắc chống dừng và trôi hướng — v28

Bổ sung v28b: mọi lần thức dậy, sau compaction và trước submission đều đọc `docs/v28/REQUEST_v28a.md` và `docs/v28/REQUEST_v28b.md` cùng resume files. Hold v28a được mở bằng ruling v28b đã pin; không chạy parity mới. K7 chỉ tiếp tục sau long-proxy đã chấm và verdict scale K1+.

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

| Gate deadlock: gate kỹ thuật do Codex đặt khóa toàn bộ thực nghiệm, remedies hết rồi dừng. | Phân biệt gate khoa học và gate kỹ thuật; release kỹ thuật có bằng chứng theo PRE-APPROVAL 11/11, ghi lý do/ngưỡng/thời điểm trước outcome phụ thuộc gate rồi làm tiếp. |

Gate khoa học (margin prereg, WIN/KILL, cohort, estimator, seed, F8) không bao giờ được nới. Gate kỹ thuật chỉ kiểm hạ tầng: được gỡ nếu sai khác số học nhỏ hơn margin prereg nhỏ nhất ít nhất 1000 lần, hoặc lỗi nằm ở harness/comparator thay vì dữ liệu. Ruling v28b là preapproval cụ thể cho r4; không mở thêm parity. Không kết thúc với “không còn hành động hợp lệ” khi còn PREPARED. Khi thật sự vướng gate khoa học/người dùng, ghi DECISION_REQUEST với phương án vào CHAT_OUTBOX và tiếp tục paper/A/learning còn hợp lệ.

## Trạng thái sau K7a scale — 18/11/2026 UTC

K7a COMPLETE/verified: WIN qua PQ nhỏ trên confirmation 56; ViSQOL/runtime CI cắt 0, năm whole NI PASS. Sáu primary scale đã hoàn tất. Không chạy lại preparer/verifier/reporter có receipt hoặc mở compute mới. Test60/F8, V0, AudioSR quality và K3 common giữ gate/phạm vi cũ. Tiếp xử lý correction A đã giao và cập nhật hồ sơ khi có evidence mới. [Verdict](../v29/K7A_SCALE_VERDICT.md), [readiness](../v29/PAPER_READINESS.md).

Đồng bộ 2026-11-18T18:46:16.749671+00:00: push 8edf đã xác nhận và PR4 đã readback; không còn push session chưa quan sát. STOP root/W vắng, controller/automation giữ nguyên. Chỉ nhận correction A mới và sửa hồ sơ theo evidence; không chạy lại K hoặc dùng nội dung dừng trong handoff lịch sử làm lệnh mới. [Receipt](../../outputs/v29/provenance/final_sync_preflight.json).
