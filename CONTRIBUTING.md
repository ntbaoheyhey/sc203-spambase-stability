# Cách làm việc của nhóm

## Bắt đầu

1. Clone repo private sau khi được cấp quyền.
2. Đọc [README](README.md), [báo cáo](docs/report.md), [kế hoạch tuần](docs/week-2-plan.md).
3. Để chạy sạch, làm trên một bản clone riêng: đổi tên `results/` thành `results-reference/`, tạo thư mục `results/` trống rồi chạy các lệnh trong README. Nếu giữ checkpoint cũ, runner có thể bỏ qua tính toán hoặc dừng do khác môi trường; đó không phải lượt chạy lại độc lập.
4. Giữ thư viện `.R-library/` trên máy, không commit thư viện hoặc thông tin đăng nhập.

## Nhánh và review

- `main`: bản đã kiểm tra, dùng làm mốc.
- Mỗi việc dùng một nhánh: ví dụ `bao/method-audit`, `nhat/seed-runs`, `thao/reproduction`.
- Trước khi sửa: cập nhật main, tạo nhánh mới. Một người phụ trách một file tại một thời điểm.
- Khi xong: mở pull request, ghi mục tiêu, file thay đổi, lệnh kiểm tra, kết quả và hạn chế. Nhờ một thành viên khác review rồi mới merge.
- Đây là quy ước nhóm; repo chưa cấu hình bắt buộc review/branch protection.
- Không sửa seed hoặc tham số để ép kết quả giống paper. Không ghi đè baseline seed 1; dùng thư mục riêng cho thực nghiệm mới.

## Kiểm tra

```sh
Rscript tests/test.R
Rscript tests/verify_runs.R
```

CI chạy hai kiểm tra này với dữ liệu/kết quả đã commit. CI kiểm tra công thức, dữ liệu và tính nhất quán của kết quả đã lưu; **không huấn luyện lại 100 bootstrap**. Chạy độc lập theo README vẫn là đầu việc riêng của nhóm.

Khi thay đổi thuật toán hoặc xử lý dữ liệu, phải chạy lại thí nghiệm liên quan trong output mới. Nếu chỉ sửa văn bản, kiểm tra nguồn, số và link; không cần chạy lại toàn bộ.

## AI

Có thể dùng AI đọc code, sửa lỗi, phân tích và soạn nháp. Người phụ trách phải kiểm tra đầu ra thật, ghi cách dùng AI trong [nhật ký](docs/work-log.md), và giải thích được phần mình nộp. Không đưa token, mật khẩu hoặc dữ liệu riêng ngoài phạm vi bài tập vào prompt.

## Checklist pull request

- Mục tiêu rõ, không chứa thay đổi ngoài nhiệm vụ.
- Số liệu truy được về file kết quả và cấu hình.
- Có lệnh/log kiểm tra thích hợp; không nói đã chạy nếu chưa chạy.
- Giữ baseline gốc; nêu mọi khác biệt với paper.
- Cập nhật tài liệu nếu cách chạy hoặc đầu ra thay đổi.
