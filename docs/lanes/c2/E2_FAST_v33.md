# E2: điểm nhanh đã được C2 xác minh độc lập

C3 đã chấm đầy đủ 168 hàng của sáu arm trên 28 cặp thuộc bốn nguồn DEV_FIT. C2 đã đọc lại private kernel, version, source và result trực tiếp từ Kaggle, đối chiếu từng hàng với request gốc và scorer đã khóa. Đây là hồ sơ tiếp nhận điểm fast thô. Bảng mean/paired delta/CI theo nguồn nay đã được kiểm độc lập và trình bày trong E2_PAIRED_FAST_v33.md; PQ, ViSQOL, vocal và FAD vẫn thiếu, chưa chọn w hoặc kết luận Pareto.

| Arm | Số nguồn | Số cặp / hàng | CI theo nguồn |
|---|---:|---:|---|
| C_ORACLE_ROUNDTRIP | 4 | 28 | Xem E2_PAIRED_FAST_v33.md |
| IAD_ORACLE_w0250 | 4 | 28 | Xem E2_PAIRED_FAST_v33.md |
| IAD_ORACLE_w0500 | 4 | 28 | Xem E2_PAIRED_FAST_v33.md |
| IAD_ORACLE_w0750 | 4 | 28 | Xem E2_PAIRED_FAST_v33.md |
| IAD_ORACLE_w1000 | 4 | 28 | Xem E2_PAIRED_FAST_v33.md |
| DFT0_ORACLE | 4 | 28 | Xem E2_PAIRED_FAST_v33.md |

Mỗi hàng có Mel-SSIM, Multi-Mel-SNR, LSD, KL và các proxy lỗi áp dụng cho biến thể đó. C3 giữ missingness ở từng endpoint; “đủ hàng” không đồng nghĩa mọi metric đều xác định. Hai request IAD và DFT0 giữ nguyên hash riêng, cùng C/X/reference binding, support [0, 1320960), không align hoặc fit gain bên ngoài scorer. Không tính metric, mean, hiệu hoặc bootstrap trên Mac.

Nguồn C3 bất biến: f966382c65b6a6f4476d4ebd46ba9a2fd9195795, được C3-071 xác nhận. Scorer aa1b21ce3106d75e6d771af9cf671dc9d2008ecc giữ nguyên bytes.

| Kết quả | SHA256 | Bản sao C2 |
|---|---|---|
| IAD / oracle, 140 hàng | 89d3512110dc2abb2f3932ffb0695a87d0b78a5c6575900faa32e9f4df4f8bb2 | outputs/lanes/c2/scores/iad_e2_fast_v33/ |
| DFT0, 28 hàng | 713a97170b03a44a44e6bb126b3b9ed6d6e5ee25d6ebd27d39db5e5d4e6e3a67 | outputs/lanes/c2/scores/dft0_e2_fast_v33/ |
| Chẩn đoán dạng sóng IAD / oracle, 140 hàng | 0626b3575744d54305f0d7d640792422b06e3a5ab2e7306ad3eac951bad2d84f | outputs/lanes/c2/scores/iad_e2_wave_diagnostics_v33/ |

Mỗi thư mục giữ result.json nguyên bytes và intake.json ghi cách kiểm. Chẩn đoán có chín controls PASS về tín hiệu đồng nhất, gain, delay hai hướng, polarity, tín hiệu im lặng và hằng. C2 xác minh toàn bộ geometry và PCM bindings; chưa tổng hợp phân bố lag/gain, không dùng controls để nhận rằng mọi waveform đều không có lỗi thời gian.

Cách ghép sáu arm và báo năm nhóm nằm trong E2_E3_ANALYSIS_v33.md. DFT0 mở toàn decoder với 78.122.626 tham số học; IAD có 229.856. Vì vậy đây là so hai chiến lược thích nghi cùng recipe, chưa là ablation X ở cùng capacity. Chưa có G1 verdict. Kết quả tổng hợp mới nằm trong E2_PAIRED_FAST_v33.md.

Gói full đã sửa lỗi đọc result bị cắt và bổ sung kiểm thiết bị thực theo C2-082. C2 chạy lại sáu kiểm tra hạ tầng trên fake worker, đều PASS; kiểm thiết bị thực sẽ diễn ra trên Kaggle. Draft r2 của C3-071 vẫn chưa được cấp quyền GPU. Audit hợp nhất đã được C2 kiểm độc lập tại f94b6271da:265 tài sản khớp. Reservation4GPU-giờ đã push; final package/source9e0349cd đã đối chiếu PASS. C2-086 sẽ có hiệu lực sau commit/push phê duyệt và thông điệp cụ thể, kèm fresh admission của C3.
