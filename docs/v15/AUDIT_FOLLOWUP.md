# Kiểm độc lập sau phân tích R2-alt

## Verified

Hai shard đã suy luận xong; chấm baseline và phân tích P1 vẫn có tiến trình riêng. Để kiểm bảng R2 sớm trong lúc P1 dùng CPU slot 1, wrapper `verify_aggregate_slot.py` cho phép chạy nguyên phép kiểm độc lập đã chuẩn bị trong slot 2. Không thay số học, mẫu bootstrap, tolerance, metric hoặc quy tắc chọn. Script cũ được giữ nguyên.

Controller `review_r2_followup.py` chỉ đợi kết quả của tiến trình phân tích R2 hiện hữu. Khi phân tích hoàn tất thành công và nhả slot 2, controller lần lượt kiểm tổng hợp, kiểm toàn bộ khoảng tin cậy paired/verdict, rồi tạo hai báo cáo. Một kiểm thất bại sẽ chặn mọi báo cáo phụ thuộc; intent cũ không được phát lại. Controller không suy luận thêm, không gọi mạng, không mở test phương pháp mới và không chạy Final Z. Ba kiểm thử synthetic xác nhận chặn báo cáo khi audit thất bại, chặn dispatch sau hạn và không phát lại intent.

Sau khi controller có receipt `complete_pending_agent_review`, đọc báo cáo R2 bản 3 và đối chiếu chi tiết; tạo bản thảo riêng, render và xem từng trang trước khi cập nhật chỉ mục tài liệu. P1 có kiểm độc lập và báo cáo riêng sau khi hoàn tất. Các receipt thực tế quyết định trạng thái; tài liệu này không xác nhận các bước còn đang chờ đã chạy.

`final-evidence-snapshot1/readiness.json` là bản kiểm kê chuẩn bị, không phải nghiệm thu. Nó dẫn đến các kết quả đã lưu và kiểm thứ tự commit/khởi chạy cho các bước được nêu. Danh mục lệnh chỉ bao quát launch/transport có instrumentation; không tự nhận bao quát mọi thao tác shell hoặc connector trong chat. Khoảng trống handoff lịch sử, thiếu dữ liệu người nghe và hạn chế Kaggle vẫn giữ nguyên.

## Assumed / chưa xác minh

Chưa biết các kiểm độc lập toàn cohort hoặc gate P1 sẽ đạt. Không tạo FROZEN_SELECTION từ oracle. Final Z chỉ sau 2026-11-09 00:00Z hoặc STOP thật, với kiểm backlog và trạng thái remote cuối.
