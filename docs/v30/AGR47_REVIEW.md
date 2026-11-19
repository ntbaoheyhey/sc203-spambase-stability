# AGR47 — kiểm độc lập, yêu cầu sửa 1/1

Nhập nguyên bytes vào `docs/v26/ag_import/20261119_v30/AGR47_IMPLEMENTATION_AUDIT_REVIEWS.md`, SHA256 `e915d284e90a663ea37c5b0331b21c3b236bda88a51adb2531b7436c903b4f1d`. Mẫu ngẫu nhiên tái lập: Python Random(int(SHA[:16],16)).sample(1..6,3) = **3/4/5**. Không nhận SELF_CHECK thay nguồn. Kiểm ngày 19/11/2026 UTC.

| Claim | Kết quả | Nguồn đã mở và giới hạn |
|---|---|---|
| 3, mir_ref | PASS hẹp; thiếu traceability trong file A | [Paper v1](https://arxiv.org/html/2312.05994v1), §2: framework cho evaluation minh bạch, cấu hình và thay thành phần. [Trang nhóm tác giả](https://www.upf.edu/web/mtg/publications-ppc?_ppc_WAR_ppcportlet_INSTANCE_46UYVsw4xIxf_ppcId=CAP28753) xác nhận workshop ML4Audio tại NeurIPS 2023. Đây là paper/framework, chưa phải ý kiến reviewer công khai. |
| 4, reviewer phân loại implementation note/audit study | UNSUPPORTED | Không review-ID, câu cụ thể hoặc URL. [ISMIR Evaluation Criteria](https://ismir.net/conferences/reviewer-guidelines/) yêu cầu chất lượng khoa học và reusable insights; không đưa phân loại hai nhóm như A viết. Chỉ được giữ như suy luận có nhãn của A, không nhận là kết quả review. |
| 5, peer review xác thực correctness | UNSUPPORTED theo cách diễn đạt hiện tại | [SPS reviewer guideline, July 2025](https://signalprocessingsociety.org/publications-resources/guidelines-reviewers), novelty/appropriateness và comments: mô tả trách nhiệm đánh giá và bất đồng reviewer, không bảo đảm correctness. Giới hạn generality của SC203 phải dựa evidence riêng. |

Ngoài mẫu, claim1 có forum-ID nhưng thiếu review-ID/ngày/đoạn. Trang OpenReview trả browser verification; public notes API cũng trả403. Codex chưa đọc được review, nên không nhận cụm trích dẫn của A. Claim2 là paper, không reviewer guideline; claim6 cần gắn nhãn suy luận. Ba lần truy cập đã đủ cho vòng hiện tại; không lặp hạ tầng chỉ để chờ review.

Trạng thái `CORRECTION_REQUESTED_1_OF_1`. Yêu cầu A bổ sung review cụ thể hoặc UNKNOWN; không có C2. L1 vẫn có guideline và các paper đã đọc; công việc localisation/H1 tiếp tục.
