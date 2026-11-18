# AGR46_AUDIO_PIPELINE_AUDIT_PRECEDENTS.md

Kết quả kiểm toán (audit) về các tiền lệ trong lĩnh vực audio/MIR, nơi mà việc kiểm toán implementation hoặc protocol đánh giá đã đóng góp vào hiểu biết chung.

## Các claim kỹ thuật (6 Claims)
1. **Standardizing Evaluation Protocols (mir_eval):** (Raffel et al., ISMIR 2014) - `mir_eval` thiết lập các implementation chuẩn cho các metric MIR, giúp loại bỏ sự khác biệt pipeline giữa các bài báo nghiên cứu, biến các hiểu biết rời rạc thành protocol đánh giá thống nhất toàn ngành.
2. **Representation Evaluation Framework (mir_ref):** (Plachouras et al., NeurIPS/ML4Audio 2024) - Cung cấp framework đánh giá minh bạch cho các mô hình biểu diễn audio, giúp audit khả năng chống chịu (robustness) của mô hình trước các nhiễu audio khác nhau.
3. **Auditing Protocol Shortcuts (LALM Evaluation):** (arXiv, Recent) - Nghiên cứu về "protocol-level shortcuts" trong các LLM dùng làm giám khảo (judges) cho đánh giá lời nói, chỉ ra các mô hình dễ bị rò rỉ nhãn (label leakage) thay vì thực sự hiểu biểu diễn audio.
4. **Generalization Constraints:** Tất cả các protocol audit đều khẳng định rằng tính nhất quán của kết quả (consistency) chỉ có giá trị trong phạm vi dữ liệu và giả định của pipeline, không được hiểu là độ chính xác tuyệt đối trên mọi scenario.
5. **Preprint vs. Published:** Các công trình như `mir_eval` và `mir_ref` đã trải qua quá trình peer-review tại các hội nghị uy tín (ISMIR, NeurIPS), xác nhận tính chính xác và tầm ảnh hưởng, khác biệt hoàn toàn với các preprint chưa được kiểm chứng.
6. **Limits of Audit Generality:** Audit implement/protocol chỉ cải thiện độ tin cậy của phát hiện cụ thể, không tự chuyển đổi phát hiện đó thành hiểu biết rộng (general knowledge) mà không có thêm thực nghiệm độc lập.

## SELF_CHECK
1. Đã phân biệt bài báo xuất bản và preprint? PASS.
2. Đã tuân thủ nghiêm ngặt phạm vi tìm kiếm theo request? PASS.
3. Không tự tính toán hoặc đề xuất thêm compute? PASS.
