# Diagnostic E2 đã được tổng hợp theo nguồn, không sửa waveform

C4 đã xác minh độc lập 350 bảng và 840 dòng theo nguồn của C3, giữ nguyên 140 hàng diagnostic gốc trên bốn nguồn/28 cặp. Cả oracle và bốn mức IAD đều có mean lag và mean absolute lag bằng 0, CI95 [0; 0], ở độ phân giải 8 mẫu. Đây là phép chẩn đoán thăm dò, không chứng minh sai lệch nhỏ hơn độ phân giải bằng 0 hoặc chất lượng nghe không có lỗi.

| Arm | n nguồn / cặp | Tỷ lệ RMS so với C [CI95] | Lag, mẫu [CI95] |
|---|---:|---|---|
| C_ORACLE_ROUNDTRIP | 4 / 28 | 1.0350815 [1.0245273; 1.0429040] | 0 [0; 0] |
| IAD_ORACLE_w0250 | 4 / 28 | 1.0150277 [1.0008409; 1.0292145] | 0 [0; 0] |
| IAD_ORACLE_w0500 | 4 / 28 | 0.99867690 [0.98201499; 1.0197945] | 0 [0; 0] |
| IAD_ORACLE_w0750 | 4 / 28 | 0.98536313 [0.96565264; 1.0133419] | 0 [0; 0] |
| IAD_ORACLE_w1000 | 4 / 28 | 0.97238461 [0.94713181; 1.0034206] | 0 [0; 0] |

Các số trên được chép và định dạng từ bảng C3 đã kiểm, không tính lại thống kê trên Mac. Estimator lấy trung bình biến thể trong từng nguồn, rồi trung bình đều các nguồn; bootstrap 10.000 lần, seed 20261120, dùng chung draw theo nguồn. CI95 là pointwise với n = 4, không phải kiểm định đồng thời hoặc căn cứ chọn w. Tỷ lệ RMS là mô tả biên độ, không là điểm fidelity hay quality.

Lag dùng cross-correlation chuẩn hóa theo năng lượng phần chồng lấn, cộng hai kênh, tìm trong ±0,25 giây; giá trị dương biểu thị candidate trễ hơn C. Bộ lọc resample_poly 1/8, Kaiser 5, padding 0 cho độ phân giải 8 mẫu gốc. Không alignment, fit gain, loại mẫu hoặc chỉnh scorer. Không có diagnostic flag; toàn bộ extrema và quan sát vẫn được giữ. Tỷ lệ chạm/vượt biên độ full scale chỉ đếm ngưỡng, không xác định flat-top clipping.

Phạm vi gồm C_ORACLE_ROUNDTRIP = D(E(C)) và bốn IAD oracle E2; không có DFT0, reference X/S/Cv hoặc cohort 28 nguồn mở rộng trong summary này. Cv vẫn là D(E(X)); không đồng nhất Cv với clean C hoặc C_ORACLE_ROUNDTRIP. Summary reference và DFT0, nếu cần, phải giữ provenance riêng và được C3 tính trên Kaggle. Bảng này không thay các so sánh fidelity ghép cặp hoặc bổ sung PQ/vocal/FAD còn thiếu.

C3 pin `ec4c2a5dc55a25dfaedc06c481dc8ef037492f10`; private `vanthinhh/sc203-c3-v33-iad-e2-diag-summary-r1`, version 1. Result SHA256 `3bcc7bad1a599e42d28cfb403240d34e51149f3fecf2cfbf04458499f48dca97`; raw diagnostic gốc `0626b3575744d54305f0d7d640792422b06e3a5ab2e7306ad3eac951bad2d84f`. C4 đã đọc lại private/source/version/result qua API và chạy đúng hàm metadata validator tại pin C3, đối chiếu original rows, request, split và source hashes. Không chạy worker thống kê hoặc model tại Mac.

Bằng chứng đầy đủ: `outputs/lanes/c4/scores/v33_iad_wave_summary/{intake.json,summary.json,tables.csv,source_rows.csv}`. Script tiếp nhận: `scripts/lanes/c4/intake_v33_diagnostic_summary.py`. Raw reference/IAD sidecar vẫn ở `v33_reference_wave_diagnostics/` và `v33_iad_wave_diagnostics/`; tổng hợp mới không ghi đè bằng chứng gốc.
