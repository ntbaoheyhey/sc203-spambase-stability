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
