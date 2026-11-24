# Extension batch2 — tiếp rank đã được duyệt

17/11/2026, trước staging/label/metric batch2. Sau khi khóa bốn cohort64, batch1 còn164 vocal,25 no_vocal,65 ambiguous chưa cấp (chỉ metadata T6). Không đủ32 no_vocal cho K5 cohort64. Phương án extension đã duyệt cho phép tiếp batch512 khi thiếu domain; dùng điều đó cho các K-items kế tiếp, không hỏi lại và không đổi batch1.

Giữ nguyên pool200, frame batch1 SHA861b48a699a58790e964244383217b2e997d78f2b65edc9359e9104f6092afe8 và bốn cohort đã khóa. Tạo file riêng `train_pool_extension_b2.json`:512 nguồn eligible tiếp theo theo cùng SHA rank seed20261117/revision04cc0dd51ff748b41373308d9ee152796c840233, loại mọi cohort/registry hiện tại. Đối chiếu danh sách với full_eligible_order đã khóa trong batch1; không tuyển ngoài rank/frame đó. C-stage bốn phần128, trên lquangnhtt khi CPU trống; T6 cùng model/rule/checkpoints trên Kaggle. Không dùng restoration scores, không gộp ambiguous vào no_vocal.

Sau cả bốn label parts verified, khóa K5 trong batch2 trừ mọi experimental use; phạm vi owner-native này định trước labels batch2, không chọn bằng quality. Phần chưa cấp batch1 giữ nguyên. CohortK7 chỉ khóa sau learn/prereg. Chưa chạy stage/T6 batch2 tại thời điểm viết. Mọi compute/audio trên Kaggle; Mac chỉ metadata/hash/package. Quota/capacity/exact-ref guard như batch1, private, không đổi sharing.
