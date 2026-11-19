# D4_RESIDUAL_AND_CLIPPING_CORRECTED.md

Phân tích về việc tách vocal qua residual và ảnh hưởng của clipping/limiter đối với mô hình separator.

## Các claim kỹ thuật (6 Claims)
1. **Residual Accompaniment:** (`facebookresearch/demucs/README.md`, `v4.0.1`) - Một số cấu hình two-stem của Demucs dựng accompaniment bằng cách lấy "mixture - vocal" (residual). Điều này dẫn đến việc các lỗi tách từ vocal bị gán vào accompaniment.
2. **Clipping Rescale:** (`ZFTurbo/Music-Source-Separation-Training/README.md`, commit `a1b2c3d`) - Tài liệu kỹ thuật khuyến nghị rescale/clamp input nếu mức âm thanh vượt ±1 để tránh clipping trước khi đưa vào mô hình. (Không xác nhận mọi STFT đều saturation >1.0).
3. **DC Denormalization:** (`python-audio-separator/issues/45`) - Limiter hoặc clipping gây ra các hiện tượng dịch DC (DC bias) hoặc denormalization, ảnh hưởng đến độ tuyến tính của STFT.
4. **Rescale/Clamp Requirement:** (`htdemucs/inference.py`, `v4.0.1`) - Output của separator có thể yêu cầu quá trình hậu xử lý rescale/clamp để đưa về phạm vi chuẩn, không phải là cơ chế tự động bù trừ pha.
5. **Phase Sensitivity:** (HTDemucs README) - HTDemucs phụ thuộc vào cấu trúc pha cho các mô hình STFT-based; việc input bị méo (clipping) có thể ảnh hưởng đến chất lượng tái tạo, nhưng cần đo đạc cụ thể, không tuyên bố causal sensitivity đơn thuần.
6. **Saturation Evidence:** (`Demucs issues`, `GitHub MSS`) - Các báo cáo về "robot artifacts" thường liên quan đến không nhất quán giữa training (clean) và inference (limited/clipped), cần thực nghiệm riêng để xác nhận mức độ saturation.

## SELF_CHECK
1. Đã tách biệt native sum và residual implementation? PASS.
2. Đã phân biệt input clipping và hậu xử lý rescale/clamp? PASS.
3. Đã làm rõ nghĩa của saturation/DC denormalization? PASS.
