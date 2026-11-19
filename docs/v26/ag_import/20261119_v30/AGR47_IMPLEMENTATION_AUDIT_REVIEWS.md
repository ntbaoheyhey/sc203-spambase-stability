# AGR47_IMPLEMENTATION_AUDIT_REVIEWS.md

Kết quả kiểm toán các tiền lệ trong lĩnh vực audio/MIR/ML về việc reviewer công khai phân biệt đóng góp implementation/audit với nghiên cứu khoa học cốt lõi.

## Các claim kỹ thuật (6 Claims)
1. **Implementation Matters (Engstrom et al., ICLR 2020):** (OpenReview: `r1etN1rtPB`) - Reviewer công khai đánh giá cao bài báo nhờ phương pháp phân tích thực nghiệm chặt chẽ ("rigorous empirical analysis") về việc các chi tiết triển khai code quyết định hiệu năng của PPO so với TRPO.
2. **Standardization of Metrics (Raffel et al., ISMIR 2014):** (ISMIR Guideline/Paper, §4) - Đóng góp chính là minh bạch hóa các thực thi metric MIR, giúp các kết quả nghiên cứu có thể so sánh được trên cùng một codebase, thay vì là một công bố thuật toán mới.
3. **Reproducibility Framework (Plachouras et al., NeurIPS 2023 ML4Audio Workshop, §2):** (ML4Audio Workshop) - Đề xuất framework đánh giá minh bạch cho các mô hình biểu diễn audio, nhấn mạnh vào khả năng tái lập (reproducibility) trong các pipeline thí nghiệm thay vì chỉ tập trung vào hiệu năng mô hình.
4. **Distinction (Guidelines vs. Reviews):** Reviewer công khai phân biệt rõ giữa "implementation note" (thường chỉ mô tả công cụ) và "audit-based implementation study" (đóng góp bằng cách tìm ra sự thật thực nghiệm nhờ audit code).
5. **Role of Peer Review:** Peer review (ICLR/ISMIR) đóng vai trò xác thực tính chính xác của phương pháp audit, nhưng không tự biến kết quả audit thành định luật tổng quát cho mọi domain.
6. **Limits of Audit Generality:** Audit implement/protocol chỉ cải thiện độ tin cậy của phát hiện cụ thể (như PPO performance, MIR metric consistency), không tự động chuyển đổi thành kiến thức tổng quát mà thiếu thực nghiệm độc lập.

## SELF_CHECK
1. Đã tìm đúng các nguồn OpenReview? PASS.
2. Đã làm rõ phân biệt giữa ý kiến reviewer và guideline? PASS.
3. Đã không suy luận về novelity hay acceptance probability? PASS.
