# AGR46_AUDIO_PIPELINE_AUDIT_PRECEDENTS_CORRECTED.md

Kết quả kiểm toán (audit) về các tiền lệ trong lĩnh vực audio/MIR.

## Các claim kỹ thuật (6 Claims)
1. **Standardizing Evaluation Protocols (mir_eval):** (Raffel et al., ISMIR 2014, §4) - `mir_eval` cung cấp các implementation chuẩn cho các metric MIR phổ biến. Đóng góp chính là minh bạch hóa các thực thi và so sánh kết quả trên cùng cơ sở implementation, giúp giảm sự khác biệt trong pipeline thực nghiệm.
2. **Representation Evaluation Framework (mir_ref):** (Plachouras et al., NeurIPS 2023, ML4Audio Workshop, §2) - `mir_ref` thiết lập framework đánh giá minh bạch cho các mô hình biểu diễn audio, tập trung vào tính lặp lại (reproducibility) trong các pipeline thí nghiệm.
3. **Auditing Protocol Shortcuts:** UNKNOWN (Không có định danh paper cụ thể cho "LALM judges" với evidence thực tế về protocol shortcuts).
4. **Generalization Constraints:** (General MIR Precedents, Literature) - Protocol audit chỉ khẳng định giá trị kết quả trong phạm vi thiết lập thí nghiệm (setup-specific), không mang tính tổng quát cho toàn bộ scenario.
5. **Preprint vs. Published:** (Standard Academic Procedure) - Các bài báo xuất bản (như ISMIR/NeurIPS) đã trải qua peer-review, đảm bảo tính chặt chẽ trong protocol thực nghiệm hơn là preprint chưa kiểm chứng, tuy nhiên peer-review không là đảm bảo 100% cho mọi kết quả.
6. **Limits of Audit Generality:** (Literature Analysis) - Audit protocol chỉ giới hạn trong việc xác nhận tính đúng đắn của một pipeline, không tự động chuyển đổi phát hiện cụ thể thành hiểu biết rộng mà không có thêm thực nghiệm độc lập.

## SELF_CHECK
1. Đã sửa claim `mir_eval` và `mir_ref` theo đúng venue/year? PASS.
2. Đã đặt UNKNOWN cho claim thiếu nguồn? PASS.
3. Đã chỉnh sửa các claim 4, 5, 6 để tránh tuyên bố universal? PASS.
