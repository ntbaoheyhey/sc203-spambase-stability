# Kiểm tự động trên GitHub

## Verified

Lần đọc `ci-routing-read-v1.redacted.log` xác nhận PR #4 vẫn draft/open,
nhánh nguồn `research-v5-panel`, nhánh đích `research-v4-rescope`, chưa merge.
Không có check gắn với HEAD được đọc. Cấu hình cũ chỉ nhận push trên
`research-v2` hoặc PR vào `main`; cả hai không khớp PR hiện tại.

Đã bổ sung `research-v5-panel` vào push trigger, giữ nguyên job kiểm đầy đủ.
`requirements-ci-v15.txt` bổ sung môi trường test CPU cho Optuna và positional
embedding từ các phiên bản đang dùng trong môi trường v15. Cấu hình này không
chạy suy luận, không tải checkpoint, không đổi các metric hoặc môi trường R2.

Kiểm lint tại máy hiện tại trả về 4.770 lỗi ở mã kế thừa, chủ yếu liên quan
import `*`. Receipt: `outputs/v15_20261107T234821Z/ci-lint-audit-v1-result.json`.
Vì vậy việc sửa trigger không chứng minh CI xanh. Không sửa hàng loạt các script
đã khóa hash để làm xanh kiểm lint. Các lần CI thành công ngày 02/11 là lịch sử,
không chứng minh trạng thái checkpoint v15.

## Assumed / chưa xác minh

Cần đọc kết quả GitHub sau khi push commit sửa trigger. Chưa có chứng cứ rằng
kiểm đầy đủ trên Linux đạt; trạng thái này phải báo riêng với test chức năng
và tính toàn vẹn của kết quả nghiên cứu.

## Verified — sau push bf27412

GitHub tạo run [42458696425](https://github.com/ntbaoheyhey/sc203-spambase-stability/actions/runs/42458696425)
cho đúng SHA `bf274127c218c2333062a72e8a6f4c962d8f7348` và push event.
Job bị chặn **trước khi thực thi**. Annotation của GitHub ghi:
“The job was not started because recent account payments have failed or your
spending limit needs to be increased.” Chưa biết trường hợp nào trong hai
trường hợp này áp dụng; không thay đổi thiết lập thanh toán hoặc hạn mức.

Receipt: `checkpoint7-ci-diagnostics.redacted.log` và
`checkpoint7-ci-annotations.redacted.log` trong thư mục output v15. CLI tải
log trả “log not found”; không diễn giải thành test đã chạy. Vì vậy trạng thái
CI hiện tại là BLOCKED do tài khoản, trong khi lỗi lint cục bộ vẫn là một
vấn đề riêng đã quan sát được. PR giữ draft/open/unmerged.

## Verified — kiểm chức năng cục bộ sau khi hai shard xong

Toàn bộ cây tests đã được chạy bằng hai môi trường hiện hữu: 331 mục trong
môi trường metric/device và 5 mục SDK mock trong môi trường remote, tổng
336/336 PASS. Lượt gộp đầu tiên dừng khi thu thập test do môi trường device
không có kagglesdk; log lỗi được giữ. Không cài thêm gói vào môi trường đang
chấm metric, không gọi dịch vụ hoặc đọc token trong test SDK mock.

Receipt tổng hợp: `outputs/v15_20261107T234821Z/local-suite-combined-summary.json`.
Kết quả này không bao gồm lint và không thay thế một lượt GitHub CI thành công.
