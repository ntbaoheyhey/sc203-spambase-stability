# Chẩn đoán waveform E2 theo nguồn

Bản tổng hợp Kaggle không phát hiện lag ở độ phân giải tám mẫu trong cohort bốn nguồn/28 cặp. RMS thay đổi theo mức w; kết quả này không chứng minh âm thanh hết lỗi và không là cơ sở chọn w.

C3 pin `ec4c2a5dc55a25dfaedc06c481dc8ef037492f10`, private v1 `vanthinhh/sc203-c3-v33-iad-e2-diag-summary-r1`. Result SHA256 `3bcc7bad1a599e42d28cfb403240d34e51149f3fecf2cfbf04458499f48dca97`. C2 đã đối chiếu nguyên bytes, source/submission/API và giữ nguyên 140 dòng chẩn đoán gốc; 350 bảng và 840 dòng theo nguồn. Không đọc audio, tính vector, metric hoặc bootstrap trên Mac.

Kaggle lấy trung bình variant trong mỗi nguồn, rồi trung bình đều các nguồn; bootstrap theo nguồn 10.000 lần, seed 20261120. CI95 là pointwise, thăm dò với n = 4. Các nhóm lỗi chồng lấn; bảng một nguồn chỉ có điểm, không CI.

| Arm | RMS/C [CI95] | Lag mẫu [CI95] | Tỷ lệ mẫu chạm full scale [CI95] | n nguồn / cặp |
|---|---|---|---|---:|
| C_ORACLE_ROUNDTRIP | 1.03508149 [1.02452729; 1.04290397] | 0 [0; 0] | 0.000755605772 [9.65207122e-06; 0.00151310411] | 4 / 28 |
| IAD_ORACLE_w0250 | 1.0150277 [1.00084087; 1.02921452] | 0 [0; 0] | 0.000417945499 [5.46139604e-06; 0.000830429601] | 4 / 28 |
| IAD_ORACLE_w0500 | 0.998676896 [0.982014992; 1.01979448] | 0 [0; 0] | 0.000274272931 [3.2714303e-06; 0.000545274432] | 4 / 28 |
| IAD_ORACLE_w0750 | 0.985363135 [0.965652636; 1.0133419] | 0 [0; 0] | 0.000201341665 [1.62219684e-06; 0.000401061133] | 4 / 28 |
| IAD_ORACLE_w1000 | 0.972384611 [0.947131807; 1.00342062] | 0 [0; 0] | 0.00016130044 [5.67768895e-07; 0.00032203311] | 4 / 28 |

Lag đo bằng cross-correlation stereo-summed trên cửa sổ tìm ±0,25 giây, bước tám mẫu native; giá trị dương nghĩa là candidate trễ so với C. Cả signed lag và absolute lag trong bảng all đều 0 [0; 0]. Không dịch tín hiệu theo kết quả chẩn đoán. RMS ratio là tỷ lệ tuyến tính thô, không phải gain được fit.

Mọi nhánh có out-of-range fraction bằng 0 trong bảng all, nhưng full-scale fraction không bằng 0. Bộ đếm ngưỡng này không chẩn đoán flat-top clipping. Renderer hiện clamp trước crossfade; vì vậy không dùng zero out-of-range làm bằng chứng decoder không tạo overshoot trước clamp.

Bảng dưới giữ đủ năm mức w trong từng nhóm; đây là mô tả gain raw, không xếp hạng hoặc chọn mức điều khiển.

| Nhóm | Arm | n nguồn / cặp | RMS/C [CI95] |
|---|---|---:|---|
| Amplitude | C_ORACLE_ROUNDTRIP | 4 / 14 | 1.03508149 [1.02452729; 1.04290397] |
| Amplitude | IAD_ORACLE_w0250 | 4 / 14 | 1.01775988 [1.00304429; 1.03247547] |
| Amplitude | IAD_ORACLE_w0500 | 4 / 14 | 1.00478699 [0.987740557; 1.02553383] |
| Amplitude | IAD_ORACLE_w0750 | 4 / 14 | 0.995207192 [0.97829332; 1.02108359] |
| Amplitude | IAD_ORACLE_w1000 | 4 / 14 | 0.985973159 [0.9631985; 1.0151226] |
| Dynamics | C_ORACLE_ROUNDTRIP | 3 / 6 | 1.04032446 [1.0355751; 1.04534693] |
| Dynamics | IAD_ORACLE_w0250 | 3 / 6 | 1.02430316 [1.0037279; 1.04710375] |
| Dynamics | IAD_ORACLE_w0500 | 3 / 6 | 1.01155788 [0.982222996; 1.05019961] |
| Dynamics | IAD_ORACLE_w0750 | 3 / 6 | 1.0025833 [0.9684381; 1.05481128] |
| Dynamics | IAD_ORACLE_w1000 | 3 / 6 | 0.99479911 [0.959971184; 1.05717168] |
| EQ | C_ORACLE_ROUNDTRIP | 4 / 14 | 1.03508149 [1.02452729; 1.04290397] |
| EQ | IAD_ORACLE_w0250 | 4 / 14 | 1.0142088 [1.00008798; 1.02918093] |
| EQ | IAD_ORACLE_w0500 | 4 / 14 | 0.995672263 [0.97822147; 1.01878017] |
| EQ | IAD_ORACLE_w0750 | 4 / 14 | 0.979380304 [0.959947453; 1.0105819] |
| EQ | IAD_ORACLE_w1000 | 4 / 14 | 0.963138252 [0.938293375; 1.00138196] |
| Reverb | C_ORACLE_ROUNDTRIP | 3 / 6 | 1.03342488 [1.0193526; 1.04534693] |
| Reverb | IAD_ORACLE_w0250 | 3 / 6 | 0.997678837 [0.98792007; 1.00845542] |
| Reverb | IAD_ORACLE_w0500 | 3 / 6 | 0.968185228 [0.95555574; 0.97487742] |
| Reverb | IAD_ORACLE_w0750 | 3 / 6 | 0.943166037 [0.935619346; 0.952777431] |
| Reverb | IAD_ORACLE_w1000 | 3 / 6 | 0.920012517 [0.90815329; 0.927172104] |
| Stereo | C_ORACLE_ROUNDTRIP | 2 / 4 | 1.03234976 [1.0193526; 1.04534693] |
| Stereo | IAD_ORACLE_w0250 | 2 / 4 | 1.00794977 [1.00022159; 1.01567796] |
| Stereo | IAD_ORACLE_w0500 | 2 / 4 | 0.985012269 [0.981751094; 0.988273444] |
| Stereo | IAD_ORACLE_w0750 | 2 / 4 | 0.962395334 [0.961865154; 0.962925513] |
| Stereo | IAD_ORACLE_w1000 | 2 / 4 | 0.938230337 [0.935334666; 0.941126007] |

Không có dòng mang cờ chẩn đoán trong sidecar gốc. Các cực trị lag/RMS vẫn được giữ nguyên, không loại ngoại lai, fit gain hoặc sửa waveform. Đây là năm nhánh oracle/IAD; summary này không bao gồm DFT0, nên không suy chẩn đoán DFT0 từ nó. Các CI diagnostic riêng cũng không thay thế CI contrast quality.

Bằng chứng đầy đủ: `outputs/lanes/c2/scores/iad_e2_diagnostic_summary_v33/{result,intake}.json` và `tables.csv`; verifier `scripts/lanes/c2/intake_diagnostic_summary_v33.py`. Đọc cùng E2_PAIRED_FAST_v33.md; PQ, ViSQOL, vocal và FAD của IAD vẫn cần kết quả C3. Giữ nguyên recipe E3, mọi nguồn và ngân sách.

Renderer cũng đã lưu `raw_chunk_peak` và `raw_chunk_clipped_fraction` trong `outputs/lanes/c2/jobs/c2-iad-render-e2-p001-r1/collected/iad-render/manifest.json`. Chúng đo trước clamp trên các chunk có overlap/padding, khác support của bảng waveform trên. C2 chưa tính thêm summary/CI từ chúng; C3 sở hữu tổng hợp theo nguồn nếu dùng.
