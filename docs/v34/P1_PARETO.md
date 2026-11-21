Trên 12/32 nguồn DEV_FIT32 đủ lưới 11 mức ở w=1, E3 trừ blend tại PQ khớp đạt +0.10071 Mel-SSIM [+0.06713, +0.12978] và +0.35526 dB Multi-Mel-SNR [-0.11261, +0.89540] (CI95 có điều kiện theo nguồn, 9999/10000 lượt có giao).

# P1 · Đường biên fidelity–quality

Các kết quả là thăm dò trên nhạc thuộc danh mục huấn luyện của SonicMaster. CSV của C3 cung cấp CI95 pointwise theo nguồn. Với các hiệu ở PQ khớp, C3 dựng lại đường so sánh trong từng lượt bootstrap. Các bảng ghi số nguồn, số lượt thiếu giao và phạm vi từng khoảng. G1 chưa mở.

![PQ, fidelity và các hiệu E3 trừ blend trên các nguồn đủ lưới](P1_PARETO.png)

## DEV_FIT32

| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] | ViSQOL [CI95] |
|---|---:|---:|---:|---:|---:|
| C | 32 | 7.864 [7.683, 8.010] | 1.000 [1.000, 1.000] | 183.794 [180.727, 186.662] | 4.732 [4.732, 4.732] |
| IAD thực dụng w=0 | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | — |
| IAD thực dụng w=0.25 | 32 | 7.619 [7.375, 7.826] | 0.679 [0.658, 0.700] | 5.950 [5.328, 6.541] | — |
| IAD thực dụng w=0.5 | 32 | 7.570 [7.327, 7.784] | 0.733 [0.714, 0.751] | 6.141 [5.536, 6.726] | — |
| IAD thực dụng w=0.75 | 32 | 7.523 [7.277, 7.746] | 0.763 [0.744, 0.780] | 6.113 [5.510, 6.699] | — |
| IAD thực dụng w=1 | 32 | 7.468 [7.215, 7.700] | 0.775 [0.756, 0.792] | 6.004 [5.390, 6.601] | — |
| S | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | 3.822 [3.745, 3.897] |
| Blend α=0.1 | 32 | — | 0.642 [0.619, 0.665] | 5.727 [5.077, 6.373] | — |
| Blend α=0.2 | 32 | — | 0.659 [0.636, 0.681] | 5.881 [5.247, 6.529] | — |
| Blend α=0.3 | 32 | — | 0.676 [0.654, 0.697] | 5.953 [5.331, 6.590] | — |
| Blend α=0.4 | 32 | — | 0.693 [0.672, 0.713] | 5.980 [5.359, 6.616] | — |
| Blend α=0.5 | 32 | — | 0.710 [0.690, 0.729] | 5.975 [5.342, 6.617] | — |
| Blend α=0.6 | 32 | — | 0.726 [0.706, 0.744] | 5.943 [5.294, 6.611] | — |
| Blend α=0.7 | 32 | — | 0.739 [0.720, 0.757] | 5.886 [5.205, 6.584] | — |
| Blend α=0.8 | 32 | — | 0.750 [0.731, 0.767] | 5.790 [5.062, 6.549] | — |
| Blend α=0.9 | 32 | — | 0.757 [0.739, 0.774] | 5.642 [4.818, 6.536] | — |
| X | 32 | 7.049 [6.784, 7.299] | 0.784 [0.765, 0.802] | 9.271 [7.722, 10.863] | 3.669 [3.537, 3.793] |
| Cv(X) | 32 | 6.970 [6.674, 7.248] | 0.567 [0.544, 0.591] | 3.131 [2.573, 3.696] | 3.272 [3.141, 3.395] |
| M1 | 32 | — | 0.749 [0.725, 0.773] | 9.420 [7.926, 10.960] | — |
| IAD-S w=0 | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | — |
| IAD-S w=0.25 | 32 | 7.653 [7.412, 7.850] | 0.637 [0.615, 0.659] | 5.421 [4.787, 6.035] | — |
| IAD-S w=0.5 | 32 | 7.641 [7.402, 7.837] | 0.640 [0.619, 0.662] | 5.427 [4.792, 6.039] | — |
| IAD-S w=0.75 | 32 | 7.609 [7.367, 7.808] | 0.640 [0.620, 0.662] | 5.406 [4.771, 6.019] | — |
| IAD-S w=1 | 32 | 7.569 [7.324, 7.776] | 0.638 [0.617, 0.659] | 5.367 [4.736, 5.973] | — |

## Bốn nguồn E2 ban đầu

| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] | ViSQOL [CI95] |
|---|---:|---:|---:|---:|---:|
| C | 4 | 7.311 [6.381, 8.072] | 1.000 [1.000, 1.000] | 188.691 [178.668, 195.549] | 4.732 [4.732, 4.732] |
| IAD thực dụng w=0 | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | — |
| IAD thực dụng w=0.25 | 4 | 7.308 [6.256, 8.130] | 0.676 [0.640, 0.719] | 6.593 [5.687, 7.687] | — |
| IAD thực dụng w=0.5 | 4 | 7.225 [6.108, 8.125] | 0.739 [0.704, 0.785] | 6.960 [6.303, 7.863] | — |
| IAD thực dụng w=0.75 | 4 | 7.135 [5.945, 8.089] | 0.776 [0.739, 0.820] | 7.031 [6.347, 7.854] | — |
| IAD thực dụng w=1 | 4 | 7.072 [5.866, 8.046] | 0.793 [0.755, 0.838] | 7.082 [6.363, 7.839] | — |
| S | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | 3.811 [3.783, 3.841] |
| Blend α=0.1 | 4 | 7.328 [6.350, 8.115] | 0.635 [0.586, 0.683] | 6.184 [4.716, 7.625] | 3.817 [3.798, 3.837] |
| Blend α=0.2 | 4 | 7.243 [6.203, 8.089] | 0.658 [0.603, 0.712] | 6.341 [5.083, 7.586] | 3.848 [3.842, 3.853] |
| Blend α=0.3 | 4 | 7.172 [6.138, 8.060] | 0.678 [0.622, 0.735] | 6.309 [5.251, 7.367] | 3.872 [3.829, 3.912] |
| Blend α=0.4 | 4 | 7.108 [6.081, 8.029] | 0.697 [0.641, 0.752] | 6.199 [5.329, 7.069] | 3.887 [3.790, 3.967] |
| Blend α=0.5 | 4 | 7.048 [6.011, 7.993] | 0.713 [0.661, 0.765] | 6.041 [5.354, 6.728] | 3.894 [3.734, 4.016] |
| Blend α=0.6 | 4 | 6.983 [5.934, 7.947] | 0.728 [0.681, 0.776] | 5.839 [5.343, 6.334] | 3.893 [3.663, 4.058] |
| Blend α=0.7 | 4 | 6.911 [5.840, 7.888] | 0.743 [0.697, 0.784] | 5.582 [5.289, 5.899] | 3.889 [3.579, 4.094] |
| Blend α=0.8 | 4 | 6.835 [5.746, 7.820] | 0.758 [0.712, 0.792] | 5.205 [5.019, 5.378] | 3.879 [3.489, 4.126] |
| Blend α=0.9 | 4 | 6.749 [5.649, 7.751] | 0.773 [0.729, 0.802] | 4.525 [4.208, 4.841] | 3.863 [3.404, 4.149] |
| X | 4 | 6.622 [5.637, 7.601] | 0.814 [0.792, 0.827] | 6.606 [3.206, 10.007] | 3.785 [3.301, 4.118] |
| Cv(X) | 4 | 6.696 [5.725, 7.642] | 0.557 [0.514, 0.600] | 2.343 [1.502, 3.183] | 3.257 [2.925, 3.555] |
| M1 | 4 | 7.170 [6.171, 7.951] | 0.745 [0.721, 0.771] | 7.791 [3.879, 11.703] | 3.888 [3.729, 4.028] |
| POST | 4 | 7.388 [6.458, 8.159] | 0.593 [0.559, 0.626] | 5.421 [3.792, 6.908] | 3.607 [3.521, 3.688] |
| IAD-S w=0 | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | — |
| IAD-S w=0.25 | 4 | 7.468 [6.673, 8.146] | 0.630 [0.590, 0.669] | 5.727 [4.345, 6.939] | — |
| IAD-S w=0.5 | 4 | 7.505 [6.784, 8.138] | 0.635 [0.596, 0.674] | 5.787 [4.489, 6.945] | — |
| IAD-S w=0.75 | 4 | 7.496 [6.794, 8.111] | 0.637 [0.599, 0.676] | 5.816 [4.601, 6.916] | — |
| IAD-S w=1 | 4 | 7.457 [6.719, 8.086] | 0.636 [0.598, 0.674] | 5.815 [4.695, 6.840] | — |
| DFT0 oracle | 4 | 7.492 [6.856, 7.996] | 0.680 [0.637, 0.717] | 10.432 [7.798, 13.021] | 4.031 [3.940, 4.137] |
| IAD oracle w=0 · Cv sạch | 4 | 7.378 [6.420, 8.118] | 0.660 [0.620, 0.697] | 9.709 [6.570, 12.661] | 3.989 [3.878, 4.108] |
| IAD oracle w=0.25 | 4 | 7.377 [6.392, 8.106] | 0.681 [0.643, 0.716] | 10.363 [7.741, 12.935] | 4.032 [3.932, 4.143] |
| IAD oracle w=0.5 | 4 | 7.296 [6.205, 8.085] | 0.707 [0.673, 0.742] | 10.825 [8.571, 13.135] | 4.082 [4.006, 4.164] |
| IAD oracle w=0.75 | 4 | 7.217 [6.058, 8.068] | 0.730 [0.699, 0.766] | 11.057 [8.998, 13.245] | 4.106 [4.056, 4.160] |
| IAD oracle w=1 | 4 | 7.146 [5.934, 8.053] | 0.748 [0.718, 0.785] | 11.098 [9.010, 13.286] | 4.089 [4.066, 4.112] |

Điểm w=0 của E2 là D(E(C)). Cv(X) là D(E(X)). Dấu gạch biểu thị metric thiếu dữ liệu trên quần thể đang xét. Các điểm tọa độ tuyệt đối cần đủ PQ, Mel-SSIM và Multi-Mel-SNR cho cùng nguồn và cặp. C là mốc sạch tự tham chiếu trong bảng. [Bảng điểm và độ phủ của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-post-tables-r1/arm_summary.csv)

## Bộ hậu lọc POST trên bốn nguồn E2

C3 cân đều bốn nguồn, mỗi nguồn có bảy biến thể. Các khoảng là CI95 pointwise theo nguồn. PQ của POST thuộc cùng bốn nguồn đã có Mel-SSIM và Multi-Mel-SNR.

| Chỉ số | Nguồn / cặp | POST [CI95] | POST trừ S [CI95] |
|---|---:|---:|---:|
| Audiobox PQ | 4 / 28 | 7.38814 [6.45765, 8.15900] | +0.01317 [+0.00137, +0.02424] |
| ViSQOL | 4 / 28 | 3.60673 [3.52080, 3.68778] | -0.20421 [-0.27424, -0.12168] |

[Điểm POST và các hiệu ghép của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-complements-r1/post_summary.csv)

## Nội suy theo trung bình trên panel 4 nguồn (11 mức blend)

Trên 4 nguồn của panel ban đầu, 4/5 điểm IAD thực dụng nằm trong miền PQ của blend có trung bình cao hơn ở cả Mel-SSIM và Multi-Mel-SNR.

| Điểm của panel ban đầu (n=4) | PQ mục tiêu | Δ Mel-SSIM | Δ Multi-Mel-SNR (dB) |
|---|---:|---:|---:|
| IAD thực dụng w=0 | 7.375 | -0.0000 | -0.000 |
| IAD thực dụng w=0.25 | 7.308 | +0.0364 | +0.372 |
| IAD thực dụng w=0.5 | 7.225 | +0.0760 | +0.628 |
| IAD thực dụng w=0.75 | 7.135 | +0.0868 | +0.786 |
| IAD thực dụng w=1 | 7.072 | +0.0868 | +0.977 |

Các điểm ngoài miền blend không được ngoại suy. Bảng trình bày toàn bộ các mức w có thể ghép. Đường nội suy nối các cấu hình đã chấm; nó không tạo waveform ở alpha trung gian. M1 và DFT0 trên hình là các điểm đo trực tiếp.


**S so với X trên 32 nguồn.** Các hiệu dưới đây dùng cùng 224 cặp. C3 đã tính CI95 theo nguồn cho X trừ S. Bảng đảo dấu cả hiệu lẫn hai đầu mút để đọc theo chiều phục hồi.

| Metric | Hiệu S − X [CI95] |
|---|---:|
| Audiobox PQ | +0.5864 [+0.3871, +0.7605] |
| Mel-SSIM | -0.1540 [-0.1745, -0.1320] |
| Multi-Mel-SNR (dB) | -3.9016 [-5.5768, -2.2049] |

[Hiệu ghép theo nguồn do C3 tính](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-post-tables-r1/e0_baseline_spread.csv)

## Đối chiếu M1 và DFT0

Tại PQ trung bình của M1 (7.170, n=4), nội suy các trung bình trên đường IAD thực dụng cho hiệu so với M1 là +0.0165 Mel-SSIM và -0.787 dB Multi-Mel-SNR. CI cho hai hiệu này chưa có.

## Kiểm lại từ output gốc của E2

C3 tái lập đường blend qua mọi cặp alpha kề trong từng draw trên bốn nguồn và 28 cặp. Khi nhiều đoạn giao, lấy fidelity cao nhất cho từng metric. CI95 ở đây là khoảng pointwise của hiệu ghép PQ. Khoảng chỉ tính trên draw có giao không thay thế CI95 đầy đủ.

| Arm E2 | Metric | n nguồn | Hiệu [CI95 đầy đủ] | Draw thiếu giao / 10.000 |
|---|---|---:|---:|---:|
| IAD oracle w=0 · Cv sạch | mel_ssim | 4 | — [—] | 5188 |
| IAD oracle w=0 · Cv sạch | mmsnr | 4 | — [—] | 5188 |
| IAD oracle w=0.25 | mel_ssim | 4 | — [—] | 5188 |
| IAD oracle w=0.25 | mmsnr | 4 | — [—] | 5188 |
| IAD oracle w=0.5 | mel_ssim | 4 | +0.0633 [—] | 1239 |
| IAD oracle w=0.5 | mmsnr | 4 | +4.5816 [—] | 1239 |
| IAD oracle w=0.75 | mel_ssim | 4 | +0.0645 [—] | 34 |
| IAD oracle w=0.75 | mmsnr | 4 | +4.7282 [—] | 34 |
| IAD oracle w=1 | mel_ssim | 4 | +0.0622 [+0.0144, +0.1007] | 0 |
| IAD oracle w=1 | mmsnr | 4 | +4.8343 [+2.7741, +7.3379] | 0 |

Kết quả n=4 dùng latent sạch, tất cả bảy biến thể mỗi nguồn. [Kết quả C3 từ output gốc](../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)

## Độ nhạy khi cố định đoạn blend trên FOCUS/vocal

Bảng riêng này dùng hợp các biến thể FOCUS và panel vocal. C3 khóa một đoạn blend trong mỗi phép ước lượng dưới đây. Mỗi CI được chép nguyên từ kết quả, ô trống nghĩa là phép ghép mất support.

| Điểm | n nguồn | Metric | Hiệu trung bình | CI95 | Draw thiếu giao |
|---|---:|---|---:|---|---:|
| IAD oracle w=0.5 | 4 | mel_ssim | +0.0601 | — | 5919 |
| IAD oracle w=0.5 | 4 | mmsnr | +4.7295 | — | 5919 |
| IAD oracle w=0.75 | 4 | mel_ssim | +0.0588 | — | 6659 |
| IAD oracle w=0.75 | 4 | mmsnr | +4.9106 | — | 6659 |
| IAD oracle w=1 | 4 | mel_ssim | +0.0497 | — | 7677 |
| IAD oracle w=1 | 4 | mmsnr | +5.1109 | — | 7677 |
| IAD thực dụng w=0 | 12 | mel_ssim | -0.0000 | — | 3446 |
| IAD thực dụng w=0 | 12 | mmsnr | -0.0001 | — | 3446 |
| IAD thực dụng w=0.25 | 12 | mel_ssim | +0.0337 | — | 3098 |
| IAD thực dụng w=0.25 | 12 | mmsnr | +0.2929 | — | 3098 |
| IAD thực dụng w=0.5 | 12 | mel_ssim | +0.0823 | — | 5761 |
| IAD thực dụng w=0.5 | 12 | mmsnr | +0.4590 | — | 5761 |
| IAD thực dụng w=0.75 | 12 | mel_ssim | +0.1123 | — | 6251 |
| IAD thực dụng w=0.75 | 12 | mmsnr | +0.4888 | — | 6251 |
| IAD thực dụng w=1 | 12 | mel_ssim | +0.1091 | — | 7467 |
| IAD thực dụng w=1 | 12 | mmsnr | +0.3812 | — | 7467 |
| IAD-S w=0 | 12 | mel_ssim | -0.0000 | — | 3446 |
| IAD-S w=0 | 12 | mmsnr | -0.0001 | — | 3446 |
| IAD-S w=1 | 12 | mel_ssim | +0.0034 | — | 8557 |
| IAD-S w=1 | 12 | mmsnr | -0.1303 | — | 8557 |

Số draw thiếu giao được báo trên 10.000 draw theo nguồn. Giữ nguyên tất cả draw khi xét độ tin cậy. [Kết quả C3 trên mask FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/matched_pq.csv)

## Miền PQ của blend trên cùng panel

Trong mỗi lượt bootstrap theo nguồn, C3 đếm PQ của E3 nằm giữa hai đầu S và X, kể cả bằng đầu mút. Đây là số lượt chắc chắn có ít nhất một điểm giao khi nối đủ lưới theo α trên cùng hàng. Một đường không đơn điệu còn có thể giao ở nội điểm dù PQ đích nằm ngoài hai đầu.

| Quần thể | w | Nguồn / cặp | Giữa hai đầu / tổng lượt | Dưới cả hai | Trên cả hai | Nguồn / cặp đủ lưới | Chỉ giao ở nội điểm | Không giao toàn lưới |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7562 / 10000 | 0 | 2438 | 12 / 84 | — | — |
| DEV_FIT32 | 0.25 | 32 / 224 | 9032 / 10000 | 0 | 968 | 12 / 84 | — | — |
| DEV_FIT32 | 0.5 | 32 / 224 | 9860 / 10000 | 0 | 140 | 12 / 84 | — | — |
| DEV_FIT32 | 0.75 | 32 / 224 | 9935 / 10000 | 0 | 65 | 12 / 84 | — | — |
| DEV_FIT32 | 1 | 32 / 224 | 9992 / 10000 | 0 | 8 | 12 / 84 | — | — |
| FOCUS/vocal | 0 | 28 / 140 | 7037 / 10000 | 2 | 2961 | 12 / 55 | — | — |
| FOCUS/vocal | 0.25 | 28 / 140 | 7619 / 10000 | 0 | 2381 | 12 / 55 | — | — |
| FOCUS/vocal | 0.5 | 28 / 140 | 9162 / 10000 | 0 | 838 | 12 / 55 | — | — |
| FOCUS/vocal | 0.75 | 28 / 140 | 9520 / 10000 | 0 | 480 | 12 / 55 | — | — |
| FOCUS/vocal | 1 | 28 / 140 | 9915 / 10000 | 0 | 85 | 12 / 55 | — | — |

Các cột nội điểm và không giao dùng toàn quần thể của hàng. Dấu gạch chỉ số đếm chưa có. Điểm fidelity của blend tại PQ đích còn phụ thuộc vị trí và giá trị của các giao điểm. [Số đếm ghép theo nguồn của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_pq_support.csv)

### Giao điểm trên các nguồn có đủ lưới blend

C3 dựng lại PQ đích, hai đầu S và X và cả đường blend trên đúng nguồn và cặp ghi ở từng hàng. Lượt được hai đầu kẹp và lượt chỉ có giao nhờ nội điểm cộng thành tổng có giao. Cột nhiều nghiệm đếm một lượt khi có ít nhất hai giá trị α khác nhau. Một nút chung của hai đoạn kề được tính một lần. Các lượt có nhiều nghiệm nằm trong tổng có giao.

| Panel | w | Nguồn / cặp đủ lưới | S/X kẹp PQ | Chỉ có giao nhờ nội điểm | Có giao / tổng | Thiếu giao | Có ≥2 nghiệm α | Có đoạn phẳng tại PQ đích |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 12 / 84 | 7230 | 0 | 7230 / 10000 | 2770 | 0 | 0 |
| DEV_FIT32 | 0.25 | 12 / 84 | 9419 | 0 | 9419 / 10000 | 581 | 0 | 0 |
| DEV_FIT32 | 0.5 | 12 / 84 | 9911 | 0 | 9911 / 10000 | 89 | 0 | 0 |
| DEV_FIT32 | 0.75 | 12 / 84 | 9959 | 0 | 9959 / 10000 | 41 | 0 | 0 |
| DEV_FIT32 | 1 | 12 / 84 | 9999 | 0 | 9999 / 10000 | 1 | 0 | 0 |
| FOCUS/vocal | 0 | 12 / 55 | 6320 | 251 | 6571 / 10000 | 3429 | 253 | 0 |
| FOCUS/vocal | 0.25 | 12 / 55 | 9223 | 25 | 9248 / 10000 | 752 | 39 | 0 |
| FOCUS/vocal | 0.5 | 12 / 55 | 9446 | 32 | 9478 / 10000 | 522 | 36 | 0 |
| FOCUS/vocal | 0.75 | 12 / 55 | 9143 | 8 | 9151 / 10000 | 849 | 9 | 0 |
| FOCUS/vocal | 1 | 12 / 55 | 9762 | 17 | 9779 / 10000 | 221 | 23 | 0 |

[Điểm giao và độ phủ trên đúng tập có đủ lưới](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_pq_support.csv)

C3-v34-056 dùng 11 mức α cách nhau 0,10. C4-v34-008 đã giao waveform cho đủ 16 mức trên 32 nguồn/224 cặp, gồm năm mức bổ sung 0,05, 0,15, 0,25, 0,35 và 0,45. [Lưới α cùng yêu cầu chấm M1 và POST](../../outputs/lanes/c4/requests/v34_post_full.json)

## Blend và IAD-S tại PQ của E3 trên cùng nguồn

C2 dùng lưới blend 11 mức và năm mức w của IAD-S. Mỗi lượt bootstrap lấy cùng nguồn và biến thể cho E3 và hai đối chứng. Bốn cột số lượt từ “Cả hai” đến “Thiếu cả hai” cộng lại thành tổng. Cột cuối đếm các lượt E3 cao hơn cả hai đối chứng trên cả Mel-SSIM và Multi-Mel-SNR.

| w | Nguồn / cặp | PQ E3 | Hai đường khớp ở PQ trung bình | Cả hai / tổng | Chỉ blend | Chỉ IAD-S | Thiếu cả hai | Bốn hiệu dương / số lượt khớp cả hai |
|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 0 | 12 / 84 | 7.60065 | Có | 7230 / 10000 | 0 | 2770 | 0 | 0 / 7230 |
| 0.25 | 12 / 84 | 7.57133 | Không | 4089 / 10000 | 5330 | 409 | 172 | 4088 / 4089 |
| 0.5 | 12 / 84 | 7.53173 | Không | 2706 / 10000 | 7205 | 16 | 73 | 2706 / 2706 |
| 0.75 | 12 / 84 | 7.48183 | Không | 1415 / 10000 | 8544 | 7 | 34 | 1415 / 1415 |
| 1 | 12 / 84 | 7.42056 | Không | 464 / 10000 | 9535 | 0 | 1 | 463 / 464 |

Ở w=0,25, PQ đích là 7.57133. Miền PQ của đường IAD-S trung bình trên cùng 12 nguồn là [7.58426, 7.63570].
Trong 4089/10000 lượt ghép được cả hai, với mỗi metric C2 lấy hiệu nhỏ hơn giữa E3 trừ blend và E3 trừ IAD-S. CI95 mô tả có điều kiện là [+0.03169, +0.05764] Mel-SSIM và [+0.13264, +0.73527] dB Multi-Mel-SNR.

[Miền PQ, nghiệm trên đường trung bình và số lượt của C2](../../outputs/lanes/c2/v34_blend_iads_common_pq.csv)

### Cận số lượt ghép được cả hai đối chứng trên toàn panel

Nếu PQ đích nằm giữa S và X, đường blend liên tục theo α phải đạt PQ đó. Lập luận áp dụng cho cả lưới 11 và 16 mức. Cận trên là số lượt có giao với IAD-S. Cận dưới trên DEV_FIT32 đếm trực tiếp các lượt vừa được S/X kẹp vừa có giao IAD-S. Cận dưới trên FOCUS/vocal dùng hai số đếm riêng, cộng lại rồi trừ tổng số lượt và lấy tối thiểu bằng 0. Hai cận mô tả số lượt có thể ghép. CI95 của hiệu fidelity cần điểm tại các nghiệm blend.

| Panel | w | Nguồn / cặp | PQ E3 | Cả hai đạt PQ trung bình | S/X kẹp | IAD-S có giao | Cận số lượt ghép cả hai | Tổng lượt |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7.63582 | Có | 7562 | 10000 | 7562–10000 | 10000 |
| DEV_FIT32 | 0.25 | 32 / 224 | 7.61925 | Có | 9032 | 8701 | 8175–8701 | 10000 |
| DEV_FIT32 | 0.5 | 32 / 224 | 7.57038 | Có | 9860 | 4965 | 4936–4965 | 10000 |
| DEV_FIT32 | 0.75 | 32 / 224 | 7.52290 | Ngoài IAD-S | 9935 | 2147 | 2140–2147 | 10000 |
| DEV_FIT32 | 1 | 32 / 224 | 7.46811 | Ngoài IAD-S | 9992 | 622 | 621–622 | 10000 |
| FOCUS/vocal | 0 | 28 / 140 | 7.58095 | Có | 7037 | 10000 | 7037–10000 | 10000 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7.57027 | Có | 7619 | 7586 | 5205–7586 | 10000 |
| FOCUS/vocal | 0.5 | 28 / 140 | 7.53410 | Có | 9162 | 5310 | 4472–5310 | 10000 |
| FOCUS/vocal | 0.75 | 28 / 140 | 7.49720 | Ngoài IAD-S | 9520 | 3201 | 2721–3201 | 10000 |
| FOCUS/vocal | 1 | 28 / 140 | 7.44071 | Ngoài IAD-S | 9915 | 1361 | 1276–1361 | 10000 |

[Điểm hai đầu, miền PQ IAD-S và căn cứ của từng cận](../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv)

## Fidelity của bản phối trên các nguồn có giọng

Các hiệu dưới đây đo trên cả bản phối của những nguồn mang nhãn có giọng. C3 đo riêng khoảng cách trên stem giọng bằng từng separator. Cột cuối dùng hai đầu S/X và miền IAD-S để giới hạn số lượt có thể khớp cả hai đường.

| w E3 | Nguồn / cặp | PQ E3 | Metric | E3 trừ IAD-S | CI95 | Lượt dùng cho CI95 | Cận khớp cả hai / tổng |
|---:|---:|---:|---|---:|---|---|---:|
| 0 | 17 / 119 | 7.25702 | Mel-SSIM | -0.00965 | [-0.01234, +0.00000] | Toàn bộ · 10000 | 9889–10000 / 10000 |
| 0 | 17 / 119 | 7.25702 | Multi-Mel-SNR (dB) | -0.06589 | [-0.18064, +0.00000] | Toàn bộ · 10000 | 9889–10000 / 10000 |
| 0.25 | 17 / 119 | 7.23186 | Mel-SSIM | +0.04066 | [+0.03282, +0.04658] | Có điều kiện · 5225/10000 | 4459–5225 / 10000 |
| 0.25 | 17 / 119 | 7.23186 | Multi-Mel-SNR (dB) | +0.59327 | [+0.42194, +0.74366] | Có điều kiện · 5225/10000 | 4459–5225 / 10000 |
| 0.5 | 17 / 119 | 7.16271 | Mel-SSIM | — | [+0.07886, +0.10413] | Có điều kiện · 2122/10000 | 1991–2122 / 10000 |
| 0.5 | 17 / 119 | 7.16271 | Multi-Mel-SNR (dB) | — | [+0.57002, +1.04441] | Có điều kiện · 2122/10000 | 1991–2122 / 10000 |
| 0.75 | 17 / 119 | 7.09540 | Mel-SSIM | — | [+0.10152, +0.13167] | Có điều kiện · 949/10000 | 908–949 / 10000 |
| 0.75 | 17 / 119 | 7.09540 | Multi-Mel-SNR (dB) | — | [+0.47295, +1.03904] | Có điều kiện · 949/10000 | 908–949 / 10000 |
| 1 | 17 / 119 | 7.02039 | Mel-SSIM | — | [+0.10889, +0.13990] | Có điều kiện · 388/10000 | 378–388 / 10000 |
| 1 | 17 / 119 | 7.02039 | Multi-Mel-SNR (dB) | — | [+0.27915, +0.93032] | Có điều kiện · 388/10000 | 378–388 / 10000 |

Trên các nguồn có đủ điểm nội bộ của blend, C2 đã đếm giao chung trong mẫu bootstrap và duyệt mọi dãy lấy nguồn có thứ tự. Một cách phân bổ số lần xuất hiện của từng nguồn có thể ứng với nhiều dãy. Hai cột cuối có mẫu số riêng.

| w E3 | Mức α | Nguồn / cặp | Khớp cả hai / lượt bootstrap | Dãy có giao / mọi dãy | Cách phân bổ có giao / tổng |
|---:|---:|---:|---:|---:|---:|
| 0 | 11 | 6 / 42 | 8832 / 10000 | 41080 / 46656 | 381 / 462 |
| 0.25 | 11 | 6 / 42 | 4 / 10000 | 13 / 46656 | 3 / 462 |
| 0.5 | 11 | 6 / 42 | 0 / 10000 | 0 / 46656 | 0 / 462 |
| 0.75 | 11 | 6 / 42 | 2 / 10000 | 7 / 46656 | 2 / 462 |
| 1 | 11 | 6 / 42 | 0 / 10000 | 0 / 46656 | 0 / 462 |

[IAD-S trên panel có giọng](../../outputs/lanes/c2/v34_vocal_mix_controls/iads_matched.csv) · [Cận số lượt trên toàn panel](../../outputs/lanes/c2/v34_vocal_mix_controls/support_bounds.csv) · [Hai đối chứng trên các nguồn đủ lưới](../../outputs/lanes/c2/v34_vocal_mix_controls/matched_controls.csv) · [Kết quả duyệt mọi dãy nguồn](../../outputs/lanes/c2/v34_vocal_mix_controls/exact_support.csv)

## Hiệu ghép theo nguồn của E3 dùng đúng X

Hiệu là E3 trừ hệ so sánh. C3 ghép lại PQ trong mỗi lượt bootstrap cho blend và IAD-S. S, M1, DFT0 và IAD-S ở w ghi cụ thể được so trực tiếp trên các cặp đã chấm. Độ phủ ghi số nguồn và số cặp có kết quả trên số dự kiến của từng quần thể.

| Quần thể | w | Hệ so sánh | Metric | Nguồn · cặp | Hiệu [CI95] | CI95 trên lượt có giao | Lượt thiếu giao / tổng |
|---|---:|---|---|---:|---|---|---:|
| DEV_FIT32 | 0 | S | Mel-SSIM | 32/32 · 224/224 | -0.0000 [-0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.0000 [-0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | S | Audiobox PQ | 32/32 · 224/224 | -0.0000 [-0.0001, +0.0000] | — | — |
| DEV_FIT32 | 0 | M1 | Mel-SSIM | 32/32 · 224/224 | -0.1194 [-0.1378, -0.1014] | — | — |
| DEV_FIT32 | 0 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -4.0503 [-5.6867, -2.3613] | — | — |
| DEV_FIT32 | 0 | M1 | Audiobox PQ | 12/32 · 84/224 | +0.0503 [-0.0199, +0.1271] | — | — |
| DEV_FIT32 | 0 | DFT0 thực dụng | Mel-SSIM | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0 | DFT0 thực dụng | Audiobox PQ | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0 | IAD-S, w=0 | Mel-SSIM | 32/32 · 224/224 | +0.0000 [+0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | IAD-S, w=0 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.0000 [+0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | IAD-S, w=0 | Audiobox PQ | 32/32 · 224/224 | +0.0000 [+0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | Blend, PQ khớp | Mel-SSIM | 12/32 · 84/224 | -0.0000 [—] | [-0.0000, -0.0000] | 2770 / 10000 |
| DEV_FIT32 | 0 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/32 · 84/224 | -0.0002 [—] | [-0.0009, -0.0000] | 2770 / 10000 |
| DEV_FIT32 | 0 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | -0.0104 [-0.0129, +0.0000] | — | 0 / 10000 |
| DEV_FIT32 | 0 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -0.0541 [-0.1178, +0.0000] | — | 0 / 10000 |
| DEV_FIT32 | 0.25 | S | Mel-SSIM | 32/32 · 224/224 | +0.0494 [+0.0420, +0.0571] | — | — |
| DEV_FIT32 | 0.25 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5806 [+0.4312, +0.7459] | — | — |
| DEV_FIT32 | 0.25 | S | Audiobox PQ | 32/32 · 224/224 | -0.0166 [-0.0416, +0.0074] | — | — |
| DEV_FIT32 | 0.25 | M1 | Mel-SSIM | 32/32 · 224/224 | -0.0699 [-0.0878, -0.0522] | — | — |
| DEV_FIT32 | 0.25 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.4697 [-5.1291, -1.7705] | — | — |
| DEV_FIT32 | 0.25 | M1 | Audiobox PQ | 12/32 · 84/224 | +0.0210 [-0.0413, +0.0918] | — | — |
| DEV_FIT32 | 0.25 | DFT0 thực dụng | Mel-SSIM | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.25 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.25 | DFT0 thực dụng | Audiobox PQ | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.25 | IAD-S, w=0.25 | Mel-SSIM | 32/32 · 224/224 | +0.0423 [+0.0353, +0.0499] | — | — |
| DEV_FIT32 | 0.25 | IAD-S, w=0.25 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5291 [+0.3996, +0.6747] | — | — |
| DEV_FIT32 | 0.25 | IAD-S, w=0.25 | Audiobox PQ | 32/32 · 224/224 | -0.0337 [-0.0792, +0.0058] | — | — |
| DEV_FIT32 | 0.25 | Blend, PQ khớp | Mel-SSIM | 12/32 · 84/224 | +0.0422 [—] | [+0.0305, +0.0585] | 581 / 10000 |
| DEV_FIT32 | 0.25 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/32 · 84/224 | +0.3002 [—] | [+0.0996, +0.7573] | 581 / 10000 |
| DEV_FIT32 | 0.25 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0388 [—] | [+0.0323, +0.0475] | 1299 / 10000 |
| DEV_FIT32 | 0.25 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5371 [—] | [+0.4155, +0.6720] | 1299 / 10000 |
| DEV_FIT32 | 0.5 | S | Mel-SSIM | 32/32 · 224/224 | +0.1034 [+0.0901, +0.1161] | — | — |
| DEV_FIT32 | 0.5 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7709 [+0.5465, +1.0160] | — | — |
| DEV_FIT32 | 0.5 | S | Audiobox PQ | 32/32 · 224/224 | -0.0655 [-0.1203, -0.0069] | — | — |
| DEV_FIT32 | 0.5 | M1 | Mel-SSIM | 32/32 · 224/224 | -0.0160 [-0.0339, +0.0025] | — | — |
| DEV_FIT32 | 0.5 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.2795 [-4.9472, -1.5629] | — | — |
| DEV_FIT32 | 0.5 | M1 | Audiobox PQ | 12/32 · 84/224 | -0.0186 [-0.0870, +0.0571] | — | — |
| DEV_FIT32 | 0.5 | DFT0 thực dụng | Mel-SSIM | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.5 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.5 | DFT0 thực dụng | Audiobox PQ | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.5 | IAD-S, w=0.5 | Mel-SSIM | 32/32 · 224/224 | +0.0930 [+0.0803, +0.1050] | — | — |
| DEV_FIT32 | 0.5 | IAD-S, w=0.5 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7133 [+0.5301, +0.9171] | — | — |
| DEV_FIT32 | 0.5 | IAD-S, w=0.5 | Audiobox PQ | 32/32 · 224/224 | -0.0708 [-0.1547, +0.0125] | — | — |
| DEV_FIT32 | 0.5 | Blend, PQ khớp | Mel-SSIM | 12/32 · 84/224 | +0.0879 [—] | [+0.0712, +0.1110] | 89 / 10000 |
| DEV_FIT32 | 0.5 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/32 · 84/224 | +0.4440 [—] | [+0.1467, +0.8666] | 89 / 10000 |
| DEV_FIT32 | 0.5 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0953 [—] | [+0.0801, +0.1053] | 5035 / 10000 |
| DEV_FIT32 | 0.5 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7721 [—] | [+0.5515, +0.9114] | 5035 / 10000 |
| DEV_FIT32 | 0.75 | S | Mel-SSIM | 32/32 · 224/224 | +0.1329 [+0.1168, +0.1479] | — | — |
| DEV_FIT32 | 0.75 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7437 [+0.4637, +1.0400] | — | — |
| DEV_FIT32 | 0.75 | S | Audiobox PQ | 32/32 · 224/224 | -0.1129 [-0.1928, -0.0273] | — | — |
| DEV_FIT32 | 0.75 | M1 | Mel-SSIM | 32/32 · 224/224 | +0.0136 [-0.0048, +0.0325] | — | — |
| DEV_FIT32 | 0.75 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.3067 [-4.9891, -1.5886] | — | — |
| DEV_FIT32 | 0.75 | M1 | Audiobox PQ | 12/32 · 84/224 | -0.0685 [-0.1716, +0.0319] | — | — |
| DEV_FIT32 | 0.75 | DFT0 thực dụng | Mel-SSIM | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.75 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.75 | DFT0 thực dụng | Audiobox PQ | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 0.75 | IAD-S, w=0.75 | Mel-SSIM | 32/32 · 224/224 | +0.1222 [+0.1067, +0.1365] | — | — |
| DEV_FIT32 | 0.75 | IAD-S, w=0.75 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7071 [+0.4888, +0.9455] | — | — |
| DEV_FIT32 | 0.75 | IAD-S, w=0.75 | Audiobox PQ | 32/32 · 224/224 | -0.0857 [-0.1996, +0.0295] | — | — |
| DEV_FIT32 | 0.75 | Blend, PQ khớp | Mel-SSIM | 12/32 · 84/224 | +0.1059 [—] | [+0.0797, +0.1334] | 41 / 10000 |
| DEV_FIT32 | 0.75 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/32 · 84/224 | +0.4125 [—] | [+0.0246, +0.9075] | 41 / 10000 |
| DEV_FIT32 | 0.75 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | Ngoài miền PQ | [+0.1053, +0.1360] | 7853 / 10000 |
| DEV_FIT32 | 0.75 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | Ngoài miền PQ | [+0.4592, +0.9053] | 7853 / 10000 |
| DEV_FIT32 | 1 | S | Mel-SSIM | 32/32 · 224/224 | +0.1452 [+0.1277, +0.1614] | — | — |
| DEV_FIT32 | 1 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.6341 [+0.3018, +0.9785] | — | — |
| DEV_FIT32 | 1 | S | Audiobox PQ | 32/32 · 224/224 | -0.1677 [-0.2604, -0.0674] | — | — |
| DEV_FIT32 | 1 | M1 | Mel-SSIM | 32/32 · 224/224 | +0.0259 [+0.0073, +0.0451] | — | — |
| DEV_FIT32 | 1 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.4162 [-5.1069, -1.6929] | — | — |
| DEV_FIT32 | 1 | M1 | Audiobox PQ | 12/32 · 84/224 | -0.1298 [-0.2559, -0.0118] | — | — |
| DEV_FIT32 | 1 | DFT0 thực dụng | Mel-SSIM | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 1 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 1 | DFT0 thực dụng | Audiobox PQ | 0/32 · 0/224 | — | — | — |
| DEV_FIT32 | 1 | IAD-S, w=1 | Mel-SSIM | 32/32 · 224/224 | +0.1373 [+0.1202, +0.1527] | — | — |
| DEV_FIT32 | 1 | IAD-S, w=1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.6364 [+0.3842, +0.9027] | — | — |
| DEV_FIT32 | 1 | IAD-S, w=1 | Audiobox PQ | 32/32 · 224/224 | -0.1012 [-0.2281, +0.0296] | — | — |
| DEV_FIT32 | 1 | Blend, PQ khớp | Mel-SSIM | 12/32 · 84/224 | +0.1007 [—] | [+0.0671, +0.1298] | 1 / 10000 |
| DEV_FIT32 | 1 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/32 · 84/224 | +0.3553 [—] | [-0.1126, +0.8954] | 1 / 10000 |
| DEV_FIT32 | 1 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | Ngoài miền PQ | [+0.1153, +0.1451] | 9378 / 10000 |
| DEV_FIT32 | 1 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | Ngoài miền PQ | [+0.2599, +0.7896] | 9378 / 10000 |
| FOCUS/vocal | 0 | S | Mel-SSIM | 28/28 · 140/140 | -0.0000 [-0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.0000 [-0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | S | Audiobox PQ | 28/28 · 140/140 | -0.0000 [-0.0001, +0.0000] | — | — |
| FOCUS/vocal | 0 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.1536 [-0.1853, -0.1237] | — | — |
| FOCUS/vocal | 0 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.8793 [-15.6364, -4.8428] | — | — |
| FOCUS/vocal | 0 | M1 | Audiobox PQ | 12/28 · 55/140 | +0.0350 [-0.0472, +0.1208] | — | — |
| FOCUS/vocal | 0 | DFT0 thực dụng | Mel-SSIM | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0 | DFT0 thực dụng | Audiobox PQ | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0 | IAD-S, w=0 | Mel-SSIM | 28/28 · 140/140 | +0.0000 [+0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | IAD-S, w=0 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.0000 [+0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | IAD-S, w=0 | Audiobox PQ | 28/28 · 140/140 | +0.0000 [+0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | Blend, PQ khớp | Mel-SSIM | 12/28 · 55/140 | -0.0000 [—] | [-0.0070, -0.0000] | 3429 / 10000 |
| FOCUS/vocal | 0 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/28 · 55/140 | -0.0001 [—] | [-0.2442, -0.0000] | 3429 / 10000 |
| FOCUS/vocal | 0 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | -0.0099 [-0.0123, +0.0000] | — | 0 / 10000 |
| FOCUS/vocal | 0 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -0.0295 [-0.1161, +0.0000] | — | 0 / 10000 |
| FOCUS/vocal | 0.25 | S | Mel-SSIM | 28/28 · 140/140 | +0.0429 [+0.0350, +0.0509] | — | — |
| FOCUS/vocal | 0.25 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.5807 [+0.3813, +0.8210] | — | — |
| FOCUS/vocal | 0.25 | S | Audiobox PQ | 28/28 · 140/140 | -0.0107 [-0.0402, +0.0180] | — | — |
| FOCUS/vocal | 0.25 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.1108 [-0.1407, -0.0820] | — | — |
| FOCUS/vocal | 0.25 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.2986 [-15.1107, -4.2325] | — | — |
| FOCUS/vocal | 0.25 | M1 | Audiobox PQ | 12/28 · 55/140 | +0.0058 [-0.0639, +0.0798] | — | — |
| FOCUS/vocal | 0.25 | DFT0 thực dụng | Mel-SSIM | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.25 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.25 | DFT0 thực dụng | Audiobox PQ | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.25 | IAD-S, w=0.25 | Mel-SSIM | 28/28 · 140/140 | +0.0361 [+0.0286, +0.0437] | — | — |
| FOCUS/vocal | 0.25 | IAD-S, w=0.25 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.5416 [+0.3717, +0.7528] | — | — |
| FOCUS/vocal | 0.25 | IAD-S, w=0.25 | Audiobox PQ | 28/28 · 140/140 | -0.0270 [-0.0797, +0.0183] | — | — |
| FOCUS/vocal | 0.25 | Blend, PQ khớp | Mel-SSIM | 12/28 · 55/140 | +0.0337 [—] | [+0.0163, +0.0449] | 752 / 10000 |
| FOCUS/vocal | 0.25 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/28 · 55/140 | +0.2929 [—] | [+0.0290, +0.6460] | 752 / 10000 |
| FOCUS/vocal | 0.25 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0329 [—] | [+0.0264, +0.0417] | 2414 / 10000 |
| FOCUS/vocal | 0.25 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.5610 [—] | [+0.3963, +0.7531] | 2414 / 10000 |
| FOCUS/vocal | 0.5 | S | Mel-SSIM | 28/28 · 140/140 | +0.0937 [+0.0769, +0.1107] | — | — |
| FOCUS/vocal | 0.5 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8334 [+0.5156, +1.2078] | — | — |
| FOCUS/vocal | 0.5 | S | Audiobox PQ | 28/28 · 140/140 | -0.0469 [-0.1109, +0.0207] | — | — |
| FOCUS/vocal | 0.5 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.0599 [-0.0908, -0.0302] | — | — |
| FOCUS/vocal | 0.5 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.0459 [-14.8981, -3.9533] | — | — |
| FOCUS/vocal | 0.5 | M1 | Audiobox PQ | 12/28 · 55/140 | -0.0216 [-0.0902, +0.0528] | — | — |
| FOCUS/vocal | 0.5 | DFT0 thực dụng | Mel-SSIM | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.5 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.5 | DFT0 thực dụng | Audiobox PQ | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.5 | IAD-S, w=0.5 | Mel-SSIM | 28/28 · 140/140 | +0.0839 [+0.0675, +0.1003] | — | — |
| FOCUS/vocal | 0.5 | IAD-S, w=0.5 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.7985 [+0.5394, +1.1237] | — | — |
| FOCUS/vocal | 0.5 | IAD-S, w=0.5 | Audiobox PQ | 28/28 · 140/140 | -0.0528 [-0.1520, +0.0421] | — | — |
| FOCUS/vocal | 0.5 | Blend, PQ khớp | Mel-SSIM | 12/28 · 55/140 | +0.0823 [—] | [+0.0582, +0.1006] | 522 / 10000 |
| FOCUS/vocal | 0.5 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/28 · 55/140 | +0.4590 [—] | [+0.1434, +0.8979] | 522 / 10000 |
| FOCUS/vocal | 0.5 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0855 [—] | [+0.0676, +0.1002] | 4690 / 10000 |
| FOCUS/vocal | 0.5 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8547 [—] | [+0.5523, +1.1289] | 4690 / 10000 |
| FOCUS/vocal | 0.75 | S | Mel-SSIM | 28/28 · 140/140 | +0.1253 [+0.1037, +0.1468] | — | — |
| FOCUS/vocal | 0.75 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8708 [+0.4910, +1.3035] | — | — |
| FOCUS/vocal | 0.75 | S | Audiobox PQ | 28/28 · 140/140 | -0.0838 [-0.1774, +0.0139] | — | — |
| FOCUS/vocal | 0.75 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.0283 [-0.0596, +0.0014] | — | — |
| FOCUS/vocal | 0.75 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.0085 [-14.8541, -3.9116] | — | — |
| FOCUS/vocal | 0.75 | M1 | Audiobox PQ | 12/28 · 55/140 | -0.0468 [-0.1542, +0.0527] | — | — |
| FOCUS/vocal | 0.75 | DFT0 thực dụng | Mel-SSIM | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.75 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.75 | DFT0 thực dụng | Audiobox PQ | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 0.75 | IAD-S, w=0.75 | Mel-SSIM | 28/28 · 140/140 | +0.1153 [+0.0942, +0.1362] | — | — |
| FOCUS/vocal | 0.75 | IAD-S, w=0.75 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8628 [+0.5580, +1.2226] | — | — |
| FOCUS/vocal | 0.75 | IAD-S, w=0.75 | Audiobox PQ | 28/28 · 140/140 | -0.0604 [-0.1929, +0.0716] | — | — |
| FOCUS/vocal | 0.75 | Blend, PQ khớp | Mel-SSIM | 12/28 · 55/140 | +0.1123 [—] | [+0.0711, +0.1405] | 849 / 10000 |
| FOCUS/vocal | 0.75 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/28 · 55/140 | +0.4888 [—] | [+0.0501, +1.0448] | 849 / 10000 |
| FOCUS/vocal | 0.75 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | Ngoài miền PQ | [+0.0932, +0.1350] | 6799 / 10000 |
| FOCUS/vocal | 0.75 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | Ngoài miền PQ | [+0.5314, +1.2050] | 6799 / 10000 |
| FOCUS/vocal | 1 | S | Mel-SSIM | 28/28 · 140/140 | +0.1405 [+0.1169, +0.1640] | — | — |
| FOCUS/vocal | 1 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8279 [+0.3863, +1.3198] | — | — |
| FOCUS/vocal | 1 | S | Audiobox PQ | 28/28 · 140/140 | -0.1403 [-0.2501, -0.0272] | — | — |
| FOCUS/vocal | 1 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.0131 [-0.0441, +0.0165] | — | — |
| FOCUS/vocal | 1 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.0514 [-14.9019, -3.9473] | — | — |
| FOCUS/vocal | 1 | M1 | Audiobox PQ | 12/28 · 55/140 | -0.0965 [-0.2272, +0.0215] | — | — |
| FOCUS/vocal | 1 | DFT0 thực dụng | Mel-SSIM | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 1 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 1 | DFT0 thực dụng | Audiobox PQ | 0/28 · 0/140 | — | — | — |
| FOCUS/vocal | 1 | IAD-S, w=1 | Mel-SSIM | 28/28 · 140/140 | +0.1333 [+0.1103, +0.1559] | — | — |
| FOCUS/vocal | 1 | IAD-S, w=1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8647 [+0.5222, +1.2592] | — | — |
| FOCUS/vocal | 1 | IAD-S, w=1 | Audiobox PQ | 28/28 · 140/140 | -0.0809 [-0.2259, +0.0674] | — | — |
| FOCUS/vocal | 1 | Blend, PQ khớp | Mel-SSIM | 12/28 · 55/140 | +0.1091 [—] | [+0.0571, +0.1488] | 221 / 10000 |
| FOCUS/vocal | 1 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 12/28 · 55/140 | +0.3812 [—] | [-0.1353, +1.0925] | 221 / 10000 |
| FOCUS/vocal | 1 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | Ngoài miền PQ | [+0.1053, +0.1512] | 8639 / 10000 |
| FOCUS/vocal | 1 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | Ngoài miền PQ | [+0.4129, +1.2121] | 8639 / 10000 |

CI95 trên lượt có giao chỉ mô tả phần bootstrap còn ghép được khi thiếu giao. Số lượt thiếu giao chỉ áp dụng cho phép ghép PQ. [Hiệu ghép, độ phủ và miền PQ của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv)

Khi tắt adapter, E3 và IAD-S cho cùng PCM ở cùng w=0. Một đoạn khác trên đường IAD-S có thể đạt cùng PQ với fidelity cao hơn. Phép ghép chọn giá trị cao nhất cho từng metric trong các đoạn có giao.

## Blend ở w=0,25 trên các nguồn bổ sung và miền α trên toàn panel

C2-117 xét riêng các nguồn đã đủ lưới trong nhóm 28 nguồn bổ sung. Bốn nguồn E2 ban đầu có kết quả riêng ở trên. Khoảng của hiệu ghép PQ có điều kiện khi thiếu lượt giao.

| Metric | Nguồn / cặp bổ sung | PQ đích | Hiệu E3 trừ blend [CI95] | Có giao / tổng | Thiếu giao |
|---|---:|---:|---:|---:|---:|
| Mel-SSIM | 8 / 56 | 7.70292 | +0.04608 [+0.03240, +0.06039] | 8440 / 10000 | 1560 |
| Multi-Mel-SNR (dB) | 8 / 56 | 7.70292 | +0.37211 [+0.09696, +0.56639] | 8440 / 10000 | 1560 |

[Hiệu và độ phủ trên các nguồn bổ sung](../../outputs/lanes/c2/v34_blend_fidelity_intervals/extension_matched_pq.csv)

Trên đường fidelity trung bình của toàn panel, C2 tính miền α mà cả Mel-SSIM và Multi-Mel-SNR của E3 đều cao hơn blend. Để hai hiệu điểm dương ở PQ khớp, cần có giao và mọi giao điểm PQ trên cùng panel đều phải thuộc miền này.

| Panel | Nguồn / cặp | Miền α theo fidelity | CI95 cho biên mất ưu thế đầu tiên |
|---|---:|---|---|
| DEV_FIT32 | 32 / 224 | 0 ≤ α < 0.29631 | [0.16069, 0.34238] |
| FOCUS/vocal | 28 / 140 | 0 ≤ α < 0.23575 | — |

[Miền α của C2 trên từng panel](../../outputs/lanes/c2/v34_blend_fidelity_intervals/alpha_intervals.csv)

## Sai số thuộc tính và chất lượng trên FOCUS

Mỗi ô là hiệu E3 trừ S [CI95 pointwise] và số nguồn quan sát. Sai số thuộc tính và KL nhỏ hơn là tốt hơn. Hàng KL và ViSQOL dùng hợp FOCUS/vocal. Từng thuộc tính dùng các hàng đơn lỗi đã khóa. M là biên lập kế hoạch của G1 theo đơn vị tương ứng.

| Phép so | Biên M | w=0 | w=0.25 | w=0.5 | w=0.75 | w=1 |
|---|---:|---:|---:|---:|---:|---:|
| KL thô | +0,0002743315 | -0.000000 [-0.000000, +0.000000] (n=28) | +0.000078 [+0.000038, +0.000120] (n=28) | +0.000312 [+0.000217, +0.000413] (n=28) | +0.000595 [+0.000433, +0.000775] (n=28) | +0.000825 [+0.000610, +0.001058] (n=28) |
| ViSQOL | −0,02 (cận dưới) | — | — | — | — | — |
| dark | +0.001759 | +0.000000 [-0.000000, +0.000000] (n=8) | -0.000232 [-0.001474, +0.001038] (n=8) | -0.000662 [-0.004356, +0.002152] (n=8) | +0.000322 [-0.003468, +0.003595] (n=8) | -0.000184 [-0.001525, +0.000934] (n=8) |
| xband | +0.005076 | -0.000000 [-0.000000, +0.000000] (n=8) | +0.004317 [+0.000466, +0.011533] (n=8) | +0.007769 [+0.001540, +0.018740] (n=8) | +0.010884 [+0.002987, +0.023418] (n=8) | +0.014416 [+0.004510, +0.029207] (n=8) |
| comp | +0.002607 | +0.000000 [-0.000000, +0.000000] (n=5) | -0.001943 [-0.003256, -0.000543] (n=5) | -0.003147 [-0.006328, +0.000035] (n=5) | -0.004098 [-0.009761, +0.001566] (n=5) | -0.004717 [-0.012440, +0.003006] (n=5) |
| volume | +0.009284 | -0.000000 [-0.000000, +0.000000] (n=17) | -0.000594 [-0.001763, +0.000451] (n=17) | -0.001890 [-0.004698, +0.000761] (n=17) | -0.001947 [-0.006068, +0.002490] (n=17) | +0.001337 [-0.005311, +0.008395] (n=17) |

Biên áp dụng cho cận trên, riêng ViSQOL dùng cận dưới. Ô trống biểu thị phép đo còn thiếu. FAD-CLAP có bảng riêng. [Sai số thuộc tính của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_type_errors.csv) · [Các biên theo loại](../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv) · [Luật G1](../v33/G1_RULE.md)

## Đối chứng IAD-S trên xband đơn lỗi

Hiệu cùng w=0,25 là E3 đúng X trừ IAD-S trên cùng các nguồn và biến thể. Hai chỉ số fidelity tăng khi gần bản sạch hơn. Sai số cosin tăng khi thuộc tính phổ sai lệch nhiều hơn.

| Phép đo ở cùng w=0,25 | Nguồn / cặp | Hiệu [CI95 theo nguồn] |
|---|---:|---:|
| Mel-SSIM | 8 / 9 | +0.04945 [+0.03125, +0.06824] |
| Multi-Mel-SNR (dB) | 8 / 9 | +0.45643 [+0.02237, +1.00131] |
| Audiobox PQ | 8 / 9 | -0.00372 [-0.02519, +0.01816] |
| Sai số cosin xband | 8 / 9 | +0.00343 [+0.00050, +0.00860] |

[Hiệu cùng w của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv) · [Sai số cosin theo mask đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_type_errors.csv)

C2-115 nội suy các trung bình trên đường IAD-S để khớp PQ của E3. Các hàng dưới đây ghi vị trí khớp và hiệu điểm trên toàn bộ nhóm xband.

| w của E3 | Nguồn / cặp | PQ đích | w của IAD-S tại PQ đích | Δ Mel-SSIM | Δ Multi-Mel-SNR (dB) |
|---:|---:|---:|---:|---:|---:|
| 0 | 8 / 9 | 8.01274 | 0.00000 | +0.00000 | +0.00000 |
| 0.25 | 8 / 9 | 8.00146 | 0.28454 | +0.04905 | +0.45516 |
| 0.5 | 8 / 9 | 8.00324 | 0.26803 | +0.11943 | +0.51045 |
| 0.75 | 8 / 9 | 8.03412 | Ngoài miền PQ | — | — |
| 1 | 8 / 9 | 8.02753 | Ngoài miền PQ | — | — |

[Điểm ghép theo trung bình của C2](../../outputs/lanes/c2/v34_xband_iads_matched_means.csv) · [Bốn metric theo từng biến thể xband của C3](../../outputs/lanes/c3/devfit32_v34/locked_single_xband_variants.csv)

C2-116 lấy mẫu lại các nguồn, giữ nguyên các cặp của mỗi nguồn được chọn, rồi dựng lại PQ đích và mọi đoạn của đường IAD-S. Khi PQ đích của toàn nhóm nằm ngoài miền, một số lượt lấy mẫu vẫn có thể tìm được điểm giao.

| w của E3 | Metric | Nguồn / cặp | CI95 đầy đủ | CI95 có điều kiện trên lượt có giao | Có giao / tổng | Thiếu giao |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Mel-SSIM | 8 / 9 | [-0.01057, +0.00000] | — | 10000 / 10000 | 0 |
| 0 | Multi-Mel-SNR (dB) | 8 / 9 | [-0.10144, +0.00000] | — | 10000 / 10000 | 0 |
| 0.25 | Mel-SSIM | 8 / 9 | — | [+0.02816, +0.06952] | 8756 / 10000 | 1244 |
| 0.25 | Multi-Mel-SNR (dB) | 8 / 9 | — | [+0.10034, +1.02223] | 8756 / 10000 | 1244 |
| 0.5 | Mel-SSIM | 8 / 9 | — | [+0.08057, +0.15369] | 7701 / 10000 | 2299 |
| 0.5 | Multi-Mel-SNR (dB) | 8 / 9 | — | [-0.10133, +1.25614] | 7701 / 10000 | 2299 |
| 0.75 | Mel-SSIM | 8 / 9 | — | [+0.12037, +0.20344] | 2109 / 10000 | 7891 |
| 0.75 | Multi-Mel-SNR (dB) | 8 / 9 | — | [-0.22065, +1.22497] | 2109 / 10000 | 7891 |
| 1 | Mel-SSIM | 8 / 9 | — | [+0.15048, +0.23069] | 3396 / 10000 | 6604 |
| 1 | Multi-Mel-SNR (dB) | 8 / 9 | — | [-0.45460, +1.14653] | 3396 / 10000 | 6604 |

[Khoảng và độ phủ khi ghép PQ của C2](../../outputs/lanes/c2/v34_xband_source_sensitivity/matched_pq.csv)

## Đối chứng EQ DeepAFx-ST trên dark và xband đơn lỗi

Mỗi nguồn có trọng số bằng nhau sau khi chọn biến thể đơn lỗi. Bảng ghi số nguồn và số cặp có điểm trên số dự kiến của từng nhóm. Hình vẽ các hiệu trực tiếp khi PQ và cả hai fidelity đều đủ trên toàn panel dark/xband. Các đoạn quanh điểm là CI95 ghép theo nguồn.

| Nhóm | Phép đo | Metric | Nguồn · cặp | Điểm hoặc hiệu | CI95 | Lượt dùng cho CI95 |
|---|---|---|---:|---:|---|---|
| dark/xband | Điểm EQ | Mel-SSIM | 16/16 · 17/17 | +0.91355 | [+0.89127, +0.93354] | Toàn bộ · 10000 |
| dark/xband | Điểm EQ | Multi-Mel-SNR (dB) | 16/16 · 17/17 | +3.92131 | [+1.61626, +6.10633] | Toàn bộ · 10000 |
| dark/xband | Điểm EQ | LSD | 16/16 · 17/17 | +7.61843 | [+6.57512, +8.72681] | Toàn bộ · 10000 |
| dark/xband | Điểm EQ | KL thô | 16/16 · 17/17 | +0.00375 | [+0.00226, +0.00530] | Toàn bộ · 10000 |
| dark/xband | Điểm EQ | Audiobox PQ | 16/16 · 17/17 | +7.72863 | [+7.53421, +7.90319] | Toàn bộ · 10000 |
| dark/xband | Điểm EQ | ViSQOL | 16/16 · 17/17 | +4.07702 | [+3.93211, +4.21992] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | Mel-SSIM | 16/16 · 17/17 | +0.24610 | [+0.19557, +0.29251] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | Multi-Mel-SNR (dB) | 16/16 · 17/17 | -4.29898 | [-6.98634, -1.67747] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | LSD | 16/16 · 17/17 | -5.49339 | [-7.40335, -3.58732] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | KL thô | 16/16 · 17/17 | +0.00306 | [+0.00173, +0.00443] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | Audiobox PQ | 16/16 · 17/17 | -0.16949 | [-0.29531, -0.04320] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | ViSQOL | 16/16 · 17/17 | +0.07283 | [-0.11593, +0.25642] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | Mel-SSIM | 16/16 · 17/17 | -0.01025 | [-0.02130, +0.00109] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | Multi-Mel-SNR (dB) | 16/16 · 17/17 | -7.12503 | [-12.38104, -2.45507] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | LSD | 16/16 · 17/17 | +0.15784 | [-0.84634, +1.15898] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | KL thô | 16/16 · 17/17 | -0.00038 | [-0.00144, +0.00065] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | Audiobox PQ | 16/16 · 17/17 | -0.18623 | [-0.25347, -0.12331] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | ViSQOL | 16/16 · 17/17 | -0.01860 | [-0.10047, +0.08041] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | Mel-SSIM | 16/16 · 17/17 | -0.03096 | [-0.04153, -0.02109] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | Multi-Mel-SNR (dB) | 16/16 · 17/17 | -9.32657 | [-14.98085, -4.35994] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | LSD | 16/16 · 17/17 | +0.96420 | [-0.25402, +2.16039] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | KL thô | 16/16 · 17/17 | +0.00057 | [-0.00039, +0.00153] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | Audiobox PQ | 7/16 · 8/17 | -0.21596 | [-0.30066, -0.13709] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | ViSQOL | 7/16 · 8/17 | -0.18532 | [-0.26032, -0.11257] | Toàn bộ · 10000 |
| dark/xband | EQ trừ blend ở PQ khớp (11 mức) | Mel-SSIM | 7/16 · 8/17 | — | [+0.07432, +0.21004] | Có điều kiện · 48/10000 |
| dark/xband | EQ trừ blend ở PQ khớp (11 mức) | Multi-Mel-SNR (dB) | 7/16 · 8/17 | — | [-8.42309, -3.34111] | Có điều kiện · 48/10000 |
| dark | EQ trừ S | Sai số dark | 8/8 · 8/8 | +0.00481 | [-0.00220, +0.01170] | Toàn bộ · 10000 |
| xband | EQ trừ S | Sai số cosin xband | 8/8 · 9/9 | +0.11611 | [+0.05460, +0.17873] | Toàn bộ · 10000 |
| dark/xband | Điểm EQ | FAD-CLAP | 16/16 · 17/17 | +0.15450 | [+0.11557, +0.21099] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | FAD-CLAP | 16/16 · 17/17 | -0.30741 | [-0.39432, -0.22924] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | FAD-CLAP | 16/16 · 17/17 | +0.02160 | [-0.00515, +0.05235] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | FAD-CLAP | 7/16 · 8/17 | +0.05377 | [+0.02110, +0.09593] | Toàn bộ · 10000 |

[Điểm, hiệu ghép và miền PQ của EQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_summary.csv) · [FAD-CLAP trên đúng nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_fad.csv)

## FAD-CLAP của E3 trên latent dự đoán

Mỗi hiệu lấy FAD của E3 đến phân phối sạch trừ FAD của hệ tham chiếu đến cùng phân phối. C3 cân đều nguồn và chia trọng số cho các biến thể đủ điều kiện trong từng nguồn. Cả hai FAD được tính lại trong mỗi lượt bootstrap. CI95 pointwise dùng 10.000 lượt theo nguồn, seed 20261120.

| Hệ tham chiếu | w | DEV_FIT32 · 32 nguồn, 224 cặp | FOCUS/vocal · 28 nguồn, 140 cặp | Bản phối có giọng · 17 nguồn, 119 cặp |
|---|---:|---:|---:|---:|
| S (PCM16) | 0 | -0.05131 [-0.07596, -0.02542] | -0.05193 [-0.07717, -0.02179] | -0.03879 [-0.06969, +0.00353] |
| S (PCM16) | 0.25 | -0.04407 [-0.07207, -0.01641] | -0.05600 [-0.10373, -0.01555] | -0.02382 [-0.05504, +0.01417] |
| S (PCM16) | 0.5 | -0.03759 [-0.06029, -0.00975] | -0.04803 [-0.09084, -0.00938] | -0.01804 [-0.04463, +0.01893] |
| S (PCM16) | 0.75 | -0.01890 [-0.03645, +0.00613] | -0.02898 [-0.05867, +0.00071] | -0.00329 [-0.02695, +0.02791] |
| S (PCM16) | 1 | +0.01669 [-0.00197, +0.04304] | +0.00227 [-0.03004, +0.03590] | +0.02853 [-0.00126, +0.06353] |
| E3 w=0 (FLOAT) | 0.25 | +0.00724 [-0.00317, +0.01814] | -0.00407 [-0.03970, +0.01790] | +0.01497 [+0.00014, +0.03059] |
| E3 w=0 (FLOAT) | 0.5 | +0.01372 [-0.00000, +0.03209] | +0.00391 [-0.02765, +0.02867] | +0.02075 [-0.00352, +0.04800] |
| E3 w=0 (FLOAT) | 0.75 | +0.03241 [+0.01260, +0.05853] | +0.02296 [-0.00604, +0.05084] | +0.03550 [-0.00103, +0.07235] |
| E3 w=0 (FLOAT) | 1 | +0.06800 [+0.03632, +0.10691] | +0.05421 [+0.00785, +0.09867] | +0.06732 [+0.00981, +0.12374] |

![Các hiệu FAD-CLAP theo hệ tham chiếu và CI95](P1_FAD_E3.png)

C3 đã tái lập 15 hiệu so với S từ embedding gốc bằng SVD và ước lượng thêm 12 hiệu so với E3 w=0 bằng cùng lượt lấy mẫu. Biên lập kế hoạch +0,02 áp dụng cho hiệu E3 trừ S trên hợp FOCUS/vocal. E3 w=0 dùng cùng renderer FLOAT với các mức w dương. S là tham chiếu PCM16. Các panel chồng lấn theo nguồn. Cột bản phối có giọng dùng embedding của cả bản phối. [FAD-CLAP của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv) · [Hai tham chiếu waveform tại w=0](../v33/PRECISION_AND_EXPORT.md)

## IAD-shuffle trên latent dự đoán

Giữ latent và checkpoint của E3. Tại mỗi w, thay X đích bằng X của một bài khác. Hệ số chiếu đo thay đổi đầu ra theo hướng X nguồn cho trừ X đích. Hiệu MSE lấy output shuffle trừ output đúng X ở cùng w, với cùng một tín hiệu tham chiếu. Hệ số chiếu có thể lớn hơn 1.

| Tập | w | n nguồn / cặp | Hệ số chiếu [CI95] | ΔMSE đến X nguồn cho [CI95] | ΔMSE đến C đích [CI95] |
|---|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 0.000 [0.000, 0.000] | 0.00000 [0.00000, 0.00000] | 0.00000 [0.00000, 0.00000] |
| DEV_FIT32 | 0.25 | 32 / 224 | 0.177 [0.107, 0.272] | -0.01218 [-0.01504, -0.00954] | 0.00132 [0.00051, 0.00225] |
| DEV_FIT32 | 0.5 | 32 / 224 | 0.355 [0.206, 0.562] | -0.02296 [-0.02807, -0.01820] | 0.00270 [0.00143, 0.00420] |
| DEV_FIT32 | 0.75 | 32 / 224 | 0.526 [0.288, 0.858] | -0.03113 [-0.03775, -0.02489] | 0.00427 [0.00263, 0.00625] |
| DEV_FIT32 | 1 | 32 / 224 | 0.671 [0.342, 1.132] | -0.03585 [-0.04325, -0.02880] | 0.00600 [0.00395, 0.00846] |
| FOCUS/vocal | 1 | 28 / 140 | 0.935 [0.317, 2.095] | -0.04546 [-0.05969, -0.03266] | 0.00826 [0.00545, 0.01135] |
| Bản phối có giọng | 1 | 17 / 119 | 0.393 [0.281, 0.540] | -0.04186 [-0.05253, -0.03144] | 0.00702 [0.00371, 0.01098] |

C3 cân đều nguồn đích, dùng 10.000 draw (seed 20261120) và giữ cố định hoán vị nguồn cho (seed 20333). Các hàng FOCUS/vocal và bản phối có giọng chồng lấn với tập đầy đủ. Đây là phép đo trên waveform cả bản phối. So IAD với IAD-S tại PQ khớp và endpoint theo separator là hai phép đo riêng. [Bảng donor của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_summary.csv)

C3 đã tính lại từ đầu ra gốc cả 15 ước lượng của năm hàng DEV_FIT32, gồm số nguồn, trung bình và hai cận CI95. Bản thảo sử dụng năm hàng này. Hai hàng FOCUS/vocal và bản phối có giọng là kết quả thăm dò ngoài phạm vi lần tính lại. [Bảng K4 của toàn bộ 32 nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv)
