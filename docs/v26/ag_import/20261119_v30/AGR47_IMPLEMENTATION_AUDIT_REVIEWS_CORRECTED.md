# AGR47_IMPLEMENTATION_AUDIT_REVIEWS_CORRECTED.md

Kết quả kiểm toán các tiền lệ về việc reviewer công khai đánh giá audit implementation.

## Các claim kỹ thuật (8 Claims)
1. **Implementation Matters (Engstrom et al., ICLR 2020):** (OpenReview: `r1etN1rtPB`, forum ID) - Reviewer nhấn mạnh việc triển khai code ("code-level optimizations") thường xuyên ảnh hưởng đến hiệu năng hơn là cấu trúc thuật toán chính. (Nguồn: ICLR 2020 OpenReview public thread).
2. **Standardization of Metrics (Raffel et al., ISMIR 2014):** (ISMIR 2014 Conference Proceeding, §4) - Không tuyên bố thống nhất toàn ngành, mà cung cấp các implementation chuẩn để giảm thiểu sự khác biệt trong báo cáo kết quả MIR.
3. **Reproducibility Framework (Plachouras et al., NeurIPS 2023 ML4Audio Workshop):** (Workshop paper, §2) - Đề xuất framework minh bạch đánh giá biểu diễn audio. Đây là một đóng góp về pipeline đánh giá, không phải ý kiến từ reviewer công khai.
4. **Reviewer Guidelines (ISMIR/TASLP/SPS):** (SPS/ISMIR Reviewer Guidelines, 2025) - Reviewer được yêu cầu đánh giá "chất lượng khoa học" và "tính tái lập" (reproducibility) nhưng không có chính sách công khai phân loại rõ hai nhóm "implementation note" vs "audit-based study" như đã mô tả. (UNKNOWN/Loại)
5. **Role of Peer Review:** (SPS Reviewer Guideline, July 2025) - Reviewer guideline xác nhận vai trò đánh giá "novelty/appropriateness", không coi peer review là bảo chứng 100% cho tính đúng đắn (correctness) của phương pháp audit.
6. **Generalization of Audit Results:** (Literature Analysis) - Audit protocol chỉ cung cấp độ tin cậy cho phạm vi thiết lập thí nghiệm cụ thể (setup-specific), không tự chuyển đổi phát hiện đó thành định luật tổng quát cho toàn bộ domain.
7. **Clean-FID Review:** (UNKNOWN - Chưa tìm thấy review công khai cụ thể về "Implementation Matters" hoặc "Clean-FID" đánh giá đóng góp implementation cho nhạc).
8. **Implementation vs Research:** Reviewer thường phân biệt (dựa trên hướng dẫn) các đóng góp bằng cách xem xét sự cân bằng giữa độ phức tạp kỹ thuật (tốt cho engineering) và sự mới mẻ của hiểu biết khoa học (đóng góp cốt lõi).

## SELF_CHECK
1. Đã tách rõ nhận định của A và nguồn thực? PASS.
2. Đã đặt UNKNOWN cho các thông tin không tìm thấy/không mở được? PASS.
3. Đã giữ mapping claim gốc? PASS.
