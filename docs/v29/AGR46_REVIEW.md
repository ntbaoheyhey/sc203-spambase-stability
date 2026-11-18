# AGR46 — kiểm độc lập tiền lệ audit audio/MIR

Đã nhập nguyên bytes [AGR46](../v26/ag_import/20261118_v29/AGR46_AUDIO_PIPELINE_AUDIT_PRECEDENTS.md), SHA256 `4d2ead0c9dd63d60f62a0e7d763ffe82d0093a55f6898b33989b237743cc21a3`. Mẫu **4/1/2** đã khóa trước khi kiểm nguồn theo receipt nhập; không chọn lại. Thư mục A chỉ đọc, SELF_CHECK không thay bằng chứng. Kiểm lại nguồn ngày 18/11/2026 UTC.

| Claim đã lấy mẫu | Kết quả | Nguồn thực đọc và giới hạn |
|---|---|---|
| 4: mọi protocol audit đều nêu cùng giới hạn | UNSUPPORTED | Không có danh sách paper hoặc đoạn nguồn cho lượng từ “tất cả”. Đây không phải một tổng quan đã kiểm; không nhận câu này làm bằng chứng. |
| 1: mir_eval chuẩn hóa toàn ngành | PARTIAL | [Raffel và cộng sự, ISMIR 2014](https://colinraffel.com/publications/ismir2014mir_eval.pdf), §1–2 và §4: thư viện minh bạch và đối chiếu implementations, có phân tích nguyên nhân sai khác. Các mục đã đọc không chứng minh mọi pipeline giữa các bài đã được thống nhất. Giữ đóng góp phần mềm và evidence so sánh, loại kết luận toàn ngành. |
| 2: mir_ref, NeurIPS/ML4Audio 2024 | PARTIAL; metadata sai | [Plachouras và cộng sự, v1](https://arxiv.org/html/2312.05994v1), §2–3, hỗ trợ framework đánh giá representation và robustness trước perturbations. [Metadata tác giả](https://arxiv.org/abs/2312.05994) ghi **Machine Learning for Audio Workshop tại NeurIPS 2023**, không phải năm 2024 hoặc main conference. Full text đã đọc là v1; metadata hiện hành là v2 ngày 12/12/2023. |

Ngoài mẫu: claim3 chưa định danh paper LALM hoặc URL nên không nhận; claim5 suy peer review là bằng chứng đúng đắn/ảnh hưởng nên loại; claim6 là quy tắc chung thiếu nguồn, chỉ có thể ghi như nhận định giới hạn của người viết. Không suy venue/ranking hoặc khả năng được nhận từ hai tiền lệ này.

Giao **AGR46-C1, vòng sửa duy nhất 1/1**, qua AG_REQUESTS: canonical URL/version/section cho mỗi claim; sửa metadata, bỏ lượng từ universal và tách evidence thực nghiệm khỏi nhận định. Chưa chấp nhận nguyên file. Không sửa gate, cohort, scorer hoặc mở compute. [Receipt](../../outputs/v29/provenance/agr46_review.json).
