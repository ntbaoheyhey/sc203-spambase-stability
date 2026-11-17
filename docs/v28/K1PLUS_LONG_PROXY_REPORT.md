# K1+ — chẩn đoán long-proxy đã khóa

Đã đọc và kiểm SHA 23 outputs của `aajayagh/sc203-v26-k1plus-score-long-proxy-r1` lúc 2026-11-17T17:38:09.558485+00:00. Các số dưới đây lấy trực tiếp từ `outputs/v25/jobs/v26-k1plus-score-long-proxy-r1/collected/long-score/`; không tính lại metric hoặc CI trên Mac.

Phạm vi: 16 nguồn TRAIN, 80 cặp so sánh trên proxy 90 s lặp cùng interval; `natural_contiguous_90s=false`. Cùng support 3.966.960 samples; bỏ cửa sổ giao các đoạn [29;31] và [59;61] s theo worker đã khóa. Không áp lag-alignment lên waveform. Bootstrap 10000 lần theo nguồn, seed 20261117; các cửa sổ phụ thuộc không tăng n.

## Hình học đã đo

| Contrast | Ước lượng lag | Lag span, samples (CI95) | Slope, samples/s (CI95) |
|---|---|---|---|
| S_off-S_fix | xcorr | 8160.0625 [8159.6250; 8160.4375] | -95.6054 [-96.9164; -93.9289] |
| S_off-S_fix | gcc_phat | 8160.0000 [8160.0000; 8160.0000] | -97.1681 [-98.2532; -96.1575] |
| S_corrected-S_fix | xcorr | 72.5000 [0.5000; 215.7500] | 0.0610 [-0.0014; 0.1840] |
| S_corrected-S_fix | gcc_phat | 2091.0000 [896.0000; 3456.0000] | -0.8709 [-1.9170; 0.0721] |
| S_off-C | xcorr | 9685.5000 [8622.8438; 10856.8219] | -82.4914 [-93.3295; -69.4092] |
| S_off-C | gcc_phat | 19158.3125 [16609.2484; 21664.1531] | -61.4051 [-73.9639; -47.2124] |
| S_fix-C | xcorr | 3740.2500 [2150.9703; 5458.4453] | 3.9621 [-0.6763; 9.3303] |
| S_fix-C | gcc_phat | 13493.5000 [8822.3969; 18131.7500] | 0.8611 [-5.1620; 6.9986] |
| S_corrected-C | xcorr | 3740.2500 [2150.9703; 5458.4453] | 4.1429 [-0.5667; 9.6343] |
| S_corrected-C | gcc_phat | 13709.0000 [8996.6000; 18285.9469] | -0.3604 [-6.0873; 5.0964] |

Bảng từ [source-ci.json](../../outputs/v25/jobs/v26-k1plus-score-long-proxy-r1/collected/long-score/source-ci.json). Xcorr và GCC-PHAT đều cho lag span xấp xỉ 8.160 samples giữa official stitch và true-start restitch. Tuy nhiên hai estimator không cho cùng lag span với S_corrected−S_fix; giữ cả hai, không chọn estimator theo kết quả. Slope mô tả thay đổi lag qua crossfade, không phải sai số tốc độ clock vật lý. Các local seam deltas không mặc nhiên bằng bước clock 2.040 samples; [seam-ci.json](../../outputs/v25/jobs/v26-k1plus-score-long-proxy-r1/collected/long-score/seam-ci.json) giữ toàn bộ.

## Giới hạn và gate

Kết quả worker là `INCONCLUSIVE_FULLSONG_GENERALITY`; 0 nhãn được tạo. Đây là chẩn đoán hình học trên proxy, không phải bằng chứng chất lượng full-song tự nhiên hoặc robotic. Không có PQ/ViSQOL full-song trong phép thử này. Wall time scorer 373.389 s, chỉ là chi phí diagnostics; không gộp thành runtime inference.

Điều kiện long-proxy của K7 đã có evidence; v28a vẫn giữ K7 đóng cho tới verdict scale K1+. Không tạo thêm code, fixture hoặc prereg K7. F8 vẫn trống; official test và panel192 không được dùng.

## Prior art và phạm vi đóng góp

[Upstream PR #5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), mở ngày 24/08/2026, đã mô tả shortfall 2.040 samples và VAE-native clock geometry. Metadata/head và diff đã lưu tại `outputs/v27/provenance/upstream_pr5/`; [đối chiếu](../v27/UPSTREAM_PRIOR_ART.md) phân biệt geometry với điều kiện dừng chunk. SC203 không nhận clock fix là phát hiện mới. Phần có thể đóng góp là bỏ chunk dư và bằng chứng ghép cặp/CI/runtime, còn phụ thuộc scale và generality.
