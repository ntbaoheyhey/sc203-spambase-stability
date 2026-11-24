# Oracle theo dải — validation thăm dò

## Verified

64 nguồn validation tái sử dụng; 192 waveform K ∈ {4,8,16} hoàn tất. Đây là oracle dùng target, có selection bias và không triển khai được như predictor. Không thay P1-full trên 329 train+val.

Transform và alpha grid khóa trước: Hann-STFT 2048/hop512, ERB partition, alpha ∈ {0,.25,.5,.75,1,1.25}, tối thiểu STFT-MSE theo band/frame rồi smoothing 5 frame. Kiểm synthetic identity và loss scalar brute-force đã lưu ở `band-oracle/synthetic-tests.json` và receipt từng nguồn. Không gọi đây là tối ưu toàn cục mel/PQ.

Headroom có hướng tốt hơn so với **hệ thống tốt nhất riêng từng nguồn** giữa copy và SonicMaster; số dương là tốt hơn. CI paired-source percentile 95%, 10.000 bootstrap, seed15007.

| Oracle | Metric | Trung bình | Headroom | CI95% |
|---|---|---:|---:|---|
| scalar_metric_oracle | mel_ssim | 0.926783 | +0.002578 | [+0.000178, +0.006270] |
| scalar_metric_oracle | mr_stft | 0.560055 | +0.027930 | [+0.015614, +0.042754] |
| scalar_metric_oracle | lsd | 7.909877 | +0.358051 | [+0.160204, +0.607600] |
| scalar_metric_oracle | si_sdr | 9.272126 | +0.785281 | [+0.569790, +1.007097] |
| scalar_metric_oracle | pq | 7.876464 | +0.026268 | [+0.016995, +0.037843] |
| K4 | mel_ssim | 0.832161 | -0.092045 | [-0.123613, -0.063300] |
| K4 | mr_stft | 0.539851 | +0.048134 | [+0.015201, +0.080355] |
| K4 | lsd | 8.451124 | -0.183196 | [-0.613678, +0.232408] |
| K4 | si_sdr | 8.397923 | -0.088922 | [-2.871033, +1.582566] |
| K4 | pq | 7.647248 | -0.202948 | [-0.299413, -0.119192] |
| K8 | mel_ssim | 0.854179 | -0.070026 | [-0.098024, -0.044661] |
| K8 | mr_stft | 0.551439 | +0.036546 | [-0.001173, +0.070825] |
| K8 | lsd | 8.709509 | -0.441581 | [-0.891886, -0.066168] |
| K8 | si_sdr | 8.635066 | +0.148220 | [-2.617324, +1.821005] |
| K8 | pq | 7.628799 | -0.221397 | [-0.324423, -0.130471] |
| K16 | mel_ssim | 0.859824 | -0.064382 | [-0.092335, -0.039531] |
| K16 | mr_stft | 0.548942 | +0.039043 | [+0.002365, +0.073018] |
| K16 | lsd | 8.654335 | -0.386407 | [-0.799188, -0.043592] |
| K16 | si_sdr | 8.819618 | +0.332772 | [-2.445863, +2.020808] |
| K16 | pq | 7.610228 | -0.239968 | [-0.347931, -0.144827] |

Oracle scalar chọn alpha riêng cho từng metric nên không phải một phương pháp đa mục tiêu chung. Bảng so với max(mean(copy), mean(SonicMaster)) cũng có đầy đủ ở `outputs/v15_20261107T234821Z/statistics-band/summary.csv`; không lẫn hai loại baseline.

Các K cải thiện trung bình MR-STFT nhưng giảm mel-SSIM và PQ. CI headroom PQ so với per-source best đều âm. K8/K16 còn có CI LSD âm theo cách so sánh này. Không có căn cứ tuyên bố Pareto-dominance hoặc mở gate M3 full. Không chọn K dựa trên test, không chấm test83.

## Assumed

Predictor triển khai có thể đạt một phần headroom hay không chưa biết. Mọi kết luận về 329 train+val vẫn chờ R2. Kết quả âm trên metric này không quyết định cảm nhận người nghe.
