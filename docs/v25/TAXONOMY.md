# Taxonomy lỗi — M2 đóng DONE WITH GAPS

Trạng thái: **M2 DONE WITH GAPS**, sau freeze M1 và W4 COMPLETE. Tài liệu này tách các nhóm suy giảm đầu vào đã biết khỏi nhóm lỗi đầu ra cần hai bộ phát hiện độc lập. Chín aggregate E1–E9 đều hoàn tất, cộng E2m đã hoàn tất; chưa có cặp đạt chuẩn; không suy “không có lỗi” từ việc chưa đo được lỗi. M1 đã chốt, W4 đã chạy sau freeze; không gia hạn hoặc mở lại taxonomy.

## Câu trả lời cho mentor

Chưa xác nhận được ba nhóm lỗi, kể cả giọng robot. Không điền nhóm bằng metric chất lượng chung hoặc bằng quan sát spectrogram. Sau freeze không có cặp đạt chuẩn, bảng hiện diện và quy nguồn giữ `NA`; W4 xác nhận lựa chọn rỗng theo đúng quy tắc đã khóa. Kết quả âm này là giới hạn của hệ đo hiện có, không phải bằng chứng SonicMaster không tạo lỗi.

| Nội dung | Đã kiểm | Điều chưa thể kết luận |
|---|---|---|
| Bộ mẫu | 192 nguồn: 96 có giọng hát, 96 không có giọng hát; sáu nhóm đầu vào × 32 nguồn | Tỷ lệ lỗi tự nhiên trong toàn bộ dữ liệu |
| Kiểm chứng bộ phát hiện | E1–E9 đủ coverage 40/40; đã có đủ chín aggregate; không mã nào có cặp đạt đủ cổng ở cả C/Cv | Coverage không thay thế validation hoặc agreement trên panel |
| Hiện diện lỗi và quy nguồn | Quy tắc TRAIN và các đối chứng đã khóa | Khi chưa có pair, present/severity/attribution = NA, không phải 0 |
| Metric | W3 đã hoàn tất toàn panel; 16 lần chấm lặp có 2.960 giá trị khớp | Chưa có metric theo nhóm lỗi được xác nhận |
| Nhóm stereo | Sai số thuộc tính stereo giảm; các metric mono không phản ánh đầy đủ phần sửa không gian | Không dùng mô tả TEST này để chọn detector hoặc phương pháp |

*Bảng trạng thái đo lường, chưa phải bảng tỷ lệ lỗi. Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.*

## Quy tắc giữ nguyên sau freeze

Mỗi tai cần AUC mức trung bình ≥ 0,85, swap ≥ 0,90, false alarm trên identical và harmless ≤ 10%, đủ ít nhất 40 nguồn hợp lệ ở cả C và Cv. Hai tai phải khác họ đặc trưng. Miền có giọng hát không xác nhận miền không có giọng hát; ViSQOL mono không tạo cặp xác nhận thuộc tính spatial. Tất cả ngưỡng được học từ TRAIN.

Chỉ cặp đã qua validation mới được áp dụng trên panel để kiểm agreement: κ ≥ 0,40 hoặc Spearman ≥ 0,50. Nhóm giọng robot được ưu tiên nếu đủ chuẩn; sau đó tối đa hai nhóm theo prevalence đã khóa, với điều kiện miền không có giọng hát. Ngưỡng 15%, hoặc fallback 10% có ghi cờ, không được dùng để cứu mã chưa validate. Thiếu điều kiện thì báo ít hơn ba nhóm.

CSV bàn giao giữ đủ định danh mẫu, phiên bản và mã. Mã không đo được có `missing_reason`, không gán “absent”. Wrapper attribution luôn NA vì panel thiếu đầu ra wrapper chính thức ghép cặp. Bộ 192 thuộc TEST và chỉ mô tả: không học ngưỡng, chỉnh phương pháp hoặc chọn cấu hình trên các kết quả này.

## Đối chứng mô tả hiện có

SonicMaster cải thiện cả năm metric so với chỉ mã hóa–giải mã trên toàn panel. So với bản sạch qua codec, ViSQOL thấp hơn ở năm nhóm đầu vào; khoảng cách lớn nhất ở nhiều suy giảm kết hợp và âm vang. Đây là khoảng cách theo đối chứng, chưa chứng minh cơ chế gây lỗi.

Nhóm stereo cần đọc bằng sai số thuộc tính stereo chính thức: sai số ở đầu vào 0,492, chỉ mã hóa–giải mã 0,492, SonicMaster 0,143 và bản sạch qua codec 0,010; SonicMaster trừ chỉ mã hóa–giải mã là −0,348 [−0,402; −0,299]. Không đổi nhóm đầu vào này thành nhóm lỗi đã xác nhận.

Các số và CI được chép từ [W3_METRICS.md](W3_METRICS.md), không tính lại trên Mac. Chi tiết validation và hash ở [MACHINE_LISTENING_VALIDATION.md](MACHINE_LISTENING_VALIDATION.md); quy tắc ở [MACHINE_LISTENING_PROTOCOL_v2.md](MACHINE_LISTENING_PROTOCOL_v2.md). W4 COMPLETE: 192 nguồn, 0 nhóm được xác nhận, không mã measured. Đã xuất [presence CSV](../../outputs/v25/w2_presence.csv) và [input/output CSV](../../outputs/v25/w2_input_vs_output.csv); [receipt](../../outputs/v25/provenance/mentor_tables_export.json) ghi 16896 và 2112 hàng. Đây là xuất metadata với 0 metric mới, không fit ngưỡng hoặc chọn phương pháp. M2 đóng DONE WITH GAPS, không mở thêm taxonomy.
