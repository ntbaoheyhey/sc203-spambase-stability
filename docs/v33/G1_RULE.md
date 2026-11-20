# G1 — DRAFT_E0_REQUIRED, chưa được phép mở DEV_GATE

Ngày soạn 20/11/2026. Đã nhận E0 baseline thăm dò trên bốn nguồn và PQ reference; C1 review tại [E0_REVIEW](E0_REVIEW.md). Chưa đủ joint-GO, type NI, matched-PQ/FAD hoặc panel để khóa luật; chưa có số IAD DEV_GATE và FREEZE v33 của C2/C4. Đây là dự thảo cụ thể để hoàn tất sau E0, **không phải luật đã khóa**. C1 phải commit/push bản LOCKED cùng hash trước C3 chấm gate. Không thay tiêu chí sau khi nhìn outcome.

Power cần phân biệt kiểm superiority>0 với toàn quy tắc GO: ở true mean đúng ngưỡng +0,03/+0,5, điều kiện sample mean >= ngưỡng chỉ đạt xấp xỉ 50% dưới sampling đối xứng, không thể suy 80% joint GO từ công thức detect effect. E0 phải báo joint sensitivity ở true effects trên ngưỡng cùng NI assumptions theo STATS_PLAN; đây là làm rõ estimand, không đổi threshold theo số gate.

## Điều kiện vào cổng

G0 DIFFERENTIATE/GO có cơ sở; split được C1 ACK; E0 đủ thông tin noise/power; C2 freeze adapter/config/checkpoint/w; C4 freeze baseline, lưới alpha và ngân sách; C3 freeze harness, coverage và đối chiếu metric riêng 19 loại/5 nhóm. Không đọc DEV_GATE để giải quyết một thiếu sót trong các điều kiện này. Lỗi parity nhỏ hơn biên khoa học nhỏ nhất ít nhất 1000 lần chỉ ghi lại, không tự đóng hướng.

## Quy tắc khoa học dự kiến

Tất cả delta là IAD trừ S trừ khi ghi khác. Các cận NI dùng mức alpha của event trong STATS_PLAN; luôn báo CI95 để người đọc đánh giá độ lớn.

| Thành phần | Điều kiện đề xuất | Trước LOCKED cần hoàn tất |
|---|---|---|
| PQ | Cận dưới của delta > -0,05 | E0 xác nhận đơn vị/độ nhạy |
| Mel-SSIM | Mean >= +0,03; CI95 dưới >0; p qua Holm/spending | Power theo nguồn |
| Multi-Mel-SNR | Mean >= +0,5 dB; CI95 dưới >0; p qua Holm/spending | Công thức, scales và power |
| Blend X/S tại PQ khớp | Cả Mel-SSIM và Multi-Mel-SNR tốt hơn, cận dưới dương sau multiplicity | Đoạn/lưới nội suy và sai số xấp xỉ khóa từ DEV_FIT |
| Quality khác | ViSQOL NI -0,02; raw KL NI +0,05; FAD NI +0,02 | C3 xác minh scale/raw KL và độ ổn định FAD; giải thích sửa margin nếu có |
| Từng nhóm lỗi | Mọi metric chính theo nhóm giữ NI đã viết trước; đủ 19-type coverage | **Chưa có margin số từng metric: C3 E0 bắt buộc**, không bỏ điều kiện |

Mel-SSIM NI cũ -0,005 chỉ áp khi là guard phụ; không thay yêu cầu superiority +0,03. Không dùng threshold cho một metric chưa triển khai/không hợp lệ. Panel vocal cần endpoint proxy được mô tả cùng floor; không gán nhãn nghe bằng máy.

## Mọi outcome có bước tiếp theo

**GO:** đủ mọi điều kiện superiority, matched-PQ, quality NI và type-specific NI; chuyển P2 để chạy ablation/19 loại/full-song, không mở OFFICIAL hoặc CONFIRM ngay.

**ITERATE:** chỉ vòng thiết kế thứ nhất; quality và type-specific NI đều đạt, không có harm đã xác nhận, ít nhất một trong hai mean fidelity đạt >= nửa ngưỡng (Mel-SSIM +0,015 hoặc Multi-Mel-SNR +0,25 dB), nhưng chưa đủ GO hoặc chưa có matched-PQ support. Cho đúng một vòng sửa trên DEV_FIT; C2/C4 freeze lại và C3 mở event tiếp theo theo ngân sách. Không chọn hyperparameter từ breakdown của DEV_GATE; C1 chỉ phát hành verdict và chẩn đoán tổng quát đã định trước.

**KILL:** không thuộc GO/ITERATE; hoặc đã dùng vòng hai mà chưa GO; hoặc có NI harm đủ bằng chứng. Chuyển D2, C1 viết D2_PLAN với ít nhất hai model khác và phân lại việc. Nguồn lỗi/metric lỗi kỹ thuật chưa được chấm hợp lệ không biến thành scientific KILL; sửa hạ tầng theo ba phương án và ghi BLOCKED riêng, không chạy thêm phương pháp trên gate.

Nếu CI quá rộng khiến NI chưa chứng minh, không coi là harm có ý nghĩa. Vòng một có thể ITERATE chỉ khi E0 đã định trước tiêu chí uncertainty phù hợp và effect đạt nửa ngưỡng; bản LOCKED phải giải quyết điểm này rõ ràng, không để diễn giải sau outcome. C1 hiện giữ điều kiện NI đạt trong nhánh ITERATE để tránh mở đường cứu kết quả tùy ý.

## Lock receipt còn thiếu

E0_SHA=chưa có; SPLIT_SHA=6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571 (C1 ACK metadata; panel riêng từng event chưa khóa); TYPE_NI_TABLE_SHA=chưa có; C2_FREEZE=chưa có; C4_FREEZE=chưa có; SCORER_SHA=C4 partial handoff đã merge 212b6b0a21c238a053232a8c2e1780177e3aa76b, C3 scorer cuối chưa freeze; GATE_OPEN_COUNT=0. Khi đủ E0, viết lại thành luật cuối, không chỉ đổi nhãn trạng thái.
