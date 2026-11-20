Trên 32 nguồn, hiệu S − X là +0.586 PQ và -0.154 Mel-SSIM, còn phép so IAD với đường blend tại cùng PQ mới có trên bốn nguồn E2.

# P1 · Đường biên fidelity–quality

Kết luận trên dùng nội suy các trung bình thăm dò. CSV của C3 cung cấp CI95 pointwise của từng tọa độ. CI cho **hiệu ở PQ khớp** cần dựng lại đường blend trong cùng lượt bootstrap theo nguồn. Độ phủ của phép ghép được trình bày riêng bên dưới. G1 chưa mở. DEV_FIT32 thuộc tập nhạc SonicMaster đã thấy trong huấn luyện.

![PQ và hai thước đo fidelity, mỗi hàng ghi số nguồn đủ cả hai tọa độ](P1_PARETO.png)

## Các điểm có cùng quần thể

| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|---:|
| S | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] |
| Blend α=0.1 | 4 | 7.328 [6.350, 8.115] | 0.635 [0.586, 0.683] | 6.184 [4.716, 7.625] |
| Blend α=0.2 | 4 | 7.243 [6.203, 8.089] | 0.658 [0.603, 0.712] | 6.341 [5.083, 7.586] |
| Blend α=0.3 | 4 | 7.172 [6.138, 8.060] | 0.678 [0.622, 0.735] | 6.309 [5.251, 7.367] |
| Blend α=0.4 | 4 | 7.108 [6.081, 8.029] | 0.697 [0.641, 0.752] | 6.199 [5.329, 7.069] |
| Blend α=0.5 | 4 | 7.048 [6.011, 7.993] | 0.713 [0.661, 0.765] | 6.041 [5.354, 6.728] |
| Blend α=0.6 | 4 | 6.983 [5.934, 7.947] | 0.728 [0.681, 0.776] | 5.839 [5.343, 6.334] |
| Blend α=0.7 | 4 | 6.911 [5.840, 7.888] | 0.743 [0.697, 0.784] | 5.582 [5.289, 5.899] |
| Blend α=0.8 | 4 | 6.835 [5.746, 7.820] | 0.758 [0.712, 0.792] | 5.205 [5.019, 5.378] |
| Blend α=0.9 | 4 | 6.749 [5.649, 7.751] | 0.773 [0.729, 0.802] | 4.525 [4.208, 4.841] |
| X | 4 | 6.622 [5.637, 7.601] | 0.814 [0.792, 0.827] | 6.606 [3.206, 10.007] |
| Cv(X) | 4 | 6.696 [5.725, 7.642] | 0.557 [0.514, 0.600] | 2.343 [1.502, 3.183] |
| M1 | 4 | 7.170 [6.171, 7.951] | 0.745 [0.721, 0.771] | 7.791 [3.879, 11.703] |
| POST | 4 | — | 0.593 [0.559, 0.626] | 5.421 [3.792, 6.908] |
| DFT0 oracle | 4 | 7.492 [6.856, 7.996] | 0.680 [0.637, 0.717] | 10.432 [7.798, 13.021] |
| IAD oracle w=0 · Cv sạch | 4 | 7.378 [6.420, 8.118] | 0.660 [0.620, 0.697] | 9.709 [6.570, 12.661] |
| IAD oracle w=0.25 | 4 | 7.377 [6.392, 8.106] | 0.681 [0.643, 0.716] | 10.363 [7.741, 12.935] |
| IAD oracle w=0.5 | 4 | 7.296 [6.205, 8.085] | 0.707 [0.673, 0.742] | 10.825 [8.571, 13.135] |
| IAD oracle w=0.75 | 4 | 7.217 [6.058, 8.068] | 0.730 [0.699, 0.766] | 11.057 [8.998, 13.245] |
| IAD oracle w=1 | 4 | 7.146 [5.934, 8.053] | 0.748 [0.718, 0.785] | 11.098 [9.010, 13.286] |

Điểm w=0 của E2 là D(E(C)). Cv(X) là D(E(X)). Mỗi hàng dùng cùng panel. Dấu gạch biểu thị metric chưa đủ số nguồn. Đối chứng IAD-S và IAD-shuffle, POST, IAD và DFT0 thực dụng được đưa lên hình khi có đủ cả ba tọa độ trên cùng panel.

## Khoảng cách với blend tại PQ khớp

Trên 4 nguồn E2, 3/3 điểm IAD oracle nằm trong miền PQ của blend có trung bình cao hơn ở cả Mel-SSIM và Multi-Mel-SNR.

| Điểm E2 (n=4) | PQ mục tiêu | Δ Mel-SSIM | Δ Multi-Mel-SNR (dB) |
|---|---:|---:|---:|
| IAD oracle w=0.5 | 7.296 | +0.0633 | +4.582 |
| IAD oracle w=0.75 | 7.217 | +0.0645 | +4.728 |
| IAD oracle w=1 | 7.146 | +0.0622 | +4.834 |

Các điểm ngoài miền blend không được ngoại suy. Bảng trình bày toàn bộ các mức w có thể ghép. Đường nội suy nối các cấu hình đã chấm; nó không tạo waveform ở alpha trung gian. M1 và DFT0 trên hình là các điểm đo trực tiếp.

## Kết quả đủ 32 nguồn DEV_FIT

| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|---:|
| C | 32 | 7.864 [7.683, 8.010] | 1.000 [1.000, 1.000] | 183.794 [180.727, 186.662] |
| S | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] |
| Blend α=0.1 | 32 | — | 0.642 [0.619, 0.665] | 5.727 [5.077, 6.373] |
| Blend α=0.2 | 32 | — | 0.659 [0.636, 0.681] | 5.881 [5.247, 6.529] |
| Blend α=0.3 | 32 | — | 0.676 [0.654, 0.697] | 5.953 [5.331, 6.590] |
| Blend α=0.4 | 32 | — | 0.693 [0.672, 0.713] | 5.980 [5.359, 6.616] |
| Blend α=0.5 | 32 | — | 0.710 [0.690, 0.729] | 5.975 [5.342, 6.617] |
| Blend α=0.6 | 32 | — | 0.726 [0.706, 0.744] | 5.943 [5.294, 6.611] |
| Blend α=0.7 | 32 | — | 0.739 [0.720, 0.757] | 5.886 [5.205, 6.584] |
| Blend α=0.8 | 32 | — | 0.750 [0.731, 0.767] | 5.790 [5.062, 6.549] |
| Blend α=0.9 | 32 | — | 0.757 [0.739, 0.774] | 5.642 [4.818, 6.536] |
| X | 32 | 7.049 [6.784, 7.299] | 0.784 [0.765, 0.802] | 9.271 [7.722, 10.863] |
| Cv(X) | 32 | 6.970 [6.674, 7.248] | 0.567 [0.544, 0.591] | 3.131 [2.573, 3.696] |
| M1 | 32 | — | 0.749 [0.725, 0.773] | 9.420 [7.926, 10.960] |

Mỗi nguồn có cùng trọng số. Dấu gạch biểu thị metric chưa đủ 32 nguồn trên cùng arm. Multi-Mel-SNR của C so với chính nó được giữ trong bảng để đọc cùng thang đo của scorer.

Nguồn là CSV tổng hợp C3. Hình dùng nguyên mean và CI95 đã giao. [Bảng điểm và độ phủ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/arm_summary.csv) · [Bản giải thích của C3](../lanes/c3/DEV_FIT32_v34.md)

**S so với X trên 32 nguồn.** Các hiệu dưới đây dùng cùng 224 cặp. C3 đã tính CI95 theo nguồn cho X trừ S. Bảng đảo dấu cả hiệu lẫn hai đầu mút để đọc theo chiều phục hồi.

| Metric | Hiệu S − X [CI95] |
|---|---:|
| Audiobox PQ | +0.5864 [+0.3871, +0.7605] |
| Mel-SSIM | -0.1540 [-0.1745, -0.1320] |
| Multi-Mel-SNR (dB) | -3.9016 [-5.5768, -2.2049] |

[Hiệu ghép theo nguồn do C3 tính](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/e0_baseline_spread.csv)

## Đối chiếu M1 và DFT0

Tại PQ trung bình của M1 (7.170, n=4), nội suy các trung bình trên đường IAD oracle cho hiệu so với M1 là -0.0031 Mel-SSIM và +3.294 dB Multi-Mel-SNR. CI cho hai hiệu này chưa có.

DFT0 oracle có PQ 7.492, miền PQ đo được của IAD oracle là [7.146, 7.378]. Khoảng cách nhỏ nhất giữa hai trung bình PQ là 0.114. Có thể báo các điểm đo và contrast ghép từng w, nhưng chưa có phép so hai hệ ở đúng cùng PQ trên lưới này.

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

## Phép ghép trên đúng mask FOCUS/vocal

Bảng riêng này dùng hợp các biến thể FOCUS và panel vocal. C3 khóa một đoạn blend trong mỗi phép ước lượng dưới đây. Mỗi CI được chép nguyên từ kết quả, ô trống nghĩa là phép ghép mất support.

| Điểm | n nguồn | Metric | Hiệu trung bình | CI95 | Draw thiếu giao |
|---|---:|---|---:|---|---:|
| IAD oracle w=0.5 | 4 | mel_ssim | +0.0601 | — | 5919 |
| IAD oracle w=0.5 | 4 | mmsnr | +4.7295 | — | 5919 |
| IAD oracle w=0.75 | 4 | mel_ssim | +0.0588 | — | 6659 |
| IAD oracle w=0.75 | 4 | mmsnr | +4.9106 | — | 6659 |
| IAD oracle w=1 | 4 | mel_ssim | +0.0497 | — | 7677 |
| IAD oracle w=1 | 4 | mmsnr | +5.1109 | — | 7677 |

Số draw thiếu giao được báo trên 10.000 draw theo nguồn. Giữ nguyên tất cả draw khi xét độ tin cậy. [Kết quả C3 trên mask FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/matched_pq.csv)

## FAD-CLAP của E3 trên latent dự đoán

Giá trị âm cho biết phân phối embedding của E3 gần phân phối sạch hơn theo FAD. C3 cân đều nguồn, chia trọng số cho các biến thể đủ điều kiện rồi tính lại cả hai FAD trong mỗi lượt bootstrap. Các cột dùng CI95 pointwise từ 10.000 lượt theo nguồn (seed 20261120). Các panel có nguồn chồng lấn.

| w | DEV_FIT32 · 32 nguồn, 224 cặp | FOCUS/vocal · 28 nguồn, 140 cặp | Bản phối có giọng · 17 nguồn, 119 cặp |
|---:|---:|---:|---:|
| 0 | -0.05131 [-0.07596, -0.02542] | -0.05193 [-0.07717, -0.02179] | -0.03879 [-0.06969, +0.00353] |
| 0.25 | -0.04407 [-0.07207, -0.01641] | -0.05600 [-0.10373, -0.01555] | -0.02382 [-0.05504, +0.01417] |
| 0.5 | -0.03759 [-0.06029, -0.00975] | -0.04803 [-0.09084, -0.00938] | -0.01804 [-0.04463, +0.01893] |
| 0.75 | -0.01890 [-0.03645, +0.00613] | -0.02898 [-0.05867, +0.00071] | -0.00329 [-0.02695, +0.02791] |
| 1 | +0.01669 [-0.00197, +0.04304] | +0.00227 [-0.03004, +0.03590] | +0.02853 [-0.00126, +0.06353] |

![Hiệu FAD-CLAP E3 trừ S và CI95 theo nguồn qua năm mức w](P1_FAD_E3.png)

Ở w=1 trên 28 nguồn FOCUS/vocal, cận trên CI95 của hiệu là +0,03590. Ở w=0, E3 tắt adapter và render FLOAT, còn S là bản tham chiếu PCM16. Chênh lệch giữa hai đầu ra ở w=0 đã xuất hiện trước khi bật adapter. Đường ngang +0,02 là biên lập kế hoạch trên hợp FOCUS/vocal. Cột bản phối có giọng dùng embedding của cả bản phối. [Bảng FAD-CLAP của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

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
