# Tiếp quản phiên v28 mới

Lệnh trực tiếp mới nhất của người dùng hủy các yêu cầu dừng trước đó, yêu cầu thực thi v28 và lịch tự thức của phiên mới. Tệp REQUEST_v28 giữ nguyên byte; không khóa cohort hoặc chạy lại DONE.

Đã kiểm tại `outputs/v28/provenance/resume_new_session.json`: STOP ở worktree và root không tồn tại, đĩa trên ngưỡng dừng, các hash legacy không đổi. Lịch mới ACTIVE và mọi lịch SC203 cũ PAUSED. Dispatcher vẫn là tiến trình cũ; caffeinate là tiến trình con, không phải dispatcher thứ hai. Trường `caffeinate_pid` trong receipt dispatcher cũ là nhãn sai; xem danh sách process ở receipt phiên mới.

Chat cũ `paper` có một lượt đã bắt đầu trước khi pause lịch. Lượt đó đã thu stage K1+ và gửi p2; lệnh submit p2 của phiên mới bị chặn ngay ở điều kiện manifest PREPARED, trước API save. Không có lần gửi trùng từ lệnh bị chặn. Evidence local: `.qa/v28/submit_scale_p2.log`, manifest p2 và lịch sử chat cũ đã mở read-only.

Giữ công việc độc lập trong lúc lượt cũ còn hoạt động: phiên mới kiểm nguồn quyết định, lưu `V_LEARN_VERIFICATION.md`, và chuẩn bị contract/gate fixtures V0. Không tự nhắn sang chat khác khi chưa có cho phép trực tiếp theo yêu cầu của công cụ send_message_to_thread.

Gói fixtures V0 chỉ kiểm quyết định và bootstrap bằng dữ liệu giả trên Kaggle, không truy cập audio, không gọi model, không sử dụng nguồn test. Chỉ AST, packaging và hash được làm trên Mac. Không gọi PREPARED là đã chạy hoặc PASS.

## Tiếp tục sau handoff, 17/11

Đã kiểm chat cũ `paper` idle bằng wait_threads; lịch phiên mới vẫn gắn đúng chat hiện hành. Không tạo schedule/dispatcher thứ hai. Receipt `outputs/v28/provenance/resume_continuous_20261117.json` chứa live refs, disk, legacy hashes và outputs đã thu. Fixture V0 có8 tests, all_pass=true; K1+ inference scale p0/p1 và stage p2 COMPLETE/hash PASS. Không suy các jobs còn RUNNING đã có verdict.

## Tiếp tục sau handoff lần hai

Lệnh trực tiếp hiện hành yêu cầu tiếp tục; câu dừng trong handoff được đánh dấu là bối cảnh lịch sử, không là lệnh mới. `outputs/v28/provenance/resume_live_20261117T1552Z.json` ghi lần đọc API mới: không có STOP hiện tại, legacy hashes nguyên vẹn, lịch v28 vẫn ACTIVE đúng chat, chỉ một dispatcher. Các terminal cũ đã kết thúc; R2 PDF có phần prior art mới và đủ 5 trang. Không gọi lại terminal ID đã thuộc lượt cũ, không reset thay đổi đang có.

AGR20/AGR21 đã có output và đã nhập với SHA, lấy ba claims mỗi file để tự kiểm. AGR20 đóng sau vòng sửa không đủ nguồn; AGR21 chỉ giữ facts đã đối chiếu. Không đổi V0 gate, không mở pilot/scale từ inference COMPLETE. Các scorer còn live giữ exact refs; việc đọc trạng thái không submit hoặc hủy job.
