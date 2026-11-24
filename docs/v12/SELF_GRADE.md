# Tự chấm v12 (trước xác minh delivery)

| Nhóm | Điểm/phần mở | Lý do |
|---|---:|---|
| Tuân thủ/an toàn | 1.8/2.0 | H9/account/gate đúng; delivery còn chờ |
| Toàn vẹn/registry/tái lập | 1.6/2.0 | Compile attested, hash/registry sạch; P13 model-level chưa đủ |
| Tái lập trung thực | 0.5/0.5 | Nói rõ chưaR2;1.0điểm kết quảR2 NA |
| Khoa học phầnP mở | 1.9/2.0 | L2/pilot150/seed/ablation/importance/stat; P1-full thiếu;1.0điểm fulltest NA |
| Sẵn sàng paper | 1.1/1.5 | PDF/claims/hình/gói nghe có; novelty/nghe/thực nghiệm xác nhận thiếu |
| Tổng | 6.9/8.0 | Quy đổi8.625/10 chỉ phần mở, không phải readiness |

Không trừ vì kết quả âm. P3/P13FAIL và giới hạn pilot vẫn giữ; không tuyên bố tái lập/phương pháp thành công. Điểm có thể cập nhật sau delivery, không sửa receipt khoa học.

## Chấm cuối sau delivery

Package push/PR body/cleanup đã xác minh, nhóm tuân thủ vận hành sau delivery có thể tăng từ1.8 lên2.0 về delivery, nhưng **S1 FAIL** vì raw pytest log local có absolute path. Theo luật hard-rule cap, tổng cuối **3/10**, không dùng điểm quy đổi6.9/8 phía trên để tuyên bố đạt. Receipt `handoff/RULE_DEVIATION.json`; P3/P13 vẫnFAIL, số khoa học không thay.

## Continuation

P13 vẫnFAIL vìCLAP vượt tolerance,dù predictor/waveform/PQ đạt. V8 chuyểnFAIL: lần dừngtrước chưa hếtviệcCPU hợp lệ. Khôngxóa lịch sử bằng việc chạytiếp. 38PASS/4FAIL/5NA; hardrulecap vẫn3/10. Receipt trong AUDIT_CONTINUATION.md.

## Đính chính sau đối chiếu registry

Các bảng điểm trước là lịch sử. Delivery phát hiện dòng 257 hash claims không khớp vì phụ lục nối tại commit62edca1. **S8 FAIL, 37 PASS / 5 FAIL / 5 NA**, tổng tối đa vẫn **3/10**. Không còn dùng nhãn registry sạch cho trạng thái hiện tại. Bằng chứng `handoff/REGISTRY_H9_20261107T153359Z.json`; không sửa hash hoặc chạy lại nhánh đã dừng.
