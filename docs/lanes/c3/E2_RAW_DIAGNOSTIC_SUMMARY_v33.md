# Chẩn đoán lag và gain E2 theo nguồn

Đã tổng hợp chẩn đoán waveform E2 trên Kaggle theo nguồn và nhóm lỗi; các tín hiệu được giữ raw, không dịch thời gian, không fit gain, không loại ngoại lai và không thay đổi điểm số.

Kết quả private `vanthinhh/sc203-c3-v33-iad-e2-diag-summary-r1`, version 1; JSON `outputs/lanes/c3/jobs/c3-v33-iad-e2-diag-summary-r1/collected/c3-v33-wave-diagnostic-summary/result.json` SHA256 `3bcc7bad1a599e42d28cfb403240d34e51149f3fecf2cfbf04458499f48dca97`; receipt `outputs/lanes/c3/provenance/c3-v33-iad-e2-diag-summary-r1_verified.json`; toàn bộ bảng nguồn/nhóm `outputs/lanes/c3/summaries/c3-v33-iad-e2-diag-summary-r1.csv`.

Có 140 dòng thuộc 4 nguồn. Trung bình variant trong từng nguồn rồi lấy trung bình đều nguồn. CI95 là bootstrap theo nguồn 10.000 lần, seed20261120; n=4 chỉ thăm dò, CI pointwise. Bảng một nguồn chỉ báo điểm, không CI. Các trường thiếu được giữ trong JSON và CSV; các nhóm lỗi có thể chồng lấn.

| Arm | Đại lượng | n nguồn / cặp | Mean [CI95] |
|---|---|---:|---|
| C_ORACLE_ROUNDTRIP | peak | 4 / 28 | 0.932014 [0.796042; 1] |
| C_ORACLE_ROUNDTRIP | rms_ratio_to_C | 4 / 28 | 1.03508 [1.02453; 1.0429] |
| C_ORACLE_ROUNDTRIP | lag_samples | 4 / 28 | 0 [0; 0] |
| C_ORACLE_ROUNDTRIP | absolute_lag_samples | 4 / 28 | 0 [0; 0] |
| C_ORACLE_ROUNDTRIP | correlation_at_peak | 4 / 28 | 0.888381 [0.834633; 0.930794] |
| C_ORACLE_ROUNDTRIP | full_scale_fraction | 4 / 28 | 0.000755606 [9.65207e-06; 0.0015131] |
| C_ORACLE_ROUNDTRIP | out_of_range_fraction | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0250 | peak | 4 / 28 | 0.922168 [0.766503; 1] |
| IAD_ORACLE_w0250 | rms_ratio_to_C | 4 / 28 | 1.01503 [1.00084; 1.02921] |
| IAD_ORACLE_w0250 | lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0250 | absolute_lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0250 | correlation_at_peak | 4 / 28 | 0.898897 [0.852063; 0.935547] |
| IAD_ORACLE_w0250 | full_scale_fraction | 4 / 28 | 0.000417945 [5.4614e-06; 0.00083043] |
| IAD_ORACLE_w0250 | out_of_range_fraction | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0500 | peak | 4 / 28 | 0.915364 [0.746092; 1] |
| IAD_ORACLE_w0500 | rms_ratio_to_C | 4 / 28 | 0.998677 [0.982015; 1.01979] |
| IAD_ORACLE_w0500 | lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0500 | absolute_lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0500 | correlation_at_peak | 4 / 28 | 0.906151 [0.864149; 0.938807] |
| IAD_ORACLE_w0500 | full_scale_fraction | 4 / 28 | 0.000274273 [3.27143e-06; 0.000545274] |
| IAD_ORACLE_w0500 | out_of_range_fraction | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0750 | peak | 4 / 28 | 0.911063 [0.73319; 1] |
| IAD_ORACLE_w0750 | rms_ratio_to_C | 4 / 28 | 0.985363 [0.965653; 1.01334] |
| IAD_ORACLE_w0750 | lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0750 | absolute_lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w0750 | correlation_at_peak | 4 / 28 | 0.910714 [0.871717; 0.940801] |
| IAD_ORACLE_w0750 | full_scale_fraction | 4 / 28 | 0.000201342 [1.6222e-06; 0.000401061] |
| IAD_ORACLE_w0750 | out_of_range_fraction | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w1000 | peak | 4 / 28 | 0.906655 [0.721255; 1] |
| IAD_ORACLE_w1000 | rms_ratio_to_C | 4 / 28 | 0.972385 [0.947132; 1.00342] |
| IAD_ORACLE_w1000 | lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w1000 | absolute_lag_samples | 4 / 28 | 0 [0; 0] |
| IAD_ORACLE_w1000 | correlation_at_peak | 4 / 28 | 0.913009 [0.875453; 0.941687] |
| IAD_ORACLE_w1000 | full_scale_fraction | 4 / 28 | 0.0001613 [5.67769e-07; 0.000322033] |
| IAD_ORACLE_w1000 | out_of_range_fraction | 4 / 28 | 0 [0; 0] |

Lag dương nghĩa là candidate trễ so với C; độ phân giải tám sample native và cửa sổ tìm ±0,25 giây chỉ phục vụ chẩn đoán. RMS ratio là tỷ lệ tuyến tính raw, không phải gain đã fit. Peak/clipping dựa trên PCM support [0,1320960), không phải nhãn nghe của con người.

Có 0 dòng mang cờ chẩn đoán đã định nghĩa trong sidecar gốc. JSON giữ nguyên diagnostics từng dòng và tối đa năm độ lệch lag/RMS lớn nhất cho mỗi arm; các cực trị chỉ được mô tả, không là tiêu chí loại bỏ hay chọn phương pháp. Bản tổng hợp không đọc audio và không gọi model/scorer. Mac chỉ kiểm provenance và định dạng các số đã tính trên Kaggle. Không dùng DEV_GATE, CONFIRM hay OFFICIAL.
