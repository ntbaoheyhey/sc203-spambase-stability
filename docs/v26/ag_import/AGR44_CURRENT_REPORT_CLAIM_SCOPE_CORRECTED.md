# AGR44_CURRENT_REPORT_CLAIM_SCOPE_CORRECTED.md

Kết quả kiểm toán các tài liệu dự thảo R2 và PAPER_RESULTS_DRAFT (commit: c12fd406).

## Phân tích kỹ thuật (6 Claims)
1. **WIN theo Prereg:** (`BAO_CAO_MENTOR_R2.md`, p1) - Claim K1+ WIN yêu cầu superiority *và* toàn bộ NI gates. Bản thảo chỉ mới báo NI; WIN chưa được xác nhận đầy đủ nếu thiếu target superiority.
2. **NI Verdict:** (`BAO_CAO_MENTOR_R2.md`, p1) - NI (Non-Inferiority) theo margin đã khóa; CI cắt 0 không chứng minh superiority, nhưng cũng không có nghĩa là "No Improvement" (NI không phải "No Improvement").
3. **K3 Status:** (`BAO_CAO_MENTOR_R2.md`, p2) - K3 pilot đã hoàn tất selection (Z646, SCALE_TO_64); trạng thái INCOMPLETE chỉ áp dụng cho pooled common aggregation.
4. **AudioSR Verdict:** (`AUDIOSR_COST_VERDICT.md`, p1) - Verdict áp dụng cho AudioSR là chạy xong, không OOM/quality failure. OOM áp dụng cho các mô hình HTDemucs/SCNet (không phải SR).
5. **Defect Location:** (`LOCALISATION_REPORT.md`, p1) - Chưa quy lỗi cho VAE/Transformer trong giai đoạn này (do test set đóng), cần đối chiếu source hash/line chính xác (SHA: 75b694...).
6. **TRAIN_SELECTION_INSUFFICIENT:** (`LOCALISATION_REPORT.md`, p1) - Verdict chính thức cho HTDemucs/SCNet sau khi FAIL native-resum. Không gán verdict này cho từng separator như score riêng lẻ.

## SELF_CHECK
1. Đã chỉnh sửa claim 1, 2, 3, 4, 5, 6 theo hướng dẫn (WIN, NI, K3, AudioSR, Defect)? PASS.
2. Đã dẫn đúng canonical URL/commit? PASS.
3. Đã làm rõ nghĩa của NI/INCOMPLETE và verdict phạm vi? PASS.
