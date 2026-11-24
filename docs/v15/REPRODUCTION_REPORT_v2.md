# R2 — cập nhật sau cấp quyền, bản 2

Cập nhật UTC: 2026-11-08T06:35:46.388392+00:00. Bản này thay trạng thái hiện hành trong REPRODUCTION_REPORT.md; bản cũ được giữ làm lịch sử. Phạm vi: **partial reproduction on the locked 474-source cohort**.

## Verified

Người dùng đã AGREED cả lần tạo s1 bổ sung và cast positional embedding float32 trên MPS. Quyền được lưu trước thực thi; kiểm tương đương MPS đạt 8/8 mẫu theo dung sai đã khóa. Người dùng còn cho phép chấm riêng Copy/SonicMaster cố định trên toàn 474 trước FROZEN_SELECTION. Ngoại lệ này không cho phép dùng test83 hoặc 62 nguồn consumed để fit, chọn hay tune, và không cho phép chấm phương pháp mới trên test83 trước freeze.

| Route | Thiết bị | Trạng thái đã xác minh |
|---|---|---|
| s1 private create lần 2 | Kaggle | Đã tạo thành công; chưa xác minh hash từ xa vì SDK gặp JSONDecodeError sau HTTP302 khi đọc lại archive; dừng nhánh |
| s2 private dataset | Kaggle | Create thành công; xác minh metadata gặp HTTP403; dừng nhánh |
| s1 R2-alt | Mac MPS, DEVICE DEVIATION | not_launched; 0/237 receipt đầu ra |
| s2 R2-alt | Mac MPS, DEVICE DEVIATION | in_progress; 126/237 receipt đầu ra |

Không phát lại intent hoặc gửi Kaggle R2 mới. Hai shard MPS chạy tuần tự, nguyên shard. Suy luận chưa chấm target; metric CPU và phân tích chỉ được mở sau đủ đầu ra đã kiểm hash và preflight CLAP. Tại snapshot này chưa có metric toàn cohort hoàn tất; verdict R2 Kaggle và verdict tái lập bảng R2-alt đều **unavailable**. Số receipt đang chạy không phải số nguồn có kết quả phân tích.

P1-full chỉ dùng 247 train + 82 validation. Chưa hoàn tất gate P1, chưa tạo FROZEN_SELECTION, chưa kiểm định phương pháp mới trên test83. Phạm vi phân tích không thay đổi vì quyền baseline.

Ledger đã đối soát: aajayagh 22.236671547642; lquangnhtt 1.798061311352; tổng 24.034732858994/60 T4-h, gate 58. Không có chi phí T4 mới do MPS. Không dùng quota lịch sử để cho phép submission mới.

S1 TypeError đã được chẩn đoán bằng code và tái hiện offline; traceback gốc v14 không được lưu, nên không nhận traceback tái hiện là bản gốc. Bộ nghe, Apollo và DSP là các thí nghiệm riêng, không được tính thành R2.

## Assumed / chưa xác minh

8/8 equivalence không chứng minh toàn cohort bitwise-equivalent hoặc thay thế thực thi Kaggle. Dataset tạo thành công chưa chứng minh archive tải lại đúng hash. Chưa biết metric, verdict bảng hoặc gate P1 toàn cohort. Không suy thành công từ việc đã launch.

Snapshot và danh mục hash: paper/v15/draft-v2/status-evidence.json. Mọi số là trạng thái tại giờ ghi ở đầu tài liệu; xem HANDOFF_v15.md để tìm bước hiện hành.
