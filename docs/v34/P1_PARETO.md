Trên FOCUS (28 bài/140 cặp), tại cùng PQ với blend, H-C1 w=0.5 đạt ΔMel-SSIM +0.07014 [+0.03734, +0.08959] và ΔMulti-Mel-SNR +0.26838 [-0.02743, +0.62657] dB (CI95 trên 9768/10000 lượt giao). Ở cùng PQ trên 28 bài FOCUS/140 cặp, thêm stem khi giữ nhãn làm tăng cả hai chỉ số fidelity của bản phối. Khi thêm nhãn và giữ stem, cả hai CI95 đều chứa 0.

# P1 · Đường biên fidelity–quality

Các kết quả là thăm dò trên nhạc thuộc danh mục huấn luyện của SonicMaster. CSV của C3 cung cấp CI95 pointwise theo nguồn. Với các hiệu ở PQ khớp, C3 dựng lại đường so sánh trong từng lượt bootstrap. Các bảng ghi số nguồn, số lượt thiếu giao và phạm vi từng khoảng. G1 chưa mở. [Thiết kế và quyết định trước cổng](../v33/G1_RULE.md)

## Ứng viên prompt-vocal ở điểm đã khóa

Trong gói dùng khi FREEZE, cả bốn w dương vượt biên điểm xband. Ở điểm đã khóa, KL cũng vượt biên. Khi chọn w, C2 có sáu trong tám chỉ số bảo vệ. ViSQOL và FAD-CLAP được chấm riêng. [FREEZE theo quy tắc C2-141](../../outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json) · [K4 điểm đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv) · [K4 sáu chỉ số bảo vệ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_guard_k4.csv)

### Đường PQ–fidelity của H-C1 trên FOCUS và bản phối có giọng

Mỗi đường nối các mức theo thứ tự hệ số đã chấm. Ngôi sao là H-C1 ở w đã khóa, vòng tròn rỗng là blend tại cùng PQ trên chính panel đó. Các thanh ngang và dọc là CI95 riêng của tọa độ tuyệt đối. CI95 của hiệu ghép lấy trực tiếp từ các lượt có giao ở bảng so sánh điểm khóa.

![PQ và hai fidelity của H-C1, E3, blend và DFT0 trên các panel cùng nguồn và biến thể](P1_FOCUS_VOCAL_PARETO.png)

| Panel (bài/cặp) | w H-C1 | Audiobox PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|---:|
| FOCUS (28/140) | 0 | 7.58095 [7.31655, 7.80979] | 0.63427 [0.60751, 0.66387] | 5.98847 [5.16154, 6.83889] |
| FOCUS (28/140) | 0.25 | 7.57044 [7.30219, 7.80378] | 0.67680 [0.65329, 0.70195] | 6.57907 [5.77851, 7.38296] |
| FOCUS (28/140) | 0.5 | 7.53381 [7.26398, 7.77427] | 0.73099 [0.70802, 0.75479] | 6.84167 [6.02926, 7.64663] |
| FOCUS (28/140) | 0.75 | 7.48563 [7.20541, 7.73906] | 0.76377 [0.73857, 0.78923] | 6.85942 [6.04250, 7.66784] |
| FOCUS (28/140) | 1 | 7.41664 [7.12501, 7.68193] | 0.77793 [0.75212, 0.80407] | 6.77817 [5.95621, 7.59543] |
| Bản phối có giọng (17/119) | 0 | 7.25702 [6.90289, 7.54771] | 0.60721 [0.57591, 0.64029] | 5.07015 [4.09621, 6.01253] |
| Bản phối có giọng (17/119) | 0.25 | 7.23428 [6.88063, 7.52663] | 0.65528 [0.62750, 0.68272] | 5.72012 [4.77295, 6.62506] |
| Bản phối có giọng (17/119) | 0.5 | 7.16587 [6.82973, 7.45405] | 0.71375 [0.69036, 0.73561] | 5.94887 [5.01605, 6.83171] |
| Bản phối có giọng (17/119) | 0.75 | 7.08445 [6.74685, 7.37850] | 0.74384 [0.72299, 0.76318] | 5.91156 [5.00122, 6.79419] |
| Bản phối có giọng (17/119) | 1 | 6.99034 [6.64704, 7.29482] | 0.75412 [0.73567, 0.77142] | 5.78620 [4.88855, 6.66727] |

[Tọa độ của C3 cho C1-156](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-panel-scores-r1/focus_scores.csv) · [Các đối chứng trên cùng mask](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_scores.csv) · [Hiệu ghép của điểm khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv)

### ViSQOL và FAD-CLAP của điểm prompt-vocal đã khóa

Hai hiệu lấy ứng viên trừ S trên FOCUS/vocal. CI95 dùng cùng các lượt lấy lại bài. ViSQOL cao hơn và FAD-CLAP thấp hơn là thuận lợi.

| Chỉ số | Nguồn · cặp có điểm / đủ điều kiện | Hiệu [CI95] đã kiểm | Phía trong biên | K4 |
|---|---:|---:|---:|---|
| ViSQOL | 28/28 · 140/140 | +0.13156 [+0.09398, +0.16919] | > -0.02 | Khớp |
| FAD-CLAP | 28/28 · 140/140 | -0.03703 [-0.08114, +0.00178] | < +0.02 | Khớp |

[Kết quả tính lại của C3 tại đúng checkpoint](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/frozen_quality_k4.csv)

### Chất lượng khi bật adapter trên cùng bộ giải mã

C2 so H-C1 ở w=0,50 với w=0 trên cùng latent và cùng quy trình xuất âm thanh FLOAT. Các biên bảo vệ ViSQOL và FAD-CLAP dùng bản SonicMaster phát hành S (PCM16) làm mốc. PQ và ViSQOL cao hơn là thuận lợi. FAD-CLAP thấp hơn là thuận lợi và được tính trên phân bố của cả panel.

| Panel (bài/cặp) | ΔPQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP ghép [CI95] |
|---|---:|---:|---:|
| FOCUS (28/140) | -0.04714 [-0.10573, +0.01462] | +0.13161 [+0.09404, +0.16925] | +0.01490 [-0.01995, +0.04045] |
| DEV_FIT32 (32/224) | -0.06946 [-0.11864, -0.01696] | +0.12076 [+0.08550, +0.15599] | +0.02434 [+0.01036, +0.04257] |
| Bản phối có giọng (17/119) | -0.09116 [-0.17529, +0.00546] | +0.13563 [+0.09270, +0.17669] | +0.02885 [+0.00413, +0.05706] |

Trên FOCUS, C3 đo trực tiếp hiệu FAD-CLAP giữa hai mốc. Bản FLOAT ở w=0 trừ S đạt -0.05193 [-0.07717, -0.02179]. [Hiệu và CI95 ghép theo bài của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/fad32.csv)

C2 đếm các bài có đủ cả PQ và ViSQOL sau khi lấy trung bình các biến thể của từng bài. CI95 của tỷ lệ thăm dò lấy lại bài trong từng panel. Ba panel có bài trùng nhau.

| Panel (bài/cặp) | Tăng ViSQOL · % [CI95] | Tăng ViSQOL, giảm PQ · % [CI95] | Tăng ViSQOL, giữ hoặc tăng PQ · % [CI95] | Trong cột trước, số bài giữ nguyên PQ |
|---|---:|---:|---:|---:|
| FOCUS (28/140) | 26/28 · 92.9% [82.1, 100.0] | 19/28 · 67.9% [50.0, 85.7] | 7/28 · 25.0% [10.7, 42.9] | 0 |
| DEV_FIT32 (32/224) | 28/32 · 87.5% [75.0, 96.9] | 23/32 · 71.9% [56.2, 87.5] | 5/32 · 15.6% [3.1, 28.1] | 0 |
| Bản phối có giọng (17/119) | 16/17 · 94.1% [82.4, 100.0] | 15/17 · 88.2% [70.6, 100.0] | 1/17 · 5.9% [0.0, 17.6] | 0 |

[Hiệu bật trừ tắt và tỷ lệ theo bài](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-off-quality32-r1/collected/round2-quality/off_quality.csv) · [Hiệu PQ và ViSQOL của từng bài](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-off-quality32-r1/collected/round2-quality/off_quality_sources.csv)

Trước E3 tại cùng PQ trên 28 nguồn/140 cặp FOCUS, prompt-vocal đạt +0.00278 Mel-SSIM [-0.02953, +0.01377] và +0.01947 dB Multi-Mel-SNR [-0.02590, +0.09652]. CI95 dùng 9990/10000 lượt có giao. Cả hai hiệu dương trong 6480/10000 lượt. [Phép so đã được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-reference-k4-r1/frozen_e3_reference_k4.csv)

### Khoảng cách phổ ở cùng PQ bản phối

Hiệu lấy LSD của H-C1 trừ LSD của đối chứng. Giá trị âm nghĩa là phổ của ứng viên gần bản sạch hơn. Trên mỗi lượt, C3 chọn nghiệm có LSD thấp nhất của từng đối chứng. CI95 chỉ dùng các lượt có giao.

| Panel | Nguồn / cặp | Đối chứng | ΔLSD, dB [CI95] | Lượt có giao | Thiếu giao | Lượt LSD thấp hơn |
|---|---:|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | Blend | -3.05148 [-3.88293, -2.21071] | 9973 / 10000 | 27 | 9973 / 10000 |
| DEV_FIT32 | 32 / 224 | E3 | +0.02572 [-0.11056, +0.36467] | 10000 / 10000 | 0 | 3389 / 10000 |
| FOCUS/vocal | 28 / 140 | Blend | -2.54535 [-3.40535, -1.54606] | 9768 / 10000 | 232 | 9768 / 10000 |
| FOCUS/vocal | 28 / 140 | E3 | -0.02332 [-0.27530, +0.65172] | 9990 / 10000 | 10 | 5977 / 10000 |
| Bản phối có giọng | 17 / 119 | Blend | -3.21775 [-4.29902, -1.96259] | 9950 / 10000 | 50 | 9950 / 10000 |
| Bản phối có giọng | 17 / 119 | E3 | -0.08885 [-0.27115, +0.37082] | 9993 / 10000 | 7 | 7497 / 10000 |

[Hiệu ghép từ điểm gốc, độ phủ và các nghiệm trung bình](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/matched_lsd_visqol.csv)

### Giọng của blend tại PQ bản phối của prompt-vocal

Trên 17 bài DEV_FIT có giọng (119 cặp), prompt-vocal w=0.5 có PQ bản phối 7.16587. Đường blend trung bình có nghiệm α=0.24284. Trong 10000 lượt lấy lại bài, có 9950 lượt khớp PQ và 50 lượt thiếu giao. Mỗi bộ tách dùng nghiệm có khoảng cách stem blend đến stem sạch nhỏ nhất.

R là phần khoảng cách của S vượt sàn bộ tách mà blend thu hẹp. C3 cân đều các bài, rồi lấy tỷ số giữa hai trung bình. CI95 dùng các lượt có giao. CI95 của R cần mẫu số dương trong mọi lượt đó.

| Bộ tách · 17 bài / 119 cặp | Khoảng cách stem blend đến stem sạch [CI95] | R của blend, % [CI95] |
|---|---:|---:|
| HTDemucs | 0.97143 [0.89420, 1.05999] | +7.84 [+1.96, +13.70] |
| SCNet-small | 0.96437 [0.88677, 1.04865] | +9.29 [+3.37, +15.86] |
| Mel-Band RoFormer | 0.95552 [0.87724, 1.04419] | +9.74 [+3.79, +16.58] |

[Đối chứng giọng đã kiểm độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv)

Trên bản phối của cùng 17 bài, H-C1 trừ blend đạt +0.07510 [+0.05013, +0.09064] Mel-SSIM và +0.19013 [-0.08535, +0.54400] dB Multi-Mel-SNR (CI95 có điều kiện). Có 8880/10000 lượt vượt cả blend và DFT0 ở cả hai fidelity. Đây là cận trên cho số lượt cùng thuận về bản phối và giọng trên đủ 17 bài. [K4 của bản phối](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv)

### Giọng của prompt-vocal so với blend ở cùng PQ bản phối

Ở w=0.5, có đủ bảy biến thể trên cả ba bộ tách cho 17/17 bài và 119/119 cặp.
PQ bản phối của 17 bài là 7.16587. Có 9950/10000 lượt khớp blend và 50 lượt thiếu giao.

R đo phần khoảng cách của S vượt sàn mà ứng viên thu hẹp. Hiệu khoảng cách lấy blend trừ ứng viên. ΔR dương khi ứng viên phục hồi nhiều hơn blend. CI95 của R dùng toàn bộ 10000 lượt lấy lại bài. Hai CI95 so với blend chỉ dùng các lượt có giao. CI95 của tỷ lệ cần mẫu số dương ở mọi lượt dùng cho khoảng.

| Bộ tách | R của H-C1, % [CI95] | Hiệu khoảng cách [CI95] | ΔR trước blend, điểm phần trăm [CI95] |
|---|---:|---:|---:|
| HTDemucs | +19.51 [+13.94, +27.11] | +0.06735 [+0.05075, +0.08791] | +11.67 [+8.79, +16.25] |
| SCNet-small | +19.09 [+13.95, +25.20] | +0.05712 [+0.03738, +0.07811] | +9.80 [+6.62, +13.58] |
| Mel-Band RoFormer | +21.93 [+15.85, +29.69] | +0.06985 [+0.05490, +0.08835] | +12.19 [+9.82, +15.44] |

H-C1 đạt đồng thời hai điều kiện trong 8880/10000 lượt. Bản phối đạt khi cả hai fidelity vượt blend ở cùng PQ và DFT0. Giọng đạt khi ứng viên gần stem tách từ bản sạch hơn blend theo cả ba bộ tách. Mọi lượt thiếu giao nằm trong mẫu số.

| Trên 10.000 lượt | Giọng đạt | Giọng chưa đạt |
|---|---:|---:|
| Bản phối đạt | 8880 | 0 |
| Bản phối chưa đạt | 1070 | 50 |

[Hiệu ghép giọng của ứng viên](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_vocal_paired.csv) · [Số lượt ghép bản phối và giọng](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_mix_vocal_joint.csv)

### Giọng của prompt-vocal so với E3 vòng một

ΔR là số điểm phần trăm phục hồi thêm so với E3, tính bằng khoảng cách stem E3 trừ khoảng cách stem H-C1 rồi chia cho phần khoảng cách của S vượt sàn bộ tách. Mỗi bộ tách dùng stem tách từ cùng bản sạch. Ở cùng w, CI95 lấy lại bài trực tiếp. Ở cùng PQ bản phối, mỗi bộ tách dùng nghiệm có khoảng cách E3 nhỏ nhất và CI95 chỉ dùng các lượt có giao. Mẫu số của số lượt cả ba stem gần hơn gồm cả lượt thiếu giao.

| Phép so | Bài / cặp | PQ đích | w E3 | HTDemucs ΔR [CI95] | SCNet-small ΔR [CI95] | Mel-Band RoFormer ΔR [CI95] | Lượt so được / tổng | Thiếu giao | Cả ba stem gần hơn / tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cùng w | 17 / 119 | 7.16587 | 0.5 | +3.09 [+1.36, +5.76] | +2.49 [+1.41, +3.91] | +2.10 [+1.16, +3.39] | 10000/10000 | 0 | 10000/10000 |
| Cùng PQ | 17 / 119 | 7.16587 | 0.48858 | +3.41 [+1.01, +5.75] | +2.78 [+1.36, +4.18] | +2.50 [-0.79, +3.93] | 9993/10000 | 7 | 9621/10000 |

E3 đã khóa ở w=0,25 cho vòng một. Hai hàng trên mô tả thay đổi của toàn cấu hình. [Phép so nguồn ghép của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-stem17-r1/collected/round2-stem/paired_stems.csv) · [Sáu hiệu do C3 tính lại độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-stems17-k4-r1/frozen_e3_stems_k4.csv)

### Số bài có ViSQOL cao hơn E3

C2 áp nghiệm của đường PQ trung bình từng panel cho mọi bài trong panel đó. Các số đếm thăm dò dùng bài làm đơn vị. Ba panel có bài trùng nhau.

| Panel | Bài / cặp | PQ đích | Bài tăng ở cùng w / tổng | Bài tăng ở cùng PQ / tổng |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 7.56636 | 9 / 32 | 11 / 32 |
| FOCUS/vocal | 28 / 140 | 7.53381 | 9 / 28 | 9 / 28 |
| Bản phối có giọng | 17 / 119 | 7.16587 | 6 / 17 | 8 / 17 |

[Điểm theo từng bài và nghiệm của đối chứng E3](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-quality-sources-r1/collected/round2-source-pairs/paired_sources.csv)

### Đóng góp của xband vào hiệu prompt-vocal trừ E3 trên FOCUS

Ở PQ của prompt-vocal w=0,5, cả hai phần dùng nghiệm mạnh nhất của E3 trên toàn panel cho từng metric. Các biến thể được chia thành hai nhóm và giữ nguyên trọng số trong nguồn. Tổng hai đóng góp bằng hiệu panel. Một nguồn có thể góp biến thể cho cả hai nhóm. CI95 dùng các lượt nguồn ghép được PQ đích.

| Metric | Toàn panel, nguồn / cặp | Xband, nguồn / cặp | Trọng số xband | Đóng góp xband [CI95] | Phần còn lại, nguồn / cặp | Đóng góp còn lại [CI95] | Lượt có giao / tổng |
|---|---:|---:|---:|---|---:|---|---:|
| mel_ssim | 28 / 140 | 8 / 9 | 12.84% | +0.00027 [-0.00712, +0.00205] | 27 / 131 | +0.00251 [-0.02204, +0.01239] | 9990 / 10000 |
| mmsnr | 28 / 140 | 8 / 9 | 12.84% | +0.00877 [-0.00037, +0.04137] | 27 / 131 | +0.01070 [-0.04956, +0.08646] | 9990 / 10000 |

C2 báo hai đóng góp ở mức thăm dò. Hai giới hạn của CI95 toàn panel được tính sau khi cộng hai thành phần trong từng lượt.

[Phân rã ở cùng w và ở cùng PQ của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-panels-r1/collected/round2-xband-panel/full_vs_e3.csv)

#### Khi ghép tại PQ riêng của xband

C2 dựng lại đường PQ trên tám nguồn và chín biến thể xband đơn ở prompt-vocal w=0.5. Dấu gạch ở cột hiệu nghĩa là đường trung bình của đối chứng thiếu giao. CI95 chỉ dùng các lượt có giao. Mẫu số của số lượt cùng thắng gồm cả các lượt thiếu giao.

| Đối chứng | PQ đích xband | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Có giao / tổng | Cùng tăng / tổng |
|---|---:|---:|---:|---:|---:|
| Blend 16 | 7.99359 | -0.09583 [-0.12755, +0.13838] | +2.87561 [+0.09465, +3.84357] | 7395/10000 | 837/10000 |
| E3 | 7.99359 | — [-0.07918, +0.11467] | — [+0.02724, +0.50441] | 4024/10000 | 2652/10000 |

C2 cũng đo ViSQOL tại PQ riêng của xband. Khoảng phân vị dùng các lượt giao, kể cả khi đường PQ trung bình thiếu nghiệm. Cột cuối đếm lượt tăng đồng thời Mel-SSIM, Multi-Mel-SNR và ViSQOL.

| Đối chứng | ΔViSQOL MOS-LQO [CI95 có điều kiện] | Có giao / tổng | Ba chỉ số tăng / tổng |
|---|---:|---:|---:|
| Blend 16 | +0.02933 [-0.15587, +0.23476] | 7395 / 10000 | 650 / 10000 |
| E3 | — [-0.04007, +0.07524] | 4024 / 10000 | 2589 / 10000 |

[So với Blend 16 trên tám nguồn](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-quality-r1/collected/round2-xband/full_vs_blend16.csv) · [So với E3 trên tám nguồn](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-quality-r1/collected/round2-xband/full_vs_e3.csv)

### Cận trên power toàn luật của prompt-vocal ở điểm đã khóa

Mô phỏng dùng phân bố 28 nguồn FOCUS/140 cặp trên DEV_FIT. Hiệu thiết kế trước mỗi đối chứng là +0,03 Mel-SSIM và +0,5 dB, với ΔPQ và các hiệu bảo vệ bằng 0. Mỗi lượt qua toàn luật phải vượt bốn kiểm fidelity sau Holm, sáu kiểm không kém hơn (PQ, KL và bốn sai số thuộc tính), cùng hai kiểm ViSQOL và FAD-CLAP. CI95 Monte Carlo mô tả sai số mô phỏng của cận trên khi cố định phân bố FIT và bộ hiệu chuẩn.

| n giả lập | Qua bốn kiểm fidelity / 10.000 | Qua cả mười kiểm / 10.000 | Cận trên [CI95 MC] |
|---:|---:|---:|---:|
| 64 | 8396 | 56 | 0.56% [0.43%, 0.73%] |
| 90 | 9154 | 162 | 1.62% [1.39%, 1.89%] |
| 128 | 9642 | 830 | 8.30% [7.78%, 8.86%] |
| 192 | 9923 | 1982 | 19.82% [19.05%, 20.61%] |
| 256 | 9991 | 3404 | 34.04% [33.12%, 34.97%] |

Cả năm cỡ mẫu đều có cận trên dưới 80% trong kịch bản thiết kế. C1 giữ DEV_GATE đóng.

C3 đã tính lại độc lập năm hàng thiết kế từ điểm từng biến thể. [Số lượt và CI95 Monte Carlo đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-design-power-k4-r1/frozen_design_power_k4.csv)

#### Độ nhạy theo PQ và raw KL

Mỗi ô ghi số lượt qua mười kiểm trên 10.000 lượt và cận trên power [CI95 Monte Carlo]. Trong một hàng, hiệu fidelity, đích PQ và các lượt lấy mẫu giữ cố định. Cột giữa thay riêng hiệu raw KL trừ S bằng trung bình FIT. Cột cuối dùng thêm trung bình FIT của bốn sai số thuộc tính.

| n giả lập | ΔPQ trừ DFT0 | KL và thuộc tính trung tính | Chỉ KL theo FIT | KL và thuộc tính theo FIT |
|---:|---:|---:|---:|---:|
| 128 | 0 | 830 · 8.30% [7.78%, 8.86%] | 13 · 0.13% [0.08%, 0.22%] | 0 · 0.00% [0.00%, 0.0384%] |
| 128 | -0.025 | 153 · 1.53% [1.31%, 1.79%] | 2 · 0.02% [0.01%, 0.07%] | 0 · 0.00% [0.00%, 0.0384%] |
| 256 | 0 | 3404 · 34.04% [33.12%, 34.97%] | 29 · 0.29% [0.20%, 0.42%] | 0 · 0.00% [0.00%, 0.0384%] |
| 256 | -0.025 | 859 · 8.59% [8.06%, 9.16%] | 5 · 0.05% [0.02%, 0.12%] | 0 · 0.00% [0.00%, 0.0384%] |

[Mô phỏng ứng viên đã khóa của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv)

#### Độ nhạy của riêng phép kiểm PQ theo cơ cấu nhãn

Trên 28 bài FIT/140 cặp, cân theo nhãn của 231/256 nguồn GATE có đại diện cho ΔPQ H-C1 trừ DFT0 bằng +0.12736 [+0.00244, +0.25055]. CI95 giữ cố định số nguồn đích từng ô và tâm của 7 ô chỉ có một bài FIT (123 nguồn đích). Còn 25 nguồn thuộc ô vắng ở FIT.

Nếu ΔPQ thật bằng 0 và SD của ô đơn bằng SD gộp, power của riêng kiểm không kém hơn là 21.79% ở n=231 (biên -0.05, α một phía 0.0125). [Mọi giả định về hiệu thật và SD của ô đơn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/dft0_pq_power.csv)

### ViSQOL của bản phối ở cùng PQ với ứng viên đã khóa

Hiệu lấy ViSQOL của H-C1 trừ đối chứng. Mỗi lượt chọn ViSQOL cao nhất trong mọi nghiệm của đường đối chứng tại PQ đích. Mỗi hàng dùng các bài có đủ điểm cho phép so đó. Tập con có PQ đích và đường đối chứng riêng. Hiệu điểm để trống khi đường trung bình thiếu giao. CI95 dùng các lượt có giao. Mẫu số của số lượt thuận gồm cả lượt thiếu giao.

| Panel | Đối chứng | Bài có điểm / đích | Cặp có điểm / đích | PQ đích | ΔViSQOL, MOS-LQO [CI95] | Có giao / tổng | Thiếu giao | ViSQOL cao hơn / tổng |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| FOCUS/vocal | Blend | 28/28 | 140/140 | 7.53381 | +0.09088 [+0.04828, +0.12767] | 9768 / 10000 | 232 | 9768 / 10000 |
| FOCUS/vocal | E3 | 28/28 | 140/140 | 7.53381 | -0.00178 [-0.01227, +0.01182] | 9990 / 10000 | 10 | 4880 / 10000 |
| FOCUS/vocal | Bỏ nhãn, giữ stem | 28/28 | 140/140 | 7.53381 | +0.00349 [+0.00114, +0.00673] | 10000 / 10000 | 0 | 9913 / 10000 |
| FOCUS/vocal | Bỏ stem, giữ nhãn | 28/28 | 140/140 | 7.53381 | +0.03635 [+0.02380, +0.06000] | 9537 / 10000 | 463 | 9537 / 10000 |
| DEV_FIT32 | Blend | 32/32 | 224/224 | 7.56636 | +0.09670 [+0.06854, +0.12482] | 9973 / 10000 | 27 | 9973 / 10000 |
| DEV_FIT32 | E3 | 32/32 | 224/224 | 7.56636 | -0.01115 [-0.02308, -0.00128] | 10000 / 10000 | 0 | 139 / 10000 |
| DEV_FIT32 | Bỏ nhãn, giữ stem | 32/32 | 224/224 | 7.56636 | +0.00481 [+0.00295, +0.00698] | 10000 / 10000 | 0 | 9997 / 10000 |
| DEV_FIT32 | Bỏ stem, giữ nhãn | 32/32 | 224/224 | 7.56636 | +0.02759 [+0.01768, +0.04129] | 9966 / 10000 | 34 | 9966 / 10000 |
| Bản phối có giọng | Blend | 17/17 | 119/119 | 7.16587 | +0.10067 [+0.06351, +0.13437] | 9950 / 10000 | 50 | 9950 / 10000 |
| Bản phối có giọng | E3 | 17/17 | 119/119 | 7.16587 | -0.00061 [-0.01480, +0.01360] | 9993 / 10000 | 7 | 4860 / 10000 |
| Bản phối có giọng | Bỏ nhãn, giữ stem | 17/17 | 119/119 | 7.16587 | +0.00456 [+0.00205, +0.00833] | 10000 / 10000 | 0 | 9986 / 10000 |
| Bản phối có giọng | Bỏ stem, giữ nhãn | 17/17 | 119/119 | 7.16587 | +0.03987 [+0.02900, +0.05688] | 9751 / 10000 | 249 | 9751 / 10000 |

[Bảng C3 · sc203-c3-v34-hc1-operating-quality32-k4-r1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/matched_lsd_visqol.csv) · [Bảng C3 · sc203-c3-v34-ablations-visqol32-r1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/matched_lsd_visqol.csv)

### Đóng góp của nhãn lỗi và nhánh giọng ở điểm đã khóa

Mỗi hiệu lấy prompt-vocal w=0.5 trừ hệ bỏ một đầu vào. Cả ba hệ dùng cùng latent mà SonicMaster sinh từ bản phối X và văn bản hướng dẫn của từng biến thể. Bản bỏ nhãn đặt vector nhãn lỗi ở decoder bằng 0 và giữ stem. Bản bỏ stem giữ bản phối X và nhãn lỗi ở decoder. [Hai đường đưa thông tin vào hệ](../lanes/c2/METHOD_DRAFT_v33.md)

Ở cùng w, mỗi ô ghi hiệu [CI95 theo bài]. Nếu chỉ một phần panel có điểm, số bài/cặp dùng cho ô đó nằm trong ngoặc.

| Panel (bài/cặp đích) | Đối chứng | ΔPQ | ΔMel-SSIM | ΔMulti-Mel-SNR, dB | ΔViSQOL | ΔFAD-CLAP |
|---|---|---:|---:|---:|---:|---:|
| FOCUS/vocal (28/140) | Bỏ nhãn, giữ stem | -0.00445 [-0.00944, -0.00056] | +0.00279 [+0.00217, +0.00344] | +0.00738 [+0.00016, +0.01543] | +0.00319 [+0.00064, +0.00570] | -0.00195 [-0.00551, +0.00058] |
| FOCUS/vocal (28/140) | Bỏ stem, giữ nhãn | +0.01983 [+0.01032, +0.02991] | +0.00377 [+0.00257, +0.00502] | -0.00047 [-0.02748, +0.02510] | +0.02020 [+0.01338, +0.02828] | +0.00592 [-0.00025, +0.01178] |
| DEV_FIT32 (32/224) | Bỏ nhãn, giữ stem | -0.00506 [-0.00939, -0.00173] | +0.00290 [+0.00255, +0.00322] | +0.00316 [-0.00258, +0.00921] | +0.00447 [+0.00270, +0.00622] | -0.00094 [-0.00277, +0.00076] |
| DEV_FIT32 (32/224) | Bỏ stem, giữ nhãn | +0.01755 [+0.00928, +0.02656] | +0.00300 [+0.00180, +0.00423] | -0.00632 [-0.02833, +0.01335] | +0.01693 [+0.01054, +0.02423] | +0.00593 [+0.00215, +0.01037] |
| Bản phối có giọng (17/119) | Bỏ nhãn, giữ stem | -0.00739 [-0.01504, -0.00140] | +0.00269 [+0.00221, +0.00316] | +0.00508 [-0.00371, +0.01428] | +0.00401 [+0.00177, +0.00625] | -0.00260 [-0.00551, +0.00038] |
| Bản phối có giọng (17/119) | Bỏ stem, giữ nhãn | +0.03315 [+0.02080, +0.04533] | +0.00411 [+0.00233, +0.00599] | -0.03102 [-0.06343, -0.00223] | +0.02423 [+0.01550, +0.03501] | +0.00376 [-0.00287, +0.01143] |

Các ô ViSQOL bổ sung dùng hiệu, CI95 và số bài/cặp trong cùng một hàng của đợt đo chất lượng. [Hiệu ViSQOL ghép ở cùng w của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/e3_paired.csv)

ΔFAD-CLAP lấy chênh lệch giữa hai khoảng cách đến phân bố bản sạch. C3 tính lại cả hai khoảng cách trên cùng lượt lấy lại bài. Giá trị âm là thuận lợi. Ô thiếu embedding ghi độ phủ và để trống ước lượng. [Hiệu FAD do C3 tính lại độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/frozen_ablation_fad_k4.csv)

#### Sai số theo loại lỗi và KL khi thêm từng đầu vào

Cả hai hệ trong mỗi phép so đều dùng w=0.5. Hiệu dương nghĩa là sai số thuộc tính hoặc KL tăng ở bản đầy đủ. Mỗi loại lỗi dùng các biến thể đơn đã khóa. CI95 riêng từng chỉ số lấy lại bài trong chính nhóm đó. KL dùng hợp FOCUS/vocal. Nếu chỉ một phần nhóm có điểm, ô ghi số bài/cặp đã dùng.

| Chỉ số | Bài / cặp đích | Thêm nhãn khi giữ stem [CI95] | Thêm stem khi giữ nhãn [CI95] |
|---|---:|---:|---:|
| dark | 8 / 8 | +0.0001459 [-0.0005072, +0.0007845] | -0.0000922 [-0.0005840, +0.0004193] |
| xband (sai số cosin) | 8 / 9 | +0.0004901 [+0.0000923, +0.0011721] | +0.0004553 [-0.0004495, +0.0015134] |
| comp | 5 / 7 | +0.0004904 [+0.0003544, +0.0006374] | -0.0002094 [-0.0011525, +0.0005719] |
| volume | 17 / 18 | +0.0003128 [-0.0001905, +0.0008032] | +0.0008780 [-0.0002862, +0.0022534] |
| KL thô | 28 / 140 | +0.0000063 [-0.0000115, +0.0000195] | +0.0000072 [-0.0000162, +0.0000325] |

C3 đã tính lại 10/10 hiệu và CI95 từ điểm gốc. Luật G1 dùng hệ tham chiếu S cho bốn sai số và KL. [Sai số trên các biến thể đơn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_type_errors.csv) · [KL ghép trên FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_paired.csv) · [Kiểm độc lập C1-150](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-attribute-ablations-k4-r1/frozen_ablation_attributes_k4.csv) · [Luật G1](../v33/G1_RULE.md)

#### Fidelity của bản phối ở cùng PQ

C3 tìm mọi giao điểm trên năm mức w của riêng từng hệ bỏ đầu vào và lấy fidelity cao nhất cho từng chỉ số. Hiệu điểm để trống nếu đường trung bình thiếu giao. CI95 dùng các lượt có giao. Số lượt cả hai hiệu cùng dương dùng toàn bộ lượt lấy lại bài.

| Panel | Bài / cặp | Đối chứng | PQ đích | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Có giao / tổng | Thiếu giao | Cùng dương / tổng |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| FOCUS/vocal | 28 / 140 | Bỏ nhãn, giữ stem | 7.53381 | -0.00042 [-0.01849, +0.00260] | +0.00608 [-0.00670, +0.03222] | 10000 / 10000 | 0 | 4405 / 10000 |
| FOCUS/vocal | 28 / 140 | Bỏ stem, giữ nhãn | 7.53381 | +0.02523 [+0.01511, +0.05184] | +0.10974 [+0.03850, +0.25929] | 9537 / 10000 | 463 | 9515 / 10000 |
| DEV_FIT32 | 32 / 224 | Bỏ nhãn, giữ stem | 7.56636 | +0.00032 [-0.00496, +0.00215] | +0.00795 [+0.00027, +0.02798] | 10000 / 10000 | 0 | 6204 / 10000 |
| DEV_FIT32 | 32 / 224 | Bỏ stem, giữ nhãn | 7.56636 | +0.01798 [+0.01086, +0.03182] | +0.04931 [+0.01535, +0.09594] | 9966 / 10000 | 34 | 9944 / 10000 |
| Bản phối có giọng | 17 / 119 | Bỏ nhãn, giữ stem | 7.16587 | -0.00022 [-0.01393, +0.00235] | +0.00922 [-0.00264, +0.05817] | 10000 / 10000 | 0 | 4684 / 10000 |
| Bản phối có giọng | 17 / 119 | Bỏ stem, giữ nhãn | 7.16587 | +0.02569 [+0.01682, +0.04774] | +0.06424 [+0.00749, +0.13831] | 9751 / 10000 | 249 | 9608 / 10000 |

[Hiệu theo nguồn và mọi nghiệm của đường trung bình do C3 giao](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/e3_paired.csv)

C3 đã tính lại từ điểm gốc bốn hiệu fidelity tại cùng PQ và hai hiệu PQ tại cùng w trên FOCUS. Cả sáu hiệu, CI95 và các số đếm đều khớp. [Kiểm độc lập C1-149](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv)

![Hiệu fidelity khi bỏ nhãn hoặc bỏ stem trên FOCUS](P1_ABLATIONS.png)

Ký hiệu là hiệu điểm và đường ngang là CI95. Với đối chứng cùng PQ, CI95 chỉ dùng các lượt có giao. Bảng phía trên ghi độ phủ của từng đối chứng.

### Khoảng cách phổ khi bỏ nhãn hoặc bỏ stem

Hiệu lấy LSD của H-C1 trừ LSD của đối chứng. Giá trị âm nghĩa là phổ của ứng viên gần bản sạch hơn. Trên mỗi lượt, C3 chọn nghiệm có LSD thấp nhất của từng đối chứng. CI95 chỉ dùng các lượt có giao.

| Panel | Nguồn / cặp | Đối chứng | ΔLSD, dB [CI95] | Lượt có giao | Thiếu giao | Lượt LSD thấp hơn |
|---|---:|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | Bỏ nhãn, giữ stem | +0.04156 [-0.00125, +0.15952] | 10000 / 10000 | 0 | 313 / 10000 |
| DEV_FIT32 | 32 / 224 | Bỏ stem, giữ nhãn | -0.40574 [-0.73365, -0.24848] | 9966 / 10000 | 34 | 9964 / 10000 |
| FOCUS/vocal | 28 / 140 | Bỏ nhãn, giữ stem | +0.04986 [-0.01220, +0.42087] | 10000 / 10000 | 0 | 733 / 10000 |
| FOCUS/vocal | 28 / 140 | Bỏ stem, giữ nhãn | -0.58431 [-1.23462, -0.34629] | 9537 / 10000 | 463 | 9516 / 10000 |
| Bản phối có giọng | 17 / 119 | Bỏ nhãn, giữ stem | +0.05000 [-0.01063, +0.36209] | 10000 / 10000 | 0 | 674 / 10000 |
| Bản phối có giọng | 17 / 119 | Bỏ stem, giữ nhãn | -0.56616 [-1.09920, -0.35705] | 9751 / 10000 | 249 | 9738 / 10000 |

[Hiệu ghép từ điểm gốc, độ phủ và các nghiệm trung bình](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2/matched_lsd_visqol.csv)

### Bao nhiêu lượt khớp được PQ của cả hai đối chứng?

C2 dùng cùng các bài trong mỗi lượt để tìm w khớp PQ của H-C1 trên lưới của từng đối chứng. Bốn cột cuối chia đủ 10000 lượt của từng panel theo hệ đạt đích. Hai cột w ghi mọi nghiệm trên đường PQ trung bình của panel.

| Panel (bài/cặp) | PQ đích | w bỏ nhãn | w bỏ stem | Cả hai | Chỉ bỏ nhãn | Chỉ bỏ stem | Thiếu cả hai |
|---|---:|---:|---:|---:|---:|---:|---:|
| FOCUS (28/140) | 7.53381 | 0.52448 | 0.39662 | 9537 | 463 | 0 | 0 |
| DEV_FIT32 (32/224) | 7.56636 | 0.52132 | 0.43067 | 9966 | 34 | 0 | 0 |
| Bản phối có giọng (17/119) | 7.16587 | 0.52385 | 0.40423 | 9751 | 249 | 0 | 0 |
| Xband đơn (8/9) | 7.99359 | 0.49824, 0.50045 | 0.28439, 0.58365 | 5946 | 177 | 3381 | 496 |

Trên xband đơn, một lượt có thể cho nhiều nghiệm rời nhau. CI95 của w nhỏ nhất và lớn nhất dùng các lượt có giao của riêng từng đối chứng.

| Đối chứng | Lượt có giao / tổng | Lượt có nhiều nghiệm rời | CI95 của w nhỏ nhất | CI95 của w lớn nhất |
|---|---:|---:|---:|---:|
| Bỏ nhãn | 6123/10000 | 4611 | [0.03292, 0.94856] | [0.37984, 0.98290] |
| Bỏ stem | 9327/10000 | 7875 | [0.02712, 0.65634] | [0.19498, 0.94128] |

[Độ phủ và các nghiệm PQ do C2 giao](../../outputs/lanes/c2/jobs/c2-v34-r2-pq-support32-r1/collected/round2-pq-support/pq_support.csv)

#### ViSQOL so với đối chứng mạnh hơn ở cùng PQ

Trong mỗi lượt lấy lại bài có giao chung, C2 chọn ViSQOL cao nhất trên các nghiệm của mỗi đối chứng, rồi lấy H-C1 trừ giá trị cao hơn giữa hai đối chứng. CI95 thăm dò dùng các lượt có giao chung. Số lượt H-C1 cao hơn cả hai dùng toàn bộ lượt lấy lại bài làm mẫu số.

| Panel (bài/cặp) | PQ đích | ΔViSQOL, MOS-LQO [CI95 có điều kiện] | Cùng có giao / tổng | Cao hơn cả hai / tổng |
|---|---:|---:|---:|---:|
| FOCUS (28/140) | 7.53381 | +0.00349 [+0.00134, +0.00604] | 9537/10000 | 9498/10000 |
| DEV_FIT32 (32/224) | 7.56636 | +0.00481 [+0.00295, +0.00696] | 9966/10000 | 9963/10000 |
| Bản phối có giọng (17/119) | 7.16587 | +0.00456 [+0.00206, +0.00757] | 9751/10000 | 9741/10000 |
| Xband đơn (8/9) | 7.99359 | +0.00088 [-0.03746, +0.01848] | 5946/10000 | 2736/10000 |

[Hiệu chung và CI95 do C2 tính trên cùng lượt bài](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/joint_visqol.csv)

### Nhãn lỗi thay đổi hệ số cổng trong decoder bao nhiêu?

Trong checkpoint H-C1, C2 so hệ số sigmoid g(t) với g(0) khi thay nhãn thật bằng vector 0. Cột cuối lấy độ chênh tuyệt đối so với hệ số hằng của bản bỏ nhãn được huấn luyện riêng. Đơn vị là điểm phần trăm của hệ số. C2 lấy trị tuyệt đối ở từng tầng và từng biến thể trước khi cân đều các tầng và các bài. CI95 lấy lại bài. Các biến thể mang cùng một nhãn đơn cho cùng giá trị g(t).

| Panel | Tầng | Bài/cặp | g(t) trừ g(0) [CI95] | Độ dịch tuyệt đối [CI95] | Chênh tuyệt đối so bản bỏ nhãn [CI95] |
|---|---|---:|---:|---:|---:|
| FOCUS | Trung bình năm tầng | 28/140 | +0.265 [+0.186, +0.332] | +0.787 [+0.742, +0.831] | +0.776 [+0.730, +0.822] |
| DEV_FIT32 | Trung bình năm tầng | 32/224 | +0.231 [+0.152, +0.303] | +0.871 [+0.838, +0.904] | +0.864 [+0.831, +0.897] |
| Bản phối có giọng | Trung bình năm tầng | 17/119 | +0.161 [+0.064, +0.242] | +0.827 [+0.787, +0.869] | +0.821 [+0.780, +0.863] |
| Dark | Trung bình năm tầng | 8/8 | +0.459 [+0.459, +0.459] | +1.013 [+1.013, +1.013] | +1.010 [+1.010, +1.010] |
| Xband | Trung bình năm tầng | 8/9 | +0.348 [+0.348, +0.348] | +0.880 [+0.880, +0.880] | +0.862 [+0.862, +0.862] |
| Comp | Trung bình năm tầng | 5/7 | +0.514 [+0.514, +0.514] | +0.636 [+0.636, +0.636] | +0.615 [+0.615, +0.615] |
| Volume | Trung bình năm tầng | 17/18 | +0.435 [+0.435, +0.435] | +0.558 [+0.558, +0.558] | +0.537 [+0.537, +0.537] |
| FOCUS | 1 | 28/140 | -0.001 [-0.129, +0.147] | +0.608 [+0.521, +0.700] | +0.623 [+0.543, +0.707] |
| FOCUS | 2 | 28/140 | +0.468 [+0.270, +0.646] | +0.895 [+0.839, +0.955] | +0.873 [+0.815, +0.934] |
| FOCUS | 3 | 28/140 | +0.366 [+0.216, +0.512] | +0.754 [+0.648, +0.861] | +0.724 [+0.613, +0.833] |
| FOCUS | 4 | 28/140 | +0.498 [+0.329, +0.672] | +0.875 [+0.775, +0.973] | +0.866 [+0.770, +0.962] |
| FOCUS | 5 | 28/140 | -0.009 [-0.189, +0.177] | +0.802 [+0.700, +0.901] | +0.796 [+0.692, +0.898] |

Ở w=0.5, hệ số nhân phần dư là w × g(t). Trên FOCUS, thay vector 0 bằng nhãn thật làm hệ số nhân dịch tuyệt đối trung bình 0.393 [0.371, 0.415] điểm phần trăm. Bảng này mô tả cơ chế trên DEV_FIT. Các hiệu âm thanh của hai ablation được đo ở các bảng ghép theo bài.

[Hệ số của từng tầng và CI95 do C2 giao](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-label-gates32-r1/collected/round2-gates/gate_response.csv)

### Đóng góp của stem và nhãn vào phục hồi giọng

Trên 17 bài/119 cặp, bản đầy đủ ở w=0.5 đạt PQ bản phối 7.16587. ΔR là số điểm phần trăm phục hồi thêm. Ở cùng PQ, CI95 dùng lượt có giao. Trên giao chung, mỗi bộ tách chọn khoảng cách nhỏ nhất trong cả hai đối chứng ngay trong từng lượt. Mỗi lượt thiếu giao đóng góp 0 lần thắng.

| Phép so | Đối chứng | HTDemucs ΔR [CI95] | SCNet-small ΔR [CI95] | Mel-Band RoFormer ΔR [CI95] | Có thể so / tổng | Cả ba khoảng cách giảm / tổng |
|---|---|---:|---:|---:|---:|---:|
| Cùng PQ | Bỏ stem, giữ nhãn | +5.15 [+2.81, +9.27] | +3.92 [+2.43, +6.73] | +4.75 [+3.02, +8.23] | 9751/10000 | 9738/10000 |
| Cùng w | Bỏ stem, giữ nhãn | +2.34 [+0.60, +5.20] | +1.13 [+0.33, +2.38] | +1.15 [+0.35, +2.51] | 10000/10000 | 9989/10000 |
| Cùng PQ | Bỏ nhãn, giữ stem | -0.11 [-0.99, +0.20] | +0.04 [-0.33, +0.34] | -0.09 [-1.66, +0.33] | 10000/10000 | 1972/10000 |
| Cùng w | Bỏ nhãn, giữ stem | +0.15 [-0.12, +0.42] | +0.18 [-0.05, +0.43] | +0.36 [+0.16, +0.62] | 10000/10000 | 8188/10000 |
| Cùng PQ | Mạnh hơn trong hai ablation | -0.11 [-0.73, +0.20] | +0.04 [-0.27, +0.33] | -0.09 [-1.15, +0.33] | 9751/10000 | 1968/10000 |

![Mức phục hồi thêm theo bộ tách khi thêm stem hoặc nhãn ở cùng PQ](P1_VOCAL_ABLATIONS.png)

[Các hiệu trước từng ablation](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_k4.csv) · [Hiệu trên giao chung](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_joint_k4.csv)

### Ghép PQ của đối chứng làm thay đổi hiệu bao nhiêu?

C2 giữ H-C1 ở w=0.5, PQ bản phối 7.16587 trên 17 bài có giọng/119 cặp. Hiệu lấy hệ đầy đủ trừ đối chứng đối với fidelity, hoặc phần giọng phục hồi thêm đối với stem. Trong từng lượt C2 lấy hiệu ở cùng PQ trừ hiệu ở cùng w rồi tính CI95 của phần thay đổi trên các lượt dùng được. Đây là chẩn đoán thăm dò.

| Đối chứng | Chỉ số | PQ đối chứng ở cùng w | w khớp PQ | Hiệu ở cùng w | Hiệu ở cùng PQ | Phần thay đổi [CI95] | Có giao / dùng được / tổng |
|---|---|---:|---:|---:|---:|---:|---:|
| Bỏ nhãn | Mel-SSIM | 7.17326 | 0.52385 | +0.00269 | -0.00022 | -0.00291 [-0.01663, -0.00050] | 10000/10000/10000 |
| Bỏ nhãn | Multi-Mel-SNR (dB) | 7.17326 | 0.52385 | +0.00508 | +0.00922 | +0.00414 [-0.00375, +0.05734] | 10000/10000/10000 |
| Bỏ nhãn | HTDemucs (điểm %) | 7.17326 | 0.52385 | +0.15 | -0.11 | -0.27 [-1.13, -0.05] | 10000/10000/10000 |
| Bỏ nhãn | SCNet-small (điểm %) | 7.17326 | 0.52385 | +0.18 | +0.04 | -0.14 [-0.46, +0.02] | 10000/10000/10000 |
| Bỏ nhãn | Mel-Band RoFormer (điểm %) | 7.17326 | 0.52385 | +0.36 | -0.09 | -0.45 [-1.95, -0.09] | 10000/10000/10000 |
| Bỏ stem | Mel-SSIM | 7.13271 | 0.40423 | +0.00411 | +0.02569 | +0.02157 [+0.01359, +0.04295] | 9751/9751/10000 |
| Bỏ stem | Multi-Mel-SNR (dB) | 7.13271 | 0.40423 | -0.03102 | +0.06424 | +0.09526 [+0.05194, +0.17029] | 9751/9751/10000 |
| Bỏ stem | HTDemucs (điểm %) | 7.13271 | 0.40423 | +2.34 | +5.15 | +2.82 [+1.67, +5.51] | 9751/9751/10000 |
| Bỏ stem | SCNet-small (điểm %) | 7.13271 | 0.40423 | +1.13 | +3.92 | +2.79 [+1.63, +5.43] | 9751/9751/10000 |
| Bỏ stem | Mel-Band RoFormer (điểm %) | 7.13271 | 0.40423 | +1.15 | +4.75 | +3.61 [+2.17, +6.92] | 9751/9751/10000 |

[Mười hiệu ghép trên cùng lượt lấy lại bài của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-pq-adjust17-r1/collected/vocal-pq-adjustment/paired_adjustments.csv)

### Bài nào cải thiện đồng thời ở giọng và bản phối?

C2 đếm số bài ở PQ bản phối 7.16587 trên 17 bài có giọng/119 cặp. Hai chỉ số bản phối là Mel-SSIM và Multi-Mel-SNR. Ba chỉ số giọng là khoảng cách stem của từng bộ tách. Mỗi bài dùng nghiệm của panel cho từng chỉ số. CI95 của tỷ lệ bài dùng lượt có giao sau khi lấy lại bài và tìm lại nghiệm.

| Phép so | Đối chứng | Hai fidelity tăng | Ba khoảng cách giảm | Đạt cả năm | Tỷ lệ đạt cả năm [CI95] | Lượt có thể so / tổng |
|---|---|---:|---:|---:|---:|---:|
| Cùng PQ | Bỏ stem | 14/17 | 16/17 | 14/17 | 82.4% [58.8%, 94.1%] | 9751/10000 |
| Cùng PQ | Bỏ nhãn | 7/17 | 6/17 | 3/17 | 17.6% [0.0%, 41.2%] | 10000/10000 |
| Cùng PQ | Cả hai đối chứng | 4/17 | 5/17 | 2/17 | 11.8% [0.0%, 41.2%] | 9751/10000 |
| Cùng w | Bỏ stem | 4/17 | 14/17 | 3/17 | 17.6% [0.0%, 35.3%] | 10000/10000 |
| Cùng w | Bỏ nhãn | 10/17 | 9/17 | 6/17 | 35.3% [11.8%, 58.8%] | 10000/10000 |
| Cùng w | Cả hai đối chứng | 4/17 | 8/17 | 2/17 | 11.8% [0.0%, 29.4%] | 10000/10000 |

[Số bài và CI95 của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources/source_counts.csv) · [Kết quả theo bài](../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources/paired_songs.csv) · [C3 kiểm ba tỷ lệ đạt cả năm chỉ số ở cùng PQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-mix-sources17-k4-r1/frozen_vocal_mix_source_counts_k4.csv)

### Raw KL khi thêm nhãn hoặc stem tại PQ của từng panel

C2 đo raw KL của H-C1 trừ hệ bỏ đầu vào tại cùng PQ bản phối. Giá trị âm và số bài có KL thấp hơn cho biết lợi ích theo chỉ số này. Ước lượng và CI95 có điều kiện trong bảng dùng đơn vị 10⁻⁶ raw KL. Phép kiểm G1 dùng đối chứng S trên FOCUS. Các hàng dưới đây mô tả hai ablation trên DEV_FIT.

| Panel (bài/cặp) | Đối chứng | PQ đích | w đối chứng | Δ raw KL, đơn vị 10⁻⁶ [CI95] | Bài có KL thấp hơn / tổng | Có giao / tổng |
|---|---|---:|---:|---:|---:|---:|
| DEV_FIT32 (32/224) | Bỏ nhãn | 7.56636 | 0.52132 | -12.58 [-55.20, +7.17] | 20/32 | 10000/10000 |
| FOCUS/vocal (28/140) | Bỏ nhãn | 7.53381 | 0.52448 | -18.74 [-84.61, +223.90] | 21/28 | 10000/10000 |
| Bản phối có giọng (17/119) | Bỏ nhãn | 7.16587 | 0.52385 | -13.09 [-78.70, +146.51] | 11/17 | 10000/10000 |
| DEV_FIT32 (32/224) | Bỏ stem | 7.56636 | 0.43067 | +36.87 [+14.75, +74.83] | 9/32 | 9966/10000 |
| FOCUS/vocal (28/140) | Bỏ stem | 7.53381 | 0.39662 | +82.97 [+39.24, +199.37] | 5/28 | 9537/10000 |
| Bản phối có giọng (17/119) | Bỏ stem | 7.16587 | 0.40423 | +62.19 [+31.49, +138.49] | 2/17 | 9751/10000 |

[Hiệu ghép theo panel của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/panel_quality.csv) · [Hiệu theo bài](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/paired_sources.csv)

#### Ghép PQ làm thay đổi hiệu LSD và raw KL bao nhiêu?

H-C1 giữ nguyên w đã khóa. Mỗi hiệu lấy H-C1 trừ đối chứng. C2 lấy hiệu ở cùng PQ trừ hiệu ở cùng w trong từng lượt lấy lại bài rồi tính CI95 trên các lượt có giao. Giá trị âm thuận lợi cho cả LSD và raw KL. Đây là so sánh thăm dò trên DEV_FIT.

| Panel (bài/cặp) | Đối chứng | Chỉ số | w đối chứng khớp PQ | Hiệu ở cùng w | Hiệu ở cùng PQ | Phần thay đổi [CI95 có điều kiện] | Có giao / tổng |
|---|---|---|---:|---:|---:|---:|---:|
| DEV_FIT32 (32/224) | Bỏ nhãn | Raw KL (10⁻⁶) | 0.52132 | +6.09 | -12.58 | -18.67 [-55.49, -5.75] | 10000/10000 |
| DEV_FIT32 (32/224) | Bỏ nhãn | LSD (dB) | 0.52132 | -0.01518 | +0.04156 | +0.05674 [+0.01850, +0.17410] | 10000/10000 |
| FOCUS/vocal (28/140) | Bỏ nhãn | Raw KL (10⁻⁶) | 0.52448 | +6.34 | -18.74 | -25.08 [-87.63, +221.84] | 10000/10000 |
| FOCUS/vocal (28/140) | Bỏ nhãn | LSD (dB) | 0.52448 | -0.01578 | +0.04986 | +0.06563 [+0.00830, +0.43911] | 10000/10000 |
| Bản phối có giọng (17/119) | Bỏ nhãn | Raw KL (10⁻⁶) | 0.52385 | +9.66 | -13.09 | -22.75 [-82.72, +148.08] | 10000/10000 |
| Bản phối có giọng (17/119) | Bỏ nhãn | LSD (dB) | 0.52385 | -0.01477 | +0.05000 | +0.06477 [+0.01089, +0.37843] | 10000/10000 |
| DEV_FIT32 (32/224) | Bỏ stem | Raw KL (10⁻⁶) | 0.43067 | -1.17 | +36.87 | +38.03 [+20.00, +77.40] | 9966/10000 |
| DEV_FIT32 (32/224) | Bỏ stem | LSD (dB) | 0.43067 | -0.03080 | -0.40574 | -0.37494 [-0.70120, -0.21839] | 9966/10000 |
| FOCUS/vocal (28/140) | Bỏ stem | Raw KL (10⁻⁶) | 0.39662 | +7.24 | +82.97 | +75.73 [+38.59, +191.82] | 9537/10000 |
| FOCUS/vocal (28/140) | Bỏ stem | LSD (dB) | 0.39662 | -0.02505 | -0.58431 | -0.55926 [-1.20783, -0.32324] | 9537/10000 |
| Bản phối có giọng (17/119) | Bỏ stem | Raw KL (10⁻⁶) | 0.40423 | +0.12 | +62.19 | +62.06 [+35.28, +145.55] | 9751/10000 |
| Bản phối có giọng (17/119) | Bỏ stem | LSD (dB) | 0.40423 | -0.02851 | -0.56616 | -0.53765 [-1.07554, -0.32853] | 9751/10000 |

[Các chênh lệch ghép trên cùng lượt nguồn](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/panel_quality.csv) · [Bốn hàng FOCUS do C3 tính lại độc lập ở C1-158](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/frozen_spectral_pq_adjust_k4.csv)

#### Ghép PQ làm thay đổi hiệu ViSQOL bao nhiêu?

H-C1 giữ w=0,50. C2 so hiệu ViSQOL bản phối khi hai hệ cùng w với hiệu khi đối chứng đạt PQ của H-C1. Trong từng lượt lấy lại bài có giao, C2 lấy hiệu ở cùng PQ trừ hiệu ở cùng w. CI95 của phần thay đổi lấy trên các chênh lệch ghép đó. Giá trị dương cho biết lợi thế ViSQOL của H-C1 tăng khi ghép PQ. Cột cuối đếm các bài có ViSQOL của H-C1 cao hơn đối chứng, lần lượt ở w chung và w khớp PQ trên đường trung bình của panel.

| Panel (bài/cặp) | Đối chứng | w đối chứng ở cùng PQ | Δ ở cùng w | Δ ở cùng PQ | Thay đổi, MOS-LQO [CI95 có điều kiện] | Có giao / tổng lượt | Bài tăng, cùng w → cùng PQ |
|---|---|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 (32/224) | Bỏ nhãn | 0.52132 | +0.00447 | +0.00481 | +0.00034 [-0.00091, +0.00201] | 10000/10000 | 25/32 → 28/32 |
| FOCUS/vocal (28/140) | Bỏ nhãn | 0.52448 | +0.00319 | +0.00349 | +0.00031 [-0.00234, +0.00384] | 10000/10000 | 19/28 → 22/28 |
| Bản phối có giọng (17/119) | Bỏ nhãn | 0.52385 | +0.00401 | +0.00456 | +0.00054 [-0.00111, +0.00285] | 10000/10000 | 13/17 → 15/17 |
| DEV_FIT32 (32/224) | Bỏ stem | 0.43067 | +0.01693 | +0.02759 | +0.01066 [+0.00504, +0.01941] | 9966/10000 | 28/32 → 27/32 |
| FOCUS/vocal (28/140) | Bỏ stem | 0.39662 | +0.02020 | +0.03635 | +0.01615 [+0.00711, +0.03668] | 9537/10000 | 25/28 → 25/28 |
| Bản phối có giọng (17/119) | Bỏ stem | 0.40423 | +0.02423 | +0.03987 | +0.01564 [+0.00813, +0.02806] | 9751/10000 | 16/17 → 17/17 |

[Phần thay đổi và CI95 thăm dò của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/panel_quality.csv) · [Hiệu ViSQOL theo bài](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/paired_sources.csv)

C3 đã tính lại hai thay đổi trên FOCUS, cùng CI95 và số lượt khớp PQ. Các thay đổi trên hai panel còn lại và số bài ở cột cuối là kết quả thăm dò của C2. [Hai thay đổi ViSQOL trên FOCUS do C3 tính lại ở C1-160](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/frozen_visqol_pq_adjust_k4.csv)

#### Đóng góp của xband vào raw KL và hiệu ở PQ riêng của xband

Ở PQ của FOCUS (28 bài/140 cặp), chín biến thể xband của tám bài và 131 biến thể còn lại của 27 bài dùng chung nghiệm đối chứng và trọng số ban đầu. Bảy bài góp vào cả hai phần. Ở PQ riêng của xband, C2 dựng lại đường đối chứng trên tám bài/chín cặp. Đơn vị là 10⁻⁶ raw KL. CI95 dùng lượt có giao.

| Phạm vi | Đối chứng | PQ đích | w đối chứng | Hiệu panel [CI95] | Đóng góp xband [CI95] | Đóng góp còn lại [CI95] | Còn lại trừ xband [CI95] | Có giao / tổng |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Toàn FOCUS | Bỏ nhãn | 7.53381 | 0.52448 | -18.74 [-84.61, +223.90] | -7.30 [-36.42, +71.84] | -11.44 [-50.53, +148.20] | -4.14 [-25.71, +70.46] | 10000/10000 |
| Riêng xband | Bỏ nhãn | 7.99359 | 0.49824 | +29.63 [-1379.38, +1019.99] | — | — | — | 6123/10000 |
| Toàn FOCUS | Bỏ stem | 7.53381 | 0.39662 | +82.97 [+39.24, +199.37] | +34.62 [+3.82, +94.01] | +48.35 [+17.68, +125.28] | +13.73 [-38.64, +79.63] | 9537/10000 |
| Riêng xband | Bỏ stem | 7.99359 | 0.28439 | +592.48 [-529.37, +1008.90] | — | — | — | 9327/10000 |

[Phân rã và hiệu ở hai đích PQ của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-kl-split-r1/collected/round2-quality/xband_quality.csv)

### Hiệu của stem và nhãn ở PQ riêng của dark, comp và volume

Mỗi nhóm chỉ gồm các biến thể đơn lỗi. C3 lấy trung bình trong bài rồi cân đều bài. Đích PQ của bản đầy đủ và đường đối chứng được ước lượng lại trong từng nhóm. Nếu có nhiều nghiệm, Mel-SSIM và Multi-Mel-SNR có thể đạt cực đại ở các w khác nhau. Các CI95 thăm dò dùng lượt có giao.

| Loại (bài/cặp) | PQ đích | Đối chứng | Chỉ số | w mạnh nhất của đối chứng | Hiệu [CI95] | Có giao / tổng |
|---|---:|---|---|---:|---:|---:|
| dark (8/8) | 7.92003 | Bỏ nhãn, giữ stem | Mel-SSIM | 0.84998 | -0.05176 [-0.06327, +0.00447] | 9928 / 10000 |
| dark (8/8) | 7.92003 | Bỏ nhãn, giữ stem | Multi-Mel-SNR, dB | 0.49801 | +0.04005 [-0.34055, +0.07945] | 9928 / 10000 |
| dark (8/8) | 7.92003 | Bỏ stem, giữ nhãn | Mel-SSIM | 0.84856 | -0.05253 [-0.06248, -0.00619] | 8784 / 10000 |
| dark (8/8) | 7.92003 | Bỏ stem, giữ nhãn | Multi-Mel-SNR, dB | 0.84856 | -0.22856 [-0.53556, +0.00748] | 8784 / 10000 |
| comp (5/7) | 7.98377 | Bỏ nhãn, giữ stem | Mel-SSIM | 0.53051 | -0.00136 [-0.09820, +0.00231] | 9832 / 10000 |
| comp (5/7) | 7.98377 | Bỏ nhãn, giữ stem | Multi-Mel-SNR, dB | 0.53051 | -0.02887 [-0.79417, +0.00661] | 9832 / 10000 |
| comp (5/7) | 7.98377 | Bỏ stem, giữ nhãn | Mel-SSIM | 0.57528 | -0.01050 [-0.09145, +0.00168] | 9579 / 10000 |
| comp (5/7) | 7.98377 | Bỏ stem, giữ nhãn | Multi-Mel-SNR, dB | 0.57528 | -0.01412 [-0.64613, +0.08918] | 9579 / 10000 |
| volume (17/18) | 7.76187 | Bỏ nhãn, giữ stem | Mel-SSIM | 0.58882 | -0.00489 [-0.02963, -0.00041] | 9996 / 10000 |
| volume (17/18) | 7.76187 | Bỏ nhãn, giữ stem | Multi-Mel-SNR, dB | 0.58882 | -0.07697 [-0.34033, +0.00934] | 9996 / 10000 |
| volume (17/18) | 7.76187 | Bỏ stem, giữ nhãn | Mel-SSIM | 0.50330 | +0.00325 [+0.00006, +0.01355] | 8413 / 10000 |
| volume (17/18) | 7.76187 | Bỏ stem, giữ nhãn | Multi-Mel-SNR, dB | 0.50330 | +0.02460 [-0.02531, +0.31473] | 8413 / 10000 |

[Hiệu, nghiệm và số lượt cùng tăng theo loại lỗi](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-r1/ablation_matched_types.csv) · [C3 kiểm độc lập cả 12 hiệu và nghiệm ở C1-154](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-k4-r1/frozen_ablation_types_k4.csv)

### Đóng góp của bài có giọng và bài nhạc cụ vào fidelity bản phối

Các hiệu đều dùng PQ của toàn FOCUS. C3 chọn nghiệm riêng cho từng chỉ số trên toàn panel, rồi dùng chính nghiệm đó trong cả hai nhóm. Đóng góp giữ trọng số của nhóm trong FOCUS. Trung bình trong nhóm chia đóng góp cho tỷ trọng bài của nhóm trên từng lượt. Hai đóng góp cộng lại cho hiệu toàn FOCUS đã được kiểm ở C1-149. Các CI95 dùng lượt có giao PQ. Trung bình trong nhóm còn cần lượt lấy lại có ít nhất một bài thuộc nhóm ấy.

| Đối chứng | Chỉ số | Nhóm (bài/cặp) | Đóng góp vào FOCUS [CI95] | Trung bình trong nhóm [CI95] | Có giao / tổng | Lượt cho trung bình nhóm |
|---|---|---|---:|---:|---:|---:|
| Bỏ nhãn, giữ stem | mel_ssim | Có giọng (17/119) | -0.00018 [-0.00958, +0.00150] | -0.00029 [-0.01647, +0.00249] | 10000 / 10000 | 10000 |
| Bỏ nhãn, giữ stem | mel_ssim | Nhạc cụ (11/21) | -0.00024 [-0.00882, +0.00125] | -0.00061 [-0.02115, +0.00294] | 10000 / 10000 | 10000 |
| Bỏ nhãn, giữ stem | mmsnr | Có giọng (17/119) | +0.00566 [-0.00149, +0.04081] | +0.00933 [-0.00252, +0.06680] | 10000 / 10000 | 10000 |
| Bỏ nhãn, giữ stem | mmsnr | Nhạc cụ (11/21) | +0.00042 [-0.02264, +0.01028] | +0.00107 [-0.05677, +0.02653] | 10000 / 10000 | 10000 |
| Bỏ stem, giữ nhãn | mel_ssim | Có giọng (17/119) | +0.01664 [+0.00893, +0.03339] | +0.02740 [+0.01690, +0.05380] | 9537 / 10000 | 9537 |
| Bỏ stem, giữ nhãn | mel_ssim | Nhạc cụ (11/21) | +0.00860 [+0.00323, +0.02169] | +0.02188 [+0.01066, +0.05021] | 9537 / 10000 | 9537 |
| Bỏ stem, giữ nhãn | mmsnr | Có giọng (17/119) | +0.04360 [+0.00570, +0.10176] | +0.07181 [+0.01006, +0.17053] | 9537 / 10000 | 9537 |
| Bỏ stem, giữ nhãn | mmsnr | Nhạc cụ (11/21) | +0.06615 [+0.01142, +0.18182] | +0.16837 [+0.03473, +0.43668] | 9537 / 10000 | 9537 |

FOCUS lấy cả bảy biến thể của bài có giọng và chỉ lấy các biến thể đơn đã chọn ở bài nhạc cụ. Hai nhóm vì vậy cũng khác cơ cấu lỗi. [Phân rã bản phối của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-vocal-strata-r1/ablation_vocal_strata.csv)

### Bao nhiêu bài cải thiện ở điểm vận hành của panel?

C2 áp w của bản đầy đủ và nghiệm đối chứng mạnh nhất của từng chỉ số trên toàn panel cho từng bài. Mỗi bài đóng góp một lần. Hai cột fidelity đếm bài có cả Mel-SSIM và Multi-Mel-SNR cùng tăng. Hai cột LSD đếm bài có phổ gần bản sạch hơn.

| Panel (bài/cặp) | Đối chứng | Cả hai fidelity tăng, cùng w | LSD giảm, cùng w | Cả hai fidelity tăng, cùng PQ panel | LSD giảm, cùng PQ panel |
|---|---|---:|---:|---:|---:|
| FOCUS/vocal (28/140) | Bỏ nhãn, giữ stem | 16 / 28 | 19 / 28 | 8 / 28 | 1 / 28 |
| DEV_FIT32 (32/224) | Bỏ nhãn, giữ stem | 17 / 32 | 21 / 32 | 17 / 32 | 1 / 32 |
| Bản phối có giọng (17/119) | Bỏ nhãn, giữ stem | 10 / 17 | 12 / 17 | 7 / 17 | 0 / 17 |
| FOCUS/vocal (28/140) | Bỏ stem, giữ nhãn | 12 / 28 | 20 / 28 | 22 / 28 | 28 / 28 |
| DEV_FIT32 (32/224) | Bỏ stem, giữ nhãn | 14 / 32 | 24 / 32 | 25 / 32 | 32 / 32 |
| Bản phối có giọng (17/119) | Bỏ stem, giữ nhãn | 4 / 17 | 12 / 17 | 14 / 17 | 17 / 17 |

[Kết quả theo bài trước hệ bỏ nhãn, giữ stem](../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-source-pairs-r1/collected/round2-source-pairs/paired_sources.csv) · [Kết quả theo bài trước hệ bỏ stem, giữ nhãn](../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-source-pairs-r1/collected/round2-source-pairs/paired_sources.csv)

C1-151 hoàn tất. C3 tính lại bốn số đếm ở cùng PQ trên FOCUS từ điểm gốc. Dấu của ba chỉ số khớp theo từng bài và đối chứng. [Kiểm độc lập C1-151](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-source-counts-k4-r1/frozen_ablation_source_counts.csv)

![Hiệu của từng bài FOCUS tại PQ của panel](P1_ABLATION_SOURCES.png)

Mỗi chấm là một bài ở nghiệm của panel gốc. Hai hình dùng chung thang đo. Góc trên bên phải chứa các bài có cả hai fidelity cao hơn đối chứng. Trong C1-149, mỗi lượt bootstrap dựng lại nghiệm và so sánh trung bình trên các bài được lấy lại.

#### Phần đóng góp của xband tại PQ toàn FOCUS

C2 tách 9 biến thể xband đơn (8 bài) khỏi 131 biến thể còn lại (27 bài). Có 7 bài góp vào cả hai phần. Xband chiếm 12.84% trọng số khi cân đều 28 bài. Mỗi chỉ số dùng cùng nghiệm PQ toàn panel và trọng số ban đầu cho cả hai phần. C2 tính CI95 của hiệu giữa hai đóng góp trên các lượt cùng có giao.

| Đối chứng | Chỉ số | PQ toàn FOCUS | Đóng góp xband [CI95] | Đóng góp còn lại [CI95] | Còn lại trừ xband [CI95] | Có giao / tổng |
|---|---|---:|---:|---:|---:|---:|
| Bỏ nhãn, giữ stem | mel_ssim | 7.53381 | -0.00017 [-0.00425, +0.00053] | -0.00026 [-0.01432, +0.00218] | -0.00009 [-0.00976, +0.00180] | 10000 / 10000 |
| Bỏ nhãn, giữ stem | mmsnr | 7.53381 | +0.00082 [-0.00202, +0.01314] | +0.00526 [-0.00961, +0.02142] | +0.00444 [-0.01482, +0.01685] | 10000 / 10000 |
| Bỏ stem, giữ nhãn | mel_ssim | 7.53381 | +0.00412 [+0.00123, +0.01049] | +0.02111 [+0.01158, +0.04360] | +0.01699 [+0.00708, +0.03758] | 9537 / 10000 |
| Bỏ stem, giữ nhãn | mmsnr | 7.53381 | +0.00601 [-0.01064, +0.02381] | +0.10373 [+0.03456, +0.25194] | +0.09771 [+0.02771, +0.24617] | 9537 / 10000 |

[Phân rã của C2 trước hệ bỏ nhãn, giữ stem](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_prompt.csv) · [Phân rã của C2 trước hệ bỏ stem, giữ nhãn](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-panel-r1/collected/round2-xband-panel/full_vs_no_vocal.csv)

#### Hai ablation tại PQ riêng của xband

C2 dựng lại đường PQ trên tám nguồn và chín biến thể xband đơn ở prompt-vocal w=0.5. Dấu gạch ở cột hiệu nghĩa là đường trung bình của đối chứng thiếu giao. CI95 chỉ dùng các lượt có giao. Mẫu số của số lượt cùng thắng gồm cả các lượt thiếu giao.

| Đối chứng | PQ đích xband | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Có giao / tổng | Cùng tăng / tổng |
|---|---:|---:|---:|---:|---:|
| Bỏ nhãn, giữ stem | 7.99359 | +0.00385 [-0.07418, +0.03758] | -0.00655 [-0.04051, +0.30884] | 6123/10000 | 1243/10000 |
| Bỏ stem, giữ nhãn | 7.99359 | -0.01273 [-0.06874, +0.09582] | +0.09620 [-0.02106, +0.49002] | 9327/10000 | 1346/10000 |

Khi nhiều w của đối chứng cùng đạt PQ xband, C2 báo sai số cosin của bản đầy đủ trừ cả giá trị nhỏ nhất lẫn lớn nhất trong các nghiệm. Các CI95 dùng các lượt có giao. Cột cuối đếm lượt tăng cả hai fidelity đồng thời có sai số cosin cao hơn ở mọi nghiệm đối chứng.

| Đối chứng | Hiệu trước sai số nhỏ nhất [CI95] | Hiệu trước sai số lớn nhất [CI95] | Sai số cao hơn mọi nghiệm / tổng | Cả hai fidelity tăng và sai số cao hơn / tổng |
|---|---:|---:|---:|---:|
| Bỏ nhãn, giữ stem | +0.00052 [-0.00471, +0.01445] | +0.00048 [-0.00530, +0.00166] | 4002/10000 | 1105/10000 |
| Bỏ stem, giữ nhãn | +0.00408 [-0.00207, +0.01283] | -0.00077 [-0.00559, +0.00259] | 1957/10000 | 1216/10000 |

[So với Bỏ nhãn, giữ stem trên tám nguồn](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/full_vs_no_prompt.csv) · [So với Bỏ stem, giữ nhãn trên tám nguồn](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-xband-r1/collected/round2-xband/full_vs_no_vocal.csv)

## Đường biên và các điểm vận hành

| E3 w=0,25 trừ blend | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Lượt có giao / tổng |
|---|---:|---|---|---:|
| DEV_FIT32 | 32 / 224 | +0.03849 [+0.02957, +0.04832] | +0.24981 [+0.09602, +0.45670] | 9307 / 10000 |
| FOCUS/vocal | 28 / 140 | +0.03422 [-0.00446, +0.04403] | +0.26265 [-0.03767, +0.53758] | 8422 / 10000 |

[Hiệu ghép và miền PQ của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_paired.csv) · [Phép tính lại từ PQ và fidelity gốc ở w=0,25](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend16-w025-k4-r1/e3_blend_k4.csv)

![PQ, fidelity và các hiệu E3 trừ blend trên các nguồn đủ lưới](P1_PARETO.png)

Trên DEV_FIT32, đường đứt nối các mức w đã đo của H-C1 và ngôi sao đánh dấu w=0.5 đã khóa. [Tọa độ, độ phủ và CI95 của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/arm_summary.csv)


### Số lượt thắng đồng thời trước blend và DFT0 trên FOCUS/vocal

C3 so Mel-SSIM và Multi-Mel-SNR với nghiệm blend mạnh nhất của từng metric ở cùng PQ và với DFT0 cố định. Cả bốn hiệu phải dương trên cùng lượt nguồn. Mỗi lượt thiếu giao PQ vẫn nằm trong mẫu số và đóng góp 0 lượt thắng. C2 còn xét các biên chất lượng khi chọn điểm phát triển.

| Hệ và w | Nguồn / cặp | PQ đích | Có giao | Thiếu giao | Thắng blend | Thắng DFT0 | Thắng cả bốn / tổng |
|---|---:|---:|---:|---:|---:|---:|---:|
| E3 w=0.25 | 28 / 140 | 7.57027 | 8422 | 1578 | 8034 | 10000 | 8034/10000 (80.34%) |
| E3 w=0.5 | 28 / 140 | 7.53410 | 9565 | 435 | 9191 | 10000 | 9191/10000 (91.91%) |
| E3 w=0.75 | 28 / 140 | 7.49720 | 9771 | 229 | 7372 | 10000 | 7372/10000 (73.72%) |
| E3 w=1 | 28 / 140 | 7.44071 | 9997 | 3 | 3633 | 10000 | 3633/10000 (36.33%) |
| H-C1 prompt-vocal w=0.25 | 28 / 140 | 7.57044 | 8955 | 1045 | 8447 | 10000 | 8447/10000 (84.47%) |
| H-C1 prompt-vocal w=0.5 | 28 / 140 | 7.53381 | 9768 | 232 | 9363 | 10000 | 9363/10000 (93.63%) |
| H-C1 prompt-vocal w=0.75 | 28 / 140 | 7.48563 | 9942 | 58 | 6646 | 10000 | 6646/10000 (66.46%) |
| H-C1 prompt-vocal w=1 | 28 / 140 | 7.41664 | 10000 | 0 | 2908 | 10000 | 2908/10000 (29.08%) |

![Số lượt thắng và số lượt thiếu giao ở từng mức w](P1_FOCUS_JOINT.png)

Các hiệu dưới đây dùng 28 nguồn/140 cặp. CI95 trước blend dùng các lượt có giao. CI95 trước DFT0 dùng đủ 10.000 lượt.

| Hệ và w | Fidelity | Hiệu trước blend [CI95 có điều kiện] | Hiệu trước DFT0 [CI95] |
|---|---|---:|---:|
| E3 w=0.25 | Mel-SSIM | +0.03422 [-0.00446, +0.04403] | +0.03796 [+0.03013, +0.04562] |
| E3 w=0.25 | Multi-Mel-SNR (dB) | +0.26265 [-0.03767, +0.53758] | +1.22691 [+1.04095, +1.41909] |
| E3 w=0.5 | Mel-SSIM | +0.06726 [+0.04133, +0.08621] | +0.08880 [+0.07338, +0.10440] |
| E3 w=0.5 | Multi-Mel-SNR (dB) | +0.25037 [-0.02125, +0.59364] | +1.47967 [+1.22720, +1.76054] |
| E3 w=0.75 | Mel-SSIM | +0.07944 [+0.04948, +0.10711] | +0.12040 [+0.10059, +0.14030] |
| E3 w=0.75 | Multi-Mel-SNR (dB) | +0.10244 [-0.20765, +0.48748] | +1.51705 [+1.21412, +1.84935] |
| E3 w=1 | Mel-SSIM | +0.06640 [+0.03512, +0.09492] | +0.13564 [+0.11414, +0.15728] |
| E3 w=1 | Multi-Mel-SNR (dB) | -0.09874 [-0.50042, +0.33533] | +1.47409 [+1.12014, +1.85114] |
| H-C1 prompt-vocal w=0.25 | Mel-SSIM | +0.03398 [-0.01196, +0.04370] | +0.03764 [+0.02994, +0.04521] |
| H-C1 prompt-vocal w=0.25 | Multi-Mel-SNR (dB) | +0.27405 [-0.07235, +0.56606] | +1.23684 [+1.04943, +1.42642] |
| H-C1 prompt-vocal w=0.5 | Mel-SSIM | +0.07014 [+0.03734, +0.08959] | +0.09183 [+0.07604, +0.10758] |
| H-C1 prompt-vocal w=0.5 | Multi-Mel-SNR (dB) | +0.26838 [-0.02743, +0.62657] | +1.49943 [+1.23288, +1.79311] |
| H-C1 prompt-vocal w=0.75 | Mel-SSIM | +0.07766 [+0.04328, +0.10500] | +0.12461 [+0.10471, +0.14472] |
| H-C1 prompt-vocal w=0.75 | Multi-Mel-SNR (dB) | +0.05809 [-0.26403, +0.43513] | +1.51718 [+1.18718, +1.86904] |
| H-C1 prompt-vocal w=1 | Mel-SSIM | +0.05866 [+0.02889, +0.08628] | +0.13877 [+0.11759, +0.16023] |
| H-C1 prompt-vocal w=1 | Multi-Mel-SNR (dB) | -0.16973 [-0.61187, +0.40236] | +1.43593 [+1.05191, +1.84325] |

### E3 ở w=0,25 trên ba panel

C3 chấm fidelity của toàn bản phối trong cả ba hàng. DEV_FIT32 bao gồm các nguồn ở hai panel còn lại. FOCUS/vocal là quần thể đã khóa để C2 xét điểm H-C1. Các CI95 trước blend dùng những lượt có giao PQ trong từng panel.

| Panel | Nguồn / cặp | Có giao | Thiếu giao | Thắng DFT0 | Thắng cả bốn / tổng | ΔMel-SSIM trước blend [CI95] | ΔMulti-Mel-SNR trước blend, dB [CI95] |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 9307 | 693 | 10000 | 9295/10000 | +0.03849 [+0.02957, +0.04832] | +0.24981 [+0.09602, +0.45670] |
| FOCUS/vocal | 28 / 140 | 8422 | 1578 | 10000 | 8034/10000 | +0.03422 [-0.00446, +0.04403] | +0.26265 [-0.03767, +0.53758] |
| Bản phối có giọng | 17 / 119 | 9282 | 718 | 10000 | 8814/10000 | +0.03696 [+0.01562, +0.04672] | +0.23319 [-0.03597, +0.52512] |

[Hai panel C3 bổ sung trên DEV_FIT32 và bản phối có giọng](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv)

#### Các biên chất lượng trên dữ liệu phát triển

C2 xét ước lượng điểm khi chọn mức w. Mỗi mức có tám điều kiện gồm PQ, ViSQOL, KL, FAD-CLAP và sai số trên bốn loại lỗi đơn. C1 dùng E0 để quyết định việc mở cổng. Verdict G1 cần điểm DEV_GATE.

| Hệ và w | Đã đo / 8 | Điểm trong biên / đã đo | Điểm ngoài biên | Còn thiếu |
|---|---:|---:|---|---|
| E3 w=0.25 | 8/8 | 8/8 | — | — |
| E3 w=0.5 | 8/8 | 6/8 | KL, xband | — |
| E3 w=0.75 | 8/8 | 6/8 | KL, xband | — |
| E3 w=1 | 8/8 | 6/8 | KL, xband | — |

Các dòng dưới có ước lượng điểm ngoài biên hoặc CI95 chạm hay vượt biên. PQ dùng hiệu so với DFT0, các chỉ số còn lại dùng hiệu so với S. C3 lấy lại cùng 28 nguồn FOCUS cho mọi chỉ số. Với mỗi thuộc tính, CI95 dùng các lượt có ít nhất một nguồn mang lỗi đơn tương ứng.

| Hệ và w | Chỉ số | Nguồn / cặp | Hiệu [CI95] | Phía trong biên | Lượt dùng cho CI95 |
|---|---|---:|---:|---:|---:|
| E3 w=0.25 | xband | 8 / 9 | +0.004317 [+0.000445, +0.012647] | < +0.005076 | 9998/10000 |
| E3 w=0.5 | PQ | 28 / 140 | +0.051559 [-0.086212, +0.178741] | > -0.050000 | 10000/10000 |
| E3 w=0.5 | KL | 28 / 140 | +0.000312 [+0.000217, +0.000413] | < +0.000274 | 10000/10000 |
| E3 w=0.5 | dark | 8 / 8 | -0.000662 [-0.004497, +0.002296] | < +0.001759 | 10000/10000 |
| E3 w=0.5 | xband | 8 / 9 | +0.007769 [+0.001449, +0.020300] | < +0.005076 | 9998/10000 |
| E3 w=0.75 | PQ | 28 / 140 | +0.014655 [-0.148736, +0.169125] | > -0.050000 | 10000/10000 |
| E3 w=0.75 | KL | 28 / 140 | +0.000595 [+0.000433, +0.000775] | < +0.000274 | 10000/10000 |
| E3 w=0.75 | dark | 8 / 8 | +0.000322 [-0.003591, +0.003799] | < +0.001759 | 10000/10000 |
| E3 w=0.75 | xband | 8 / 9 | +0.010884 [+0.002747, +0.025081] | < +0.005076 | 9998/10000 |
| E3 w=0.75 | comp | 5 / 7 | -0.004098 [-0.011001, +0.003132] | < +0.002607 | 9952/10000 |
| E3 w=1 | PQ | 28 / 140 | -0.041833 [-0.215416, +0.126137] | > -0.050000 | 10000/10000 |
| E3 w=1 | KL | 28 / 140 | +0.000825 [+0.000610, +0.001058] | < +0.000274 | 10000/10000 |
| E3 w=1 | FAD-CLAP | 28 / 140 | +0.002273 [-0.030045, +0.035901] | < +0.020000 | 10000/10000 |
| E3 w=1 | xband | 8 / 9 | +0.014416 [+0.004176, +0.031061] | < +0.005076 | 9998/10000 |
| E3 w=1 | comp | 5 / 7 | -0.004717 [-0.013803, +0.005339] | < +0.002607 | 9952/10000 |

[FAD-CLAP ghép E3 với S trên cùng 28 nguồn và 140 cặp](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

| Hệ và w | Đã đo / 8 | Điểm trong biên / đã đo | Điểm ngoài biên | Còn thiếu |
|---|---:|---:|---|---|
| H-C1 prompt-vocal w=0.25 | 8/8 | 7/8 | xband | — |
| H-C1 prompt-vocal w=0.5 | 8/8 | 6/8 | KL, xband | — |
| H-C1 prompt-vocal w=0.75 | 8/8 | 6/8 | KL, xband | — |
| H-C1 prompt-vocal w=1 | 8/8 | 5/8 | PQ, KL, xband | — |

Các dòng dưới có ước lượng điểm ngoài biên hoặc CI95 chạm hay vượt biên. PQ dùng hiệu so với DFT0, các chỉ số còn lại dùng hiệu so với S. C3 lấy lại cùng 28 nguồn FOCUS cho mọi chỉ số. Với mỗi thuộc tính, CI95 dùng các lượt có ít nhất một nguồn mang lỗi đơn tương ứng.

| Hệ và w | Chỉ số | Nguồn / cặp | Hiệu [CI95] | Phía trong biên | Lượt dùng cho CI95 |
|---|---|---:|---:|---:|---:|
| H-C1 prompt-vocal w=0.25 | dark | 8 / 8 | +0.000682 [-0.000452, +0.002345] | < +0.001759 | 10000/10000 |
| H-C1 prompt-vocal w=0.25 | xband | 8 / 9 | +0.005292 [+0.000483, +0.015317] | < +0.005076 | 9998/10000 |
| H-C1 prompt-vocal w=0.5 | PQ | 28 / 140 | +0.051267 [-0.082261, +0.173393] | > -0.050000 | 10000/10000 |
| H-C1 prompt-vocal w=0.5 | KL | 28 / 140 | +0.000278 [+0.000184, +0.000382] | < +0.000274 | 10000/10000 |
| H-C1 prompt-vocal w=0.5 | xband | 8 / 9 | +0.009662 [+0.001560, +0.025574] | < +0.005076 | 9998/10000 |
| H-C1 prompt-vocal w=0.75 | PQ | 28 / 140 | +0.003091 [-0.159474, +0.156532] | > -0.050000 | 10000/10000 |
| H-C1 prompt-vocal w=0.75 | KL | 28 / 140 | +0.000534 [+0.000371, +0.000723] | < +0.000274 | 10000/10000 |
| H-C1 prompt-vocal w=0.75 | dark | 8 / 8 | +0.000123 [-0.001722, +0.002145] | < +0.001759 | 10000/10000 |
| H-C1 prompt-vocal w=0.75 | xband | 8 / 9 | +0.013089 [+0.002823, +0.031475] | < +0.005076 | 9998/10000 |
| H-C1 prompt-vocal w=1 | PQ | 28 / 140 | -0.065907 [-0.239572, +0.100862] | > -0.050000 | 10000/10000 |
| H-C1 prompt-vocal w=1 | KL | 28 / 140 | +0.000778 [+0.000563, +0.001020] | < +0.000274 | 10000/10000 |
| H-C1 prompt-vocal w=1 | FAD-CLAP | 28 / 140 | +0.014794 [-0.016110, +0.046905] | < +0.020000 | 10000/10000 |
| H-C1 prompt-vocal w=1 | dark | 8 / 8 | +0.000705 [-0.000753, +0.002751] | < +0.001759 | 10000/10000 |
| H-C1 prompt-vocal w=1 | xband | 8 / 9 | +0.016242 [+0.004156, +0.036469] | < +0.005076 | 9998/10000 |
| H-C1 prompt-vocal w=1 | volume | 17 / 18 | +0.003282 [-0.003288, +0.010139] | < +0.009284 | 10000/10000 |

[Điểm và CI95, E3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_points.csv) · [Nghiệm PQ, E3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_crossings.csv) · [Biên chất lượng và độ phủ, E3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_guards.csv) · [Điểm và CI95, H-C1 prompt-vocal](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/operating_points.csv) · [Nghiệm PQ, H-C1 prompt-vocal](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/operating_crossings.csv) · [Biên chất lượng và độ phủ, H-C1 prompt-vocal](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/operating_guards.csv)

### Bản phối và stem giọng trên cùng lượt nguồn

E3 w=0,25 trên 17 nguồn có giọng/119 cặp. Bản phối đạt khi cả hai fidelity vượt cả blend cùng PQ và DFT0. Giọng đạt khi stem E3 gần stem tách từ bản sạch hơn blend theo cả ba bộ tách.

| Trên 10.000 lượt | Giọng đạt | Giọng chưa đạt |
|---|---:|---:|
| Bản phối đạt | 8812 | 2 |
| Bản phối chưa đạt | 430 | 756 |

Cả hai phép đo cùng có giao PQ ở 9282 lượt và cùng thiếu giao ở 718 lượt. [Kiểm độc lập từ các điểm gốc](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv)

### Lượt khớp PQ và lượt E3 thắng blend trên toàn bộ mẫu lặp

Mỗi lượt lấy lại nguồn chỉ thành công khi blend đạt PQ của E3 và E3 cao hơn blend ở cả Mel-SSIM lẫn Multi-Mel-SNR. Lượt thiếu giao đóng góp 0 vào số thành công trên tổng số lượt. Cột cuối mô tả các lượt có giao. C2 xếp điểm H-C1 bằng phép so bổ sung với DFT0 trên chính các lượt đó.

| Panel | w E3 | Nguồn / cặp | PQ đích | Có giao / tổng | Thiếu giao | Thắng / tổng | Thắng / có giao |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7.63582 | 7568/10000 (75.68%) | 2432 | 3/10000 (0.03%) | 3/7568 (0.04%) |
| DEV_FIT32 | 0.25 | 32 / 224 | 7.61925 | 9307/10000 (93.07%) | 693 | 9295/10000 (92.95%) | 9295/9307 (99.87%) |
| DEV_FIT32 | 0.5 | 32 / 224 | 7.57038 | 9919/10000 (99.19%) | 81 | 9889/10000 (98.89%) | 9889/9919 (99.70%) |
| DEV_FIT32 | 0.75 | 32 / 224 | 7.52290 | 9962/10000 (99.62%) | 38 | 9215/10000 (92.15%) | 9215/9962 (92.50%) |
| DEV_FIT32 | 1 | 32 / 224 | 7.46811 | 9998/10000 (99.98%) | 2 | 5650/10000 (56.50%) | 5650/9998 (56.51%) |
| FOCUS/vocal | 0 | 28 / 140 | 7.58095 | 7222/10000 (72.22%) | 2778 | 7/10000 (0.07%) | 7/7222 (0.10%) |
| FOCUS/vocal | 0.25 | 28 / 140 | 7.57027 | 8422/10000 (84.22%) | 1578 | 8034/10000 (80.34%) | 8034/8422 (95.39%) |
| FOCUS/vocal | 0.5 | 28 / 140 | 7.53410 | 9565/10000 (95.65%) | 435 | 9191/10000 (91.91%) | 9191/9565 (96.09%) |
| FOCUS/vocal | 0.75 | 28 / 140 | 7.49720 | 9771/10000 (97.71%) | 229 | 7372/10000 (73.72%) | 7372/9771 (75.45%) |
| FOCUS/vocal | 1 | 28 / 140 | 7.44071 | 9997/10000 (99.97%) | 3 | 3633/10000 (36.33%) | 3633/9997 (36.34%) |

[Số đếm ghép theo nguồn và CI95 cho hai fidelity](../../outputs/lanes/c2/v34_blend16_support_partition.csv) · [Số đếm trực tiếp trên FOCUS và DEV_FIT32 ở w=0,25](../v33/G1_RULE.md#cận-số-lượt-e3-vượt-cả-blend-và-dft0)

### Power E0 của điểm vận hành trước DEV_GATE

Cấu hình `IAD_SONIC_w0250`. Mô hình dùng phân bố nguồn FOCUS/vocal của DEV_FIT, hiệu thiết kế +0,03 Mel-SSIM và +0,5 dB trước mỗi đối chứng, ΔPQ=0 và các guard trung tính. CI95 dưới đây biểu diễn sai số Monte Carlo khi mô phỏng toàn luật G1.

| n mô phỏng | Nguồn FIT | Lượt mô phỏng | Lượt không xác định | Power GO [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|
| 64 | 28 | 10000 | 0 | 1.56% [1.34%, 1.82%] |
| 90 | 28 | 10000 | 0 | 4.08% [3.71%, 4.49%] |
| 128 | 28 | 10000 | 0 | 12.81% [12.17%, 13.48%] |
| 192 | 28 | 10000 | 0 | 29.48% [28.59%, 30.38%] |
| 256 | 28 | 10000 | 0 | 48.05% [47.07%, 49.03%] |

Cả năm cỡ mẫu đều dưới mục tiêu 80% theo mô hình FIT.

[Mô phỏng của C3 trên từng cỡ mẫu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv) · [Luật chọn n](../v33/G1_RULE.md)

### Power toàn luật của prompt-vocal ở điểm đã khóa

Cấu hình `IAD_PLABELS_VSTEM_SONIC_w0500`. Mô hình dùng phân bố nguồn FOCUS/vocal của DEV_FIT, hiệu thiết kế +0,03 Mel-SSIM và +0,5 dB trước mỗi đối chứng, ΔPQ=0 và các guard trung tính. CI95 dưới đây biểu diễn sai số Monte Carlo khi mô phỏng toàn luật G1.

C3 lấy lại 28 nguồn/140 cặp. Các cột đếm dùng cùng 10000 lượt ở mỗi cỡ mẫu. Toàn luật bổ sung ViSQOL và FAD-CLAP vào mười kiểm.

| n mô phỏng | Qua bốn kiểm fidelity | Qua mười kiểm | Qua toàn luật | Lượt không xác định | Power GO [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|---:|
| 64 | 8396 | 56 | 9 | 0 | 0.09% [0.05%, 0.17%] |
| 90 | 9154 | 162 | 47 | 0 | 0.47% [0.35%, 0.62%] |
| 128 | 9642 | 830 | 277 | 0 | 2.77% [2.47%, 3.11%] |
| 192 | 9923 | 1982 | 1055 | 0 | 10.55% [9.96%, 11.17%] |
| 256 | 9991 | 3404 | 2291 | 0 | 22.91% [22.10%, 23.74%] |

Cả năm cỡ mẫu đều dưới mục tiêu 80% theo mô hình FIT.

[Mô phỏng của C3 trên từng cỡ mẫu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv) · [Luật chọn n](../v33/G1_RULE.md) · [Năm cỡ mẫu do C3 tính lại độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv)

### Độ nhạy khi tăng từ 11 lên 16 mức blend

Tại w=0,25, hai lưới dùng cùng PQ đích, nguồn và lượt lấy mẫu. Hai cột cuối lấy hiệu điểm E3 trừ blend trên lưới 16 trừ hiệu điểm trên lưới 11. Bảng báo độ thay đổi của ước lượng điểm. CI95 của từng lưới dùng các lượt có giao của chính lưới đó.

| Panel | Nguồn / cặp | Lượt có giao 11 → 16 | Lượt tăng thêm | Thay đổi ΔMel-SSIM | Thay đổi ΔMulti-Mel-SNR, dB |
|---|---:|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 9123 → 9307 / 10000 | +184 | -0.000367 | -0.02543 |
| FOCUS/vocal | 28 / 140 | 8241 → 8422 / 10000 | +181 | -0.000005 | -0.00149 |

[Hiệu và CI95 trên lưới 11](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv)

## DEV_FIT32

| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] | ViSQOL [CI95] |
|---|---:|---:|---:|---:|---:|
| C | 32 | 7.864 [7.683, 8.010] | 1.000 [1.000, 1.000] | 183.794 [180.727, 186.662] | 4.732 [4.732, 4.732] |
| IAD thực dụng w=0 | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | 3.822 [3.745, 3.897] |
| IAD thực dụng w=0.25 | 32 | 7.619 [7.375, 7.826] | 0.679 [0.658, 0.700] | 5.950 [5.328, 6.541] | 3.904 [3.828, 3.977] |
| IAD thực dụng w=0.5 | 32 | 7.570 [7.327, 7.784] | 0.733 [0.714, 0.751] | 6.141 [5.536, 6.726] | 3.954 [3.874, 4.028] |
| IAD thực dụng w=0.75 | 32 | 7.523 [7.277, 7.746] | 0.763 [0.744, 0.780] | 6.113 [5.510, 6.699] | 3.959 [3.877, 4.035] |
| IAD thực dụng w=1 | 32 | 7.468 [7.215, 7.700] | 0.775 [0.756, 0.792] | 6.004 [5.390, 6.601] | 3.936 [3.851, 4.015] |
| H-C1 w=0 | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | 3.822 [3.745, 3.897] |
| H-C1 w=0.25 | 32 | 7.620 [7.376, 7.827] | 0.678 [0.657, 0.698] | 5.972 [5.343, 6.569] | 3.897 [3.820, 3.970] |
| H-C1 w=0.5 | 32 | 7.566 [7.324, 7.778] | 0.734 [0.715, 0.752] | 6.166 [5.552, 6.760] | 3.943 [3.861, 4.018] |
| H-C1 w=0.75 | 32 | 7.504 [7.260, 7.725] | 0.764 [0.746, 0.781] | 6.112 [5.503, 6.709] | 3.938 [3.854, 4.017] |
| H-C1 w=1 | 32 | 7.434 [7.181, 7.665] | 0.775 [0.757, 0.791] | 5.966 [5.352, 6.567] | 3.898 [3.810, 3.980] |
| S | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | 3.822 [3.745, 3.897] |
| Blend α=0.05 | 32 | 7.632 [7.393, 7.834] | 0.634 [0.612, 0.658] | 5.584 [4.937, 6.215] | 3.821 [3.745, 3.895] |
| Blend α=0.1 | 32 | 7.616 [7.381, 7.818] | 0.642 [0.619, 0.665] | 5.727 [5.077, 6.373] | 3.826 [3.751, 3.899] |
| Blend α=0.15 | 32 | 7.595 [7.361, 7.797] | 0.650 [0.628, 0.673] | 5.819 [5.173, 6.469] | 3.835 [3.760, 3.909] |
| Blend α=0.2 | 32 | 7.572 [7.338, 7.776] | 0.659 [0.636, 0.681] | 5.881 [5.247, 6.529] | 3.844 [3.769, 3.918] |
| Blend α=0.25 | 32 | 7.548 [7.317, 7.755] | 0.667 [0.645, 0.689] | 5.924 [5.298, 6.565] | 3.853 [3.776, 3.927] |
| Blend α=0.3 | 32 | 7.525 [7.294, 7.732] | 0.676 [0.654, 0.697] | 5.953 [5.331, 6.590] | 3.860 [3.782, 3.935] |
| Blend α=0.35 | 32 | 7.502 [7.273, 7.712] | 0.685 [0.663, 0.705] | 5.971 [5.353, 6.602] | 3.867 [3.786, 3.943] |
| Blend α=0.4 | 32 | 7.478 [7.250, 7.692] | 0.693 [0.672, 0.713] | 5.980 [5.359, 6.616] | 3.872 [3.790, 3.950] |
| Blend α=0.45 | 32 | 7.454 [7.224, 7.670] | 0.702 [0.681, 0.721] | 5.981 [5.352, 6.616] | 3.877 [3.792, 3.957] |
| Blend α=0.5 | 32 | 7.431 [7.200, 7.649] | 0.710 [0.690, 0.729] | 5.975 [5.342, 6.617] | 3.880 [3.793, 3.962] |
| Blend α=0.6 | 32 | 7.381 [7.145, 7.605] | 0.726 [0.706, 0.744] | 5.943 [5.294, 6.611] | 3.880 [3.787, 3.968] |
| Blend α=0.7 | 32 | 7.326 [7.082, 7.558] | 0.739 [0.720, 0.757] | 5.886 [5.205, 6.584] | 3.870 [3.771, 3.961] |
| Blend α=0.8 | 32 | 7.260 [7.006, 7.500] | 0.750 [0.731, 0.767] | 5.790 [5.062, 6.549] | 3.846 [3.741, 3.944] |
| Blend α=0.9 | 32 | 7.181 [6.916, 7.431] | 0.757 [0.739, 0.774] | 5.642 [4.818, 6.536] | 3.808 [3.697, 3.913] |
| X | 32 | 7.049 [6.784, 7.299] | 0.784 [0.765, 0.802] | 9.271 [7.722, 10.863] | 3.669 [3.537, 3.793] |
| Cv(X) | 32 | 6.970 [6.674, 7.248] | 0.567 [0.544, 0.591] | 3.131 [2.573, 3.696] | 3.272 [3.141, 3.395] |
| M1 | 32 | 7.607 [7.397, 7.791] | 0.749 [0.725, 0.773] | 9.420 [7.926, 10.960] | 3.897 [3.806, 3.984] |
| POST | 32 | 7.657 [7.410, 7.863] | 0.609 [0.586, 0.633] | 5.218 [4.586, 5.836] | 3.671 [3.577, 3.763] |
| DFT0 thực dụng | 32 | 7.535 [7.289, 7.734] | 0.636 [0.618, 0.656] | 4.846 [4.271, 5.380] | 3.700 [3.610, 3.791] |
| IAD-S w=0 | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | 3.822 [3.745, 3.897] |
| IAD-S w=0.25 | 32 | 7.653 [7.412, 7.850] | 0.637 [0.615, 0.659] | 5.421 [4.787, 6.035] | 3.854 [3.779, 3.927] |
| IAD-S w=0.5 | 32 | 7.641 [7.402, 7.837] | 0.640 [0.619, 0.662] | 5.427 [4.792, 6.039] | 3.866 [3.792, 3.938] |
| IAD-S w=0.75 | 32 | 7.609 [7.367, 7.808] | 0.640 [0.620, 0.662] | 5.406 [4.771, 6.019] | 3.868 [3.794, 3.939] |
| IAD-S w=1 | 32 | 7.569 [7.324, 7.776] | 0.638 [0.617, 0.659] | 5.367 [4.736, 5.973] | 3.861 [3.787, 3.932] |
| IAD-shuffle w=0 | 32 | 7.636 [7.391, 7.840] | 0.630 [0.608, 0.653] | 5.370 [4.739, 5.980] | 3.822 [3.745, 3.897] |
| IAD-shuffle w=0.25 | 32 | 7.483 [7.282, 7.669] | 0.582 [0.566, 0.598] | 5.433 [4.782, 6.056] | 3.748 [3.682, 3.812] |
| IAD-shuffle w=0.5 | 32 | 7.195 [6.969, 7.412] | 0.514 [0.497, 0.531] | 4.897 [4.234, 5.532] | 3.572 [3.503, 3.640] |
| IAD-shuffle w=0.75 | 32 | 6.928 [6.670, 7.178] | 0.450 [0.431, 0.468] | 4.147 [3.469, 4.793] | 3.407 [3.334, 3.479] |
| IAD-shuffle w=1 | 32 | 6.715 [6.440, 6.982] | 0.402 [0.382, 0.420] | 3.506 [2.841, 4.154] | 3.286 [3.214, 3.358] |

## Bốn nguồn E2 ban đầu

| Arm | n nguồn | PQ [CI95] | Mel-SSIM [CI95] | Multi-Mel-SNR, dB [CI95] | ViSQOL [CI95] |
|---|---:|---:|---:|---:|---:|
| C | 4 | 7.311 [6.381, 8.072] | 1.000 [1.000, 1.000] | 188.691 [178.668, 195.549] | 4.732 [4.732, 4.732] |
| IAD thực dụng w=0 | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | 3.811 [3.783, 3.841] |
| IAD thực dụng w=0.25 | 4 | 7.308 [6.256, 8.130] | 0.676 [0.640, 0.719] | 6.593 [5.687, 7.687] | 3.916 [3.855, 3.976] |
| IAD thực dụng w=0.5 | 4 | 7.225 [6.108, 8.125] | 0.739 [0.704, 0.785] | 6.960 [6.303, 7.863] | 3.990 [3.909, 4.071] |
| IAD thực dụng w=0.75 | 4 | 7.135 [5.945, 8.089] | 0.776 [0.739, 0.820] | 7.031 [6.347, 7.854] | 3.984 [3.889, 4.052] |
| IAD thực dụng w=1 | 4 | 7.072 [5.866, 8.046] | 0.793 [0.755, 0.838] | 7.082 [6.363, 7.839] | 3.935 [3.815, 4.001] |
| S | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | 3.811 [3.783, 3.841] |
| Blend α=0.05 | 4 | 7.362 [6.423, 8.128] | 0.624 [0.581, 0.668] | 5.967 [4.453, 7.388] | 3.810 [3.783, 3.838] |
| Blend α=0.1 | 4 | 7.328 [6.350, 8.115] | 0.635 [0.586, 0.683] | 6.184 [4.716, 7.625] | 3.817 [3.798, 3.837] |
| Blend α=0.15 | 4 | 7.285 [6.265, 8.103] | 0.646 [0.594, 0.698] | 6.298 [4.924, 7.638] | 3.832 [3.823, 3.842] |
| Blend α=0.2 | 4 | 7.243 [6.203, 8.089] | 0.658 [0.603, 0.712] | 6.341 [5.083, 7.586] | 3.848 [3.842, 3.853] |
| Blend α=0.25 | 4 | 7.207 [6.165, 8.075] | 0.669 [0.613, 0.724] | 6.339 [5.185, 7.492] | 3.861 [3.839, 3.884] |
| Blend α=0.3 | 4 | 7.172 [6.138, 8.060] | 0.678 [0.622, 0.735] | 6.309 [5.251, 7.367] | 3.872 [3.829, 3.912] |
| Blend α=0.35 | 4 | 7.139 [6.111, 8.045] | 0.688 [0.632, 0.744] | 6.261 [5.298, 7.224] | 3.880 [3.812, 3.940] |
| Blend α=0.4 | 4 | 7.108 [6.081, 8.029] | 0.697 [0.641, 0.752] | 6.199 [5.329, 7.069] | 3.887 [3.790, 3.967] |
| Blend α=0.45 | 4 | 7.078 [6.047, 8.012] | 0.705 [0.651, 0.759] | 6.125 [5.347, 6.904] | 3.891 [3.763, 3.992] |
| Blend α=0.5 | 4 | 7.048 [6.011, 7.993] | 0.713 [0.661, 0.765] | 6.041 [5.354, 6.728] | 3.894 [3.734, 4.016] |
| Blend α=0.6 | 4 | 6.983 [5.934, 7.947] | 0.728 [0.681, 0.776] | 5.839 [5.343, 6.334] | 3.893 [3.663, 4.058] |
| Blend α=0.7 | 4 | 6.911 [5.840, 7.888] | 0.743 [0.697, 0.784] | 5.582 [5.289, 5.899] | 3.889 [3.579, 4.094] |
| Blend α=0.8 | 4 | 6.835 [5.746, 7.820] | 0.758 [0.712, 0.792] | 5.205 [5.019, 5.378] | 3.879 [3.489, 4.126] |
| Blend α=0.9 | 4 | 6.749 [5.649, 7.751] | 0.773 [0.729, 0.802] | 4.525 [4.208, 4.841] | 3.863 [3.404, 4.149] |
| X | 4 | 6.622 [5.637, 7.601] | 0.814 [0.792, 0.827] | 6.606 [3.206, 10.007] | 3.785 [3.301, 4.118] |
| Cv(X) | 4 | 6.696 [5.725, 7.642] | 0.557 [0.514, 0.600] | 2.343 [1.502, 3.183] | 3.257 [2.925, 3.555] |
| M1 | 4 | 7.170 [6.171, 7.951] | 0.745 [0.721, 0.771] | 7.791 [3.879, 11.703] | 3.888 [3.729, 4.028] |
| POST | 4 | 7.388 [6.458, 8.159] | 0.593 [0.559, 0.626] | 5.421 [3.792, 6.908] | 3.607 [3.521, 3.688] |
| DFT0 thực dụng | 4 | 7.513 [6.941, 8.019] | 0.636 [0.594, 0.677] | 5.241 [4.297, 6.112] | 3.788 [3.745, 3.826] |
| IAD-S w=0 | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | 3.811 [3.783, 3.841] |
| IAD-S w=0.25 | 4 | 7.468 [6.673, 8.146] | 0.630 [0.590, 0.669] | 5.727 [4.345, 6.939] | 3.859 [3.829, 3.892] |
| IAD-S w=0.5 | 4 | 7.505 [6.784, 8.138] | 0.635 [0.596, 0.674] | 5.787 [4.489, 6.945] | 3.892 [3.868, 3.920] |
| IAD-S w=0.75 | 4 | 7.496 [6.794, 8.111] | 0.637 [0.599, 0.676] | 5.816 [4.601, 6.916] | 3.907 [3.890, 3.928] |
| IAD-S w=1 | 4 | 7.457 [6.719, 8.086] | 0.636 [0.598, 0.674] | 5.815 [4.695, 6.840] | 3.906 [3.890, 3.921] |
| IAD-shuffle w=0 | 4 | 7.375 [6.456, 8.135] | 0.619 [0.580, 0.659] | 5.628 [4.147, 6.900] | 3.811 [3.783, 3.841] |
| IAD-shuffle w=0.25 | 4 | 7.242 [6.396, 8.024] | 0.591 [0.551, 0.626] | 5.887 [4.690, 7.002] | 3.764 [3.711, 3.826] |
| IAD-shuffle w=0.5 | 4 | 6.953 [6.174, 7.732] | 0.531 [0.483, 0.569] | 5.583 [4.512, 6.524] | 3.622 [3.567, 3.692] |
| IAD-shuffle w=0.75 | 4 | 6.671 [5.973, 7.380] | 0.473 [0.416, 0.518] | 4.911 [3.739, 5.724] | 3.486 [3.426, 3.547] |
| IAD-shuffle w=1 | 4 | 6.428 [5.875, 7.175] | 0.427 [0.369, 0.472] | 4.266 [3.031, 5.233] | 3.389 [3.325, 3.442] |
| DFT0 oracle | 4 | 7.492 [6.856, 7.996] | 0.680 [0.637, 0.717] | 10.432 [7.798, 13.021] | 4.031 [3.940, 4.137] |
| IAD oracle w=0 · Cv sạch | 4 | 7.378 [6.420, 8.118] | 0.660 [0.620, 0.697] | 9.709 [6.570, 12.661] | 3.989 [3.878, 4.108] |
| IAD oracle w=0.25 | 4 | 7.377 [6.392, 8.106] | 0.681 [0.643, 0.716] | 10.363 [7.741, 12.935] | 4.032 [3.932, 4.143] |
| IAD oracle w=0.5 | 4 | 7.296 [6.205, 8.085] | 0.707 [0.673, 0.742] | 10.825 [8.571, 13.135] | 4.082 [4.006, 4.164] |
| IAD oracle w=0.75 | 4 | 7.217 [6.058, 8.068] | 0.730 [0.699, 0.766] | 11.057 [8.998, 13.245] | 4.106 [4.056, 4.160] |
| IAD oracle w=1 | 4 | 7.146 [5.934, 8.053] | 0.748 [0.718, 0.785] | 11.098 [9.010, 13.286] | 4.089 [4.066, 4.112] |

Điểm w=0 của E2 là D(E(C)). Cv(X) là D(E(X)). Dấu gạch biểu thị metric thiếu dữ liệu trên quần thể đang xét. Các điểm tọa độ tuyệt đối cần đủ PQ, Mel-SSIM và Multi-Mel-SNR cho cùng nguồn và cặp. C là mốc sạch tự tham chiếu trong bảng. [Bảng điểm và độ phủ của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/arm_summary.csv) · [Các mức w của H-C1 trên 32 bài](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/arm_summary.csv)

## Bộ hậu lọc POST trên bốn nguồn E2

C3 cân đều bốn nguồn, mỗi nguồn có bảy biến thể. Các khoảng là CI95 pointwise theo nguồn. PQ của POST thuộc cùng bốn nguồn đã có Mel-SSIM và Multi-Mel-SNR.

| Chỉ số | Nguồn / cặp | POST [CI95] | POST trừ S [CI95] |
|---|---:|---:|---:|
| Audiobox PQ | 4 / 28 | 7.38814 [6.45765, 8.15900] | +0.01317 [+0.00137, +0.02424] |
| ViSQOL | 4 / 28 | 3.60673 [3.52080, 3.68778] | -0.20421 [-0.27424, -0.12168] |

[Điểm POST và các hiệu ghép của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-complements-r1/post_summary.csv)

## POST trừ S trên DEV_FIT32 và FOCUS

Số nguồn và số cặp có điểm được ghi trên tổng số đủ điều kiện. Mỗi CI95 dùng các nguồn có đủ cả POST và S cho phép đo đó.

| Panel | Metric | Nguồn | Cặp | Hiệu [CI95] |
|---|---|---:|---:|---|
| DEV_FIT32 | Mel-SSIM | 32/32 | 224/224 | -0.02105 [-0.02527, -0.01697] |
| DEV_FIT32 | Multi-Mel-SNR (dB) | 32/32 | 224/224 | -0.15181 [-0.26867, -0.04766] |
| DEV_FIT32 | LSD | 32/32 | 224/224 | +4.80355 [+3.53244, +6.16635] |
| DEV_FIT32 | KL | 32/32 | 224/224 | +0.00026 [+0.00017, +0.00037] |
| DEV_FIT32 | Audiobox PQ | 32/32 | 224/224 | +0.02107 [+0.01165, +0.03276] |
| DEV_FIT32 | ViSQOL | 32/32 | 224/224 | -0.15143 [-0.18335, -0.12049] |
| FOCUS/vocal | Mel-SSIM | 28/28 | 140/140 | -0.02061 [-0.02522, -0.01622] |
| FOCUS/vocal | Multi-Mel-SNR (dB) | 28/28 | 140/140 | -0.15900 [-0.30345, -0.03011] |
| FOCUS/vocal | LSD | 28/28 | 140/140 | +4.77394 [+3.43879, +6.25430] |
| FOCUS/vocal | KL | 28/28 | 140/140 | +0.00023 [+0.00014, +0.00033] |
| FOCUS/vocal | Audiobox PQ | 28/28 | 140/140 | +0.02097 [+0.01098, +0.03316] |
| FOCUS/vocal | ViSQOL | 28/28 | 140/140 | -0.15014 [-0.18725, -0.11683] |

[Hiệu ghép trên từng quần thể của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_scores.csv)


### Chất lượng POST và DFT0 trên các panel đủ điểm

Các hiệu lấy từng phương án trừ S trên cùng nguồn và biến thể. PQ và ViSQOL cao hơn là thuận lợi. FAD-CLAP thấp hơn biểu thị phân bố embedding gần bản sạch hơn.

| Panel | Phương án | Nguồn / cặp | ΔPQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |
|---|---|---:|---:|---:|---:|
| DEV_FIT32 | POST | 32 / 224 | +0.02107 [+0.01165, +0.03276] | -0.15143 [-0.18335, -0.12049] | +0.16941 [+0.13096, +0.20603] |
| DEV_FIT32 | DFT0 w=1 | 32 / 224 | -0.10065 [-0.17731, -0.01723] | -0.12199 [-0.16731, -0.08125] | +0.29646 [+0.23107, +0.36808] |
| FOCUS/vocal | POST | 28 / 140 | +0.02097 [+0.01098, +0.03316] | -0.15014 [-0.18725, -0.11683] | +0.15711 [+0.10897, +0.20062] |
| FOCUS/vocal | DFT0 w=1 | 28 / 140 | -0.09842 [-0.18171, -0.00246] | -0.12432 [-0.16713, -0.08470] | +0.29589 [+0.21514, +0.38100] |
| Bản phối có giọng | POST | 17 / 119 | +0.02332 [+0.00826, +0.04266] | -0.13513 [-0.17967, -0.09568] | +0.15447 [+0.10430, +0.20533] |
| Bản phối có giọng | DFT0 w=1 | 17 / 119 | -0.05349 [-0.18311, +0.09053] | -0.09249 [-0.13285, -0.05349] | +0.32006 [+0.21948, +0.43439] |

[PQ và ViSQOL của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_scores.csv) · [FAD-CLAP của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/fad32.csv) · [K4 của sáu hiệu trên 32 nguồn/224 cặp](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-baseline-quality32-k4-r1/baseline_quality_k4.csv)
## Nội suy theo trung bình trên panel 32 nguồn (16 mức blend)

Trên 32 nguồn DEV_FIT32, 4/5 điểm IAD thực dụng nằm trong miền PQ của blend có trung bình cao hơn ở cả Mel-SSIM và Multi-Mel-SNR.

| Điểm DEV_FIT32 (n=32) | PQ mục tiêu | Δ Mel-SSIM | Δ Multi-Mel-SNR (dB) |
|---|---:|---:|---:|
| IAD thực dụng w=0 | 7.636 | -0.0000 | -0.001 |
| IAD thực dụng w=0.25 | 7.619 | +0.0385 | +0.250 |
| IAD thực dụng w=0.5 | 7.570 | +0.0737 | +0.257 |
| IAD thực dụng w=0.75 | 7.523 | +0.0858 | +0.159 |
| IAD thực dụng w=1 | 7.468 | +0.0782 | +0.024 |

Các điểm ngoài miền blend không được ngoại suy. Bảng trình bày toàn bộ các mức w có thể ghép. Đường nội suy nối các cấu hình đã chấm; nó không tạo waveform ở alpha trung gian. M1 và DFT0 trên hình là các điểm đo trực tiếp.


**S so với X trên 32 nguồn.** Các hiệu dưới đây dùng cùng 224 cặp. C3 đã tính CI95 theo nguồn cho X trừ S. Bảng đảo dấu cả hiệu lẫn hai đầu mút để đọc theo chiều phục hồi.

| Metric | Hiệu S − X [CI95] |
|---|---:|
| Audiobox PQ | +0.5864 [+0.3871, +0.7605] |
| Mel-SSIM | -0.1540 [-0.1745, -0.1320] |
| Multi-Mel-SNR (dB) | -3.9016 [-5.5768, -2.2049] |

[Hiệu ghép theo nguồn do C3 tính](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e0_baseline_spread.csv)

## Đối chiếu M1 và DFT0

Tại PQ trung bình của M1 (7.607, n=32), nội suy các trung bình trên đường IAD thực dụng cho hiệu so với M1 là -0.0561 Mel-SSIM và -3.421 dB Multi-Mel-SNR. CI cho hai hiệu này chưa có.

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
| IAD oracle w=0.5 | 4 | mel_ssim | +0.0607 | — | 7033 |
| IAD oracle w=0.5 | 4 | mmsnr | +4.7178 | — | 7033 |
| IAD oracle w=0.75 | 4 | mel_ssim | +0.0591 | — | 8178 |
| IAD oracle w=0.75 | 4 | mmsnr | +4.9071 | — | 8178 |
| IAD oracle w=1 | 4 | mel_ssim | +0.0498 | — | 9070 |
| IAD oracle w=1 | 4 | mmsnr | +5.1047 | — | 9070 |
| IAD-shuffle w=0 | 28 | mel_ssim | -0.0000 | — | 6376 |
| IAD-shuffle w=0 | 28 | mmsnr | -0.0026 | — | 6376 |
| IAD-shuffle w=0.25 | 28 | mel_ssim | -0.1636 | — | 8235 |
| IAD-shuffle w=0.25 | 28 | mmsnr | -0.8952 | — | 8235 |
| IAD thực dụng w=0 | 28 | mel_ssim | -0.0000 | — | 6376 |
| IAD thực dụng w=0 | 28 | mmsnr | -0.0026 | — | 6376 |
| IAD thực dụng w=0.25 | 28 | mel_ssim | +0.0342 | — | 5593 |
| IAD thực dụng w=0.25 | 28 | mmsnr | +0.2626 | — | 5593 |
| IAD thực dụng w=0.5 | 28 | mel_ssim | +0.0673 | — | 6257 |
| IAD thực dụng w=0.5 | 28 | mmsnr | +0.2504 | — | 6257 |
| IAD thực dụng w=0.75 | 28 | mel_ssim | +0.0794 | — | 7088 |
| IAD thực dụng w=0.75 | 28 | mmsnr | +0.1024 | — | 7088 |
| IAD thực dụng w=1 | 28 | mel_ssim | +0.0664 | — | 5241 |
| IAD thực dụng w=1 | 28 | mmsnr | -0.0987 | — | 5241 |
| IAD-S w=0 | 28 | mel_ssim | -0.0000 | — | 6376 |
| IAD-S w=0 | 28 | mmsnr | -0.0026 | — | 6376 |
| IAD-S w=0.75 | 28 | mel_ssim | -0.0048 | — | 8780 |
| IAD-S w=0.75 | 28 | mmsnr | -0.4204 | — | 8780 |
| IAD-S w=1 | 28 | mel_ssim | -0.0257 | — | 8943 |
| IAD-S w=1 | 28 | mmsnr | -0.6899 | — | 8943 |

Số draw thiếu giao được báo trên 10.000 draw theo nguồn. Giữ nguyên tất cả draw khi xét độ tin cậy. [Kết quả C3 trên mask FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/matched_pq.csv)

## Miền PQ của blend trên cùng panel

Trong mỗi lượt bootstrap theo nguồn, C3 đếm PQ của E3 nằm giữa hai đầu S và X, kể cả bằng đầu mút. Đây là số lượt chắc chắn có ít nhất một điểm giao khi nối đủ lưới theo α trên cùng hàng. Một đường không đơn điệu còn có thể giao ở nội điểm dù PQ đích nằm ngoài hai đầu.

| Quần thể | w | Nguồn / cặp | Giữa hai đầu / tổng lượt | Dưới cả hai | Trên cả hai | Nguồn / cặp đủ lưới | Chỉ giao ở nội điểm | Không giao toàn lưới |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7562 / 10000 | 0 | 2438 | 32 / 224 | 6 | 2432 |
| DEV_FIT32 | 0.25 | 32 / 224 | 9032 / 10000 | 0 | 968 | 32 / 224 | 275 | 693 |
| DEV_FIT32 | 0.5 | 32 / 224 | 9860 / 10000 | 0 | 140 | 32 / 224 | 59 | 81 |
| DEV_FIT32 | 0.75 | 32 / 224 | 9935 / 10000 | 0 | 65 | 32 / 224 | 27 | 38 |
| DEV_FIT32 | 1 | 32 / 224 | 9992 / 10000 | 0 | 8 | 32 / 224 | 6 | 2 |
| FOCUS/vocal | 0 | 28 / 140 | 7037 / 10000 | 2 | 2961 | 28 / 140 | 185 | 2778 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7619 / 10000 | 0 | 2381 | 28 / 140 | 803 | 1578 |
| FOCUS/vocal | 0.5 | 28 / 140 | 9162 / 10000 | 0 | 838 | 28 / 140 | 403 | 435 |
| FOCUS/vocal | 0.75 | 28 / 140 | 9520 / 10000 | 0 | 480 | 28 / 140 | 251 | 229 |
| FOCUS/vocal | 1 | 28 / 140 | 9915 / 10000 | 0 | 85 | 28 / 140 | 82 | 3 |

Các cột nội điểm và không giao dùng toàn quần thể của hàng. Dấu gạch chỉ số đếm chưa có. Điểm fidelity của blend tại PQ đích còn phụ thuộc vị trí và giá trị của các giao điểm. [Số đếm ghép theo nguồn của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_pq_support.csv)

### Giao điểm trên các nguồn có đủ lưới blend

C3 dựng lại PQ đích, hai đầu S và X và cả đường blend trên đúng nguồn và cặp ghi ở từng hàng. Lượt được hai đầu kẹp và lượt chỉ có giao nhờ nội điểm cộng thành tổng có giao. Cột nhiều nghiệm đếm một lượt khi có ít nhất hai giá trị α khác nhau. Một nút chung của hai đoạn kề được tính một lần. Các lượt có nhiều nghiệm nằm trong tổng có giao.

| Panel | w | Nguồn / cặp đủ lưới | S/X kẹp PQ | Chỉ có giao nhờ nội điểm | Có giao / tổng | Thiếu giao | Có ≥2 nghiệm α | Có đoạn phẳng tại PQ đích |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7562 | 6 | 7568 / 10000 | 2432 | 6 | 0 |
| DEV_FIT32 | 0.25 | 32 / 224 | 9032 | 275 | 9307 / 10000 | 693 | 275 | 0 |
| DEV_FIT32 | 0.5 | 32 / 224 | 9860 | 59 | 9919 / 10000 | 81 | 59 | 0 |
| DEV_FIT32 | 0.75 | 32 / 224 | 9935 | 27 | 9962 / 10000 | 38 | 27 | 0 |
| DEV_FIT32 | 1 | 32 / 224 | 9992 | 6 | 9998 / 10000 | 2 | 6 | 0 |
| FOCUS/vocal | 0 | 28 / 140 | 7037 | 185 | 7222 / 10000 | 2778 | 185 | 0 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7619 | 803 | 8422 / 10000 | 1578 | 803 | 0 |
| FOCUS/vocal | 0.5 | 28 / 140 | 9162 | 403 | 9565 / 10000 | 435 | 404 | 0 |
| FOCUS/vocal | 0.75 | 28 / 140 | 9520 | 251 | 9771 / 10000 | 229 | 251 | 0 |
| FOCUS/vocal | 1 | 28 / 140 | 9915 | 82 | 9997 / 10000 | 3 | 82 | 0 |

[Điểm giao và độ phủ trên đúng tập có đủ lưới](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_pq_support.csv)

## E3 so với blend và IAD-S trên cùng lượt lấy mẫu nguồn

C3 khớp hai đường với cùng PQ đích trên các nguồn và biến thể đủ điểm. Độ phủ ghi số nguồn và số cặp đã dùng trên số dự kiến. Bốn nhóm lượt giao cộng thành tổng số lượt của hàng.

| Panel | Mức α | w | Nguồn · cặp | PQ E3 | Giao trên cả hai đường trung bình | Cả hai / tổng | Chỉ blend | Chỉ IAD-S | Thiếu cả hai |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| DEV_FIT32 | 16 | 0 | 32/32 · 224/224 | 7.63582 | Có | 7568 / 10000 | 0 | 2432 | 0 |
| DEV_FIT32 | 16 | 0.25 | 32/32 · 224/224 | 7.61925 | Có | 8350 / 10000 | 957 | 351 | 342 |
| DEV_FIT32 | 16 | 0.5 | 32/32 · 224/224 | 7.57038 | Có | 4957 / 10000 | 4962 | 8 | 73 |
| DEV_FIT32 | 16 | 0.75 | 32/32 · 224/224 | 7.52290 | Ngoài miền chung | 2146 / 10000 | 7816 | 1 | 37 |
| DEV_FIT32 | 16 | 1 | 32/32 · 224/224 | 7.46811 | Ngoài miền chung | 622 / 10000 | 9376 | 0 | 2 |
| FOCUS/vocal | 16 | 0 | 28/28 · 140/140 | 7.58095 | Có | 7222 / 10000 | 0 | 2778 | 0 |
| FOCUS/vocal | 16 | 0.25 | 28/28 · 140/140 | 7.57027 | Có | 6849 / 10000 | 1573 | 737 | 841 |
| FOCUS/vocal | 16 | 0.5 | 28/28 · 140/140 | 7.53410 | Có | 5236 / 10000 | 4329 | 74 | 361 |
| FOCUS/vocal | 16 | 0.75 | 28/28 · 140/140 | 7.49720 | Ngoài miền chung | 3188 / 10000 | 6583 | 13 | 216 |
| FOCUS/vocal | 16 | 1 | 28/28 · 140/140 | 7.44071 | Ngoài miền chung | 1361 / 10000 | 8636 | 0 | 3 |

Mỗi hiệu là E3 trừ fidelity cao nhất của hai đối chứng tại các nghiệm khớp PQ cho metric đó. Dấu gạch ở cột hiệu biểu thị thiếu ước lượng điểm. CI95 có điều kiện dùng riêng các lượt có cả hai nghiệm.

| Panel | Mức α | w | Nguồn · cặp | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |
|---|---:|---:|---:|---|---:|---|---|
| DEV_FIT32 | 16 | 0 | 32/32 · 224/224 | Mel-SSIM | -0.01044 | [-0.01573, -0.00004] | Có điều kiện · 7568/10000 |
| DEV_FIT32 | 16 | 0 | 32/32 · 224/224 | Multi-Mel-SNR (dB) | -0.05412 | [-0.40677, -0.00026] | Có điều kiện · 7568/10000 |
| DEV_FIT32 | 16 | 0.25 | 32/32 · 224/224 | Mel-SSIM | +0.03849 | [+0.02960, +0.04602] | Có điều kiện · 8350/10000 |
| DEV_FIT32 | 16 | 0.25 | 32/32 · 224/224 | Multi-Mel-SNR (dB) | +0.24981 | [+0.09796, +0.46002] | Có điều kiện · 8350/10000 |
| DEV_FIT32 | 16 | 0.5 | 32/32 · 224/224 | Mel-SSIM | +0.07366 | [+0.06054, +0.08912] | Có điều kiện · 4957/10000 |
| DEV_FIT32 | 16 | 0.5 | 32/32 · 224/224 | Multi-Mel-SNR (dB) | +0.25690 | [+0.08310, +0.46742] | Có điều kiện · 4957/10000 |
| DEV_FIT32 | 16 | 0.75 | 32/32 · 224/224 | Mel-SSIM | — | [+0.06831, +0.10787] | Có điều kiện · 2146/10000 |
| DEV_FIT32 | 16 | 0.75 | 32/32 · 224/224 | Multi-Mel-SNR (dB) | — | [-0.02615, +0.40078] | Có điều kiện · 2146/10000 |
| DEV_FIT32 | 16 | 1 | 32/32 · 224/224 | Mel-SSIM | — | [+0.05153, +0.10283] | Có điều kiện · 622/10000 |
| DEV_FIT32 | 16 | 1 | 32/32 · 224/224 | Multi-Mel-SNR (dB) | — | [-0.17897, +0.27319] | Có điều kiện · 622/10000 |
| FOCUS/vocal | 16 | 0 | 28/28 · 140/140 | Mel-SSIM | -0.00985 | [-0.07631, -0.00002] | Có điều kiện · 7222/10000 |
| FOCUS/vocal | 16 | 0 | 28/28 · 140/140 | Multi-Mel-SNR (dB) | -0.02948 | [-0.69462, -0.00013] | Có điều kiện · 7222/10000 |
| FOCUS/vocal | 16 | 0.25 | 28/28 · 140/140 | Mel-SSIM | +0.03294 | [+0.01996, +0.04066] | Có điều kiện · 6849/10000 |
| FOCUS/vocal | 16 | 0.25 | 28/28 · 140/140 | Multi-Mel-SNR (dB) | +0.26265 | [+0.00930, +0.54714] | Có điều kiện · 6849/10000 |
| FOCUS/vocal | 16 | 0.5 | 28/28 · 140/140 | Mel-SSIM | +0.06726 | [+0.04346, +0.08743] | Có điều kiện · 5236/10000 |
| FOCUS/vocal | 16 | 0.5 | 28/28 · 140/140 | Multi-Mel-SNR (dB) | +0.25037 | [-0.00289, +0.62357] | Có điều kiện · 5236/10000 |
| FOCUS/vocal | 16 | 0.75 | 28/28 · 140/140 | Mel-SSIM | — | [+0.04653, +0.11228] | Có điều kiện · 3188/10000 |
| FOCUS/vocal | 16 | 0.75 | 28/28 · 140/140 | Multi-Mel-SNR (dB) | — | [-0.15910, +0.55747] | Có điều kiện · 3188/10000 |
| FOCUS/vocal | 16 | 1 | 28/28 · 140/140 | Mel-SSIM | — | [+0.02515, +0.10097] | Có điều kiện · 1361/10000 |
| FOCUS/vocal | 16 | 1 | 28/28 · 140/140 | Multi-Mel-SNR (dB) | — | [-0.45062, +0.48207] | Có điều kiện · 1361/10000 |

[Hiệu và số lượt từ C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_joint_controls.csv) · [Nghiệm α và w trên các đường trung bình](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_joint_control_crossings.csv)

### Cận số lượt khớp blend và IAD-S khi chỉ dùng hai đầu S/X

Nếu PQ đích nằm giữa S và X, đường blend liên tục theo α phải đạt PQ đó. Lập luận áp dụng cho cả lưới 11 và 16 mức. Cận trên là số lượt có giao với IAD-S. Cận dưới trên DEV_FIT32 đếm trực tiếp các lượt vừa được S/X kẹp vừa có giao IAD-S. C2-122 cũng đã đếm trực tiếp trên các nguồn và biến thể FOCUS/vocal trong cùng lượt. Hai cận mô tả số lượt có thể ghép. CI95 của hiệu fidelity cần điểm tại các nghiệm blend.

| Panel | w | Nguồn / cặp | PQ E3 | Cả hai đạt PQ trung bình | S/X kẹp | IAD-S có giao | Cận số lượt ghép cả hai | Tổng lượt |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7.63582 | Có | 7562 | 10000 | 7562–10000 | 10000 |
| DEV_FIT32 | 0.25 | 32 / 224 | 7.61925 | Có | 9032 | 8701 | 8175–8701 | 10000 |
| DEV_FIT32 | 0.5 | 32 / 224 | 7.57038 | Có | 9860 | 4965 | 4936–4965 | 10000 |
| DEV_FIT32 | 0.75 | 32 / 224 | 7.52290 | Ngoài IAD-S | 9935 | 2147 | 2140–2147 | 10000 |
| DEV_FIT32 | 1 | 32 / 224 | 7.46811 | Ngoài IAD-S | 9992 | 622 | 621–622 | 10000 |
| FOCUS/vocal | 0 | 28 / 140 | 7.58095 | Có | 7037 | 10000 | 7037–10000 | 10000 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7.57027 | Có | 7619 | 7586 | 6466–7586 | 10000 |
| FOCUS/vocal | 0.5 | 28 / 140 | 7.53410 | Có | 9162 | 5310 | 5097–5310 | 10000 |
| FOCUS/vocal | 0.75 | 28 / 140 | 7.49720 | Ngoài IAD-S | 9520 | 3201 | 3124–3201 | 10000 |
| FOCUS/vocal | 1 | 28 / 140 | 7.44071 | Ngoài IAD-S | 9915 | 1361 | 1353–1361 | 10000 |

[Điểm hai đầu, miền PQ IAD-S và căn cứ của từng cận](../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv) · [Cận FOCUS từ các lượt chung của C2-122](../../outputs/lanes/c2/v34_focus_source_curves/pq_support_bounds.csv)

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

**Blend tại PQ của E3 w=0,25 trên lưới 16 mức.** Hai hiệu đo trên cả bản phối của các nguồn có giọng.

| Nguồn / cặp | PQ E3 | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |
|---:|---:|---|---:|---|---|
| 17 / 119 | 7.23186 | mel_ssim | +0.03696 | [+0.01562, +0.04672] | Có điều kiện · 9282/10000 |
| 17 / 119 | 7.23186 | mmsnr | +0.23319 | [-0.03597, +0.52512] | Có điều kiện · 9282/10000 |

[Mọi mức w và số lượt giao của C2](../../outputs/lanes/c2/v34_vocal_mix_controls/blend16_full_panel.csv)

**Blend và IAD-S tại PQ của E3 w=0,25 trên lưới 16 mức.** Hai hiệu đo trên cả bản phối của các nguồn có giọng.

| Nguồn / cặp | PQ E3 | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |
|---:|---:|---|---:|---|---|
| 17 / 119 | 7.23186 | mel_ssim | +0.03696 | [+0.01954, +0.04467] | Có điều kiện · 4825/10000 |
| 17 / 119 | 7.23186 | mmsnr | +0.23319 | [-0.04578, +0.53074] | Có điều kiện · 4825/10000 |

[Mọi mức w và số lượt giao của C2](../../outputs/lanes/c2/v34_vocal_mix_controls/blend16_iads_full_panel.csv)

## E3 đúng X và shuffle

C3 ghép hai bản phối ở cùng w. Hiệu trong bảng đầu lấy shuffle trừ E3 đúng X.

| Panel | w | Nguồn / cặp | Metric | Hiệu [CI95] |
|---|---:|---:|---|---:|
| DEV_FIT32 | 0.25 | 32 / 224 | mel_ssim | -0.09673 [-0.11060, -0.08401] |
| DEV_FIT32 | 0.25 | 32 / 224 | mmsnr | -0.51727 [-0.63836, -0.40514] |
| DEV_FIT32 | 0.25 | 32 / 224 | pq | -0.13593 [-0.22810, -0.04543] |
| DEV_FIT32 | 1 | 32 / 224 | mel_ssim | -0.37338 [-0.39566, -0.35007] |
| DEV_FIT32 | 1 | 32 / 224 | mmsnr | -2.49779 [-2.85746, -2.13422] |
| DEV_FIT32 | 1 | 32 / 224 | pq | -0.75321 [-1.01140, -0.51536] |
| FOCUS/vocal | 0.25 | 28 / 140 | mel_ssim | -0.09906 [-0.11825, -0.08142] |
| FOCUS/vocal | 0.25 | 28 / 140 | mmsnr | -0.61311 [-0.85383, -0.42598] |
| FOCUS/vocal | 0.25 | 28 / 140 | pq | -0.22373 [-0.38922, -0.07682] |
| FOCUS/vocal | 1 | 28 / 140 | mel_ssim | -0.37653 [-0.40862, -0.34413] |
| FOCUS/vocal | 1 | 28 / 140 | mmsnr | -2.90406 [-3.48176, -2.35761] |
| FOCUS/vocal | 1 | 28 / 140 | pq | -0.88835 [-1.25055, -0.55522] |

[Hiệu cùng w của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_paired.csv)

C2 ghép lại ở PQ của E3. Bảng sau lấy E3 đúng X trừ shuffle. Mỗi CI95 có điều kiện đi kèm số lượt đạt PQ đích trên tổng số lượt lấy lại nguồn.

| Panel | w E3 | Nguồn / cặp | PQ E3 | Metric | Hiệu | CI95 | Lượt dùng cho CI95 |
|---|---:|---:|---:|---|---:|---|---|
| DEV_FIT32 | 0 | 32 / 224 | 7.63582 | mel_ssim | +0.00000 | [+0.00000, +0.00000] | Toàn bộ · 10000 |
| DEV_FIT32 | 0 | 32 / 224 | 7.63582 | mmsnr | +0.00000 | [+0.00000, +0.00000] | Toàn bộ · 10000 |
| DEV_FIT32 | 0.25 | 32 / 224 | 7.61925 | mel_ssim | +0.05458 | [+0.04545, +0.06544] | Có điều kiện · 9032/10000 |
| DEV_FIT32 | 0.25 | 32 / 224 | 7.61925 | mmsnr | +0.57371 | [+0.43136, +0.72960] | Có điều kiện · 9032/10000 |
| DEV_FIT32 | 0.5 | 32 / 224 | 7.57038 | mel_ssim | +0.12365 | [+0.10218, +0.14631] | Có điều kiện · 9862/10000 |
| DEV_FIT32 | 0.5 | 32 / 224 | 7.57038 | mmsnr | +0.74370 | [+0.54268, +0.95030] | Có điều kiện · 9862/10000 |
| DEV_FIT32 | 0.75 | 32 / 224 | 7.52290 | mel_ssim | +0.16793 | [+0.13864, +0.19361] | Có điều kiện · 9937/10000 |
| DEV_FIT32 | 0.75 | 32 / 224 | 7.52290 | mmsnr | +0.69680 | [+0.45752, +0.97284] | Có điều kiện · 9937/10000 |
| DEV_FIT32 | 1 | 32 / 224 | 7.46811 | mel_ssim | +0.19613 | [+0.16452, +0.22224] | Có điều kiện · 9994/10000 |
| DEV_FIT32 | 1 | 32 / 224 | 7.46811 | mmsnr | +0.59908 | [+0.31080, +0.97708] | Có điều kiện · 9994/10000 |
| FOCUS/vocal | 0 | 28 / 140 | 7.58095 | mel_ssim | +0.00000 | [+0.00000, +0.00000] | Toàn bộ · 10000 |
| FOCUS/vocal | 0 | 28 / 140 | 7.58095 | mmsnr | +0.00000 | [+0.00000, +0.00000] | Toàn bộ · 10000 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7.57027 | mel_ssim | +0.04541 | [+0.03781, +0.05811] | Có điều kiện · 7616/10000 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7.57027 | mmsnr | +0.58216 | [+0.39024, +0.81563] | Có điều kiện · 7616/10000 |
| FOCUS/vocal | 0.5 | 28 / 140 | 7.53410 | mel_ssim | +0.10492 | [+0.08337, +0.13368] | Có điều kiện · 9162/10000 |
| FOCUS/vocal | 0.5 | 28 / 140 | 7.53410 | mmsnr | +0.83992 | [+0.53484, +1.20543] | Có điều kiện · 9162/10000 |
| FOCUS/vocal | 0.75 | 28 / 140 | 7.49720 | mel_ssim | +0.14537 | [+0.11431, +0.18381] | Có điều kiện · 9519/10000 |
| FOCUS/vocal | 0.75 | 28 / 140 | 7.49720 | mmsnr | +0.88241 | [+0.51150, +1.30133] | Có điều kiện · 9519/10000 |
| FOCUS/vocal | 1 | 28 / 140 | 7.44071 | mel_ssim | +0.17415 | [+0.13609, +0.21653] | Có điều kiện · 9915/10000 |
| FOCUS/vocal | 1 | 28 / 140 | 7.44071 | mmsnr | +0.84726 | [+0.42759, +1.33311] | Có điều kiện · 9915/10000 |

[Các panel của C2](../../outputs/lanes/c2/v34_shuffle_matched_pq.csv) · [FOCUS theo nguồn](../../outputs/lanes/c2/v34_focus_shuffle_matched_pq.csv)

## Phần giọng phục hồi tại các điểm vận hành

R chia mức giảm khoảng cách đến stem C cho phần khoảng cách của S vượt sàn của cùng separator. Các hiệu R và CI95 dưới đây tính bằng điểm phần trăm. PQ đo trên cả bản phối của chính các nguồn đã có đủ stem, kể cả khi nhãn vocal của quần thể đích rộng hơn.

| E3 so với hệ tham chiếu | Separator | Nguồn / cặp | R E3 / R tham chiếu (%) | ΔR [CI95], điểm % | ΔPQ bản phối [CI95] |
|---|---|---:|---:|---:|---:|
| E3 w=0.25 trừ DFT0 w=1 | HTDemucs | 17 / 119 | 9.34 / -7.31 | +16.65 [+10.41, +24.28] | +0.02827 [-0.14975, +0.18140] |
| E3 w=0.25 trừ DFT0 w=1 | SCNet-small | 17 / 119 | 10.24 / -5.68 | +15.92 [+10.76, +21.67] | +0.02827 [-0.14975, +0.18140] |
| E3 w=0.25 trừ DFT0 w=1 | Mel-Band RoFormer | 17 / 119 | 11.02 / -5.45 | +16.48 [+11.10, +22.82] | +0.02827 [-0.14975, +0.18140] |
| E3 w=1 trừ E3 w=0,25 | HTDemucs | 17 / 119 | 18.09 / 9.34 | +8.75 [+4.22, +13.70] | -0.21146 [-0.32878, -0.07374] |
| E3 w=1 trừ E3 w=0,25 | SCNet-small | 17 / 119 | 17.26 / 10.24 | +7.02 [+2.59, +11.38] | -0.21146 [-0.32878, -0.07374] |
| E3 w=1 trừ E3 w=0,25 | Mel-Band RoFormer | 17 / 119 | 24.80 / 11.02 | +13.78 [+7.60, +22.21] | -0.21146 [-0.32878, -0.07374] |
| E3 w=0.25 trừ DFT0 w=1 | HTDemucs | 5 / 35 | 14.66 / -19.76 | +34.42 [+20.96, +63.57] | -0.20115 [-0.62114, +0.07233] |
| E3 w=0.25 trừ DFT0 w=1 | SCNet-small | 5 / 35 | 14.98 / -11.81 | +26.79 [+22.96, +31.07] | -0.20115 [-0.62114, +0.07233] |
| E3 w=0.25 trừ DFT0 w=1 | Mel-Band RoFormer | 5 / 35 | 18.12 / -12.29 | +30.42 [+17.94, +49.21] | -0.20115 [-0.62114, +0.07233] |
| E3 w=1 trừ E3 w=0,25 | HTDemucs | 5 / 35 | 26.09 / 14.66 | +11.43 [-0.50, +24.57] | -0.28057 [-0.39841, -0.18098] |
| E3 w=1 trừ E3 w=0,25 | SCNet-small | 5 / 35 | 26.09 / 14.98 | +11.12 [-0.88, +20.40] | -0.28057 [-0.39841, -0.18098] |
| E3 w=1 trừ E3 w=0,25 | Mel-Band RoFormer | 5 / 35 | 45.12 / 18.12 | +27.00 [+10.21, +56.22] | -0.28057 [-0.39841, -0.18098] |

[Điểm vận hành và CI95 trên 17 nguồn](../../outputs/lanes/c2/v34_vocal_operating_points_full17.csv) · [Điểm vận hành và CI95 trên 5 nguồn](../../outputs/lanes/c2/v34_vocal_operating_points.csv)

Ở w=0,25 trên 4 nguồn/28 cặp có đủ dữ liệu stem, 1216/10000 lượt khớp cả IAD-S và shuffle tại PQ đích 7.14652. Duyệt mọi dãy lấy nguồn có thứ tự cho 33/256 dãy ghép được cả hai. [Khoảng cách và hiệu R so với IAD-S và shuffle](../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning.csv)

Ở w=0,25 trên 2 nguồn/14 cặp có đủ dữ liệu stem, 0/10000 lượt khớp cả blend và IAD-S tại PQ đích 6.48617. Duyệt mọi dãy lấy nguồn có thứ tự cho 0/4 dãy ghép được cả hai. [Khoảng cách và hiệu R so với blend và IAD-S](../../outputs/lanes/c2/v34_vocal_matched_controls/blend_iads.csv)

### Phục hồi stem ở PQ khớp trên 17 nguồn

Tại w E3=0.25, PQ bản phối là 7.23186 trên cùng 17 nguồn/119 cặp có đủ stem ở cả hai lưới. Panel bản phối có giọng gồm 17 nguồn/119 cặp. ΔR dương khi E3 lấy lại nhiều hơn blend phần khoảng cách từ S đến stem sạch vượt sàn của bộ tách.

| Lưới blend | α tại PQ đích | Bộ tách | ΔR, điểm phần trăm [CI95 có điều kiện] | Lượt khớp blend / tổng |
|---:|---:|---|---:|---:|
| 11 | 0.11167 | HTDemucs | +4.69 [+2.30, +8.11] | 9162 / 10000 |
| 11 | 0.11167 | SCNet-small | +4.90 [+2.53, +8.79] | 9162 / 10000 |
| 11 | 0.11167 | Mel-Band RoFormer | +5.31 [+2.98, +9.34] | 9162 / 10000 |
| 16 | 0.11227 | HTDemucs | +4.65 [+2.17, +7.33] | 9282 / 10000 |
| 16 | 0.11227 | SCNet-small | +4.84 [+2.36, +7.77] | 9282 / 10000 |
| 16 | 0.11227 | Mel-Band RoFormer | +5.22 [+2.72, +8.34] | 9282 / 10000 |

CI95 lấy từ 10000 lượt bootstrap theo nguồn, giữ các lượt khớp blend.
Bảng sau đếm trên cùng các lượt bootstrap theo nguồn.
Cột cuối đếm trường hợp stem của E3 gần stem sạch hơn từng đối chứng ở cả ba bộ tách.

| Lưới | Đối chứng tại PQ đích | Có giao / tất cả | Cả ba bộ tách / có giao |
|---:|---|---:|---:|
| 11 | Blend | 9162 / 10000 | 9131 / 9162 |
| 11 | Blend và IAD-S | 4722 / 10000 | 4701 / 4722 |
| 16 | Blend | 9282 / 10000 | 9242 / 9282 |
| 16 | Blend và IAD-S | 4825 / 10000 | 4800 / 4825 |

Miền PQ trung bình của IAD-S trên 17 nguồn là [7.22077, 7.28922]. [PQ, khoảng cách stem, ΔR và số dãy của C2](../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv)

[Ba hiệu R và số lượt trên lưới 16 tính lại từ PQ và khoảng cách gốc](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv)

### Phục hồi stem ở PQ khớp trên 4 nguồn

Tại w E3=0.25, PQ bản phối là 7.14652 trên cùng 4 nguồn/28 cặp có đủ stem ở cả hai lưới. Panel bản phối có giọng gồm 17 nguồn/119 cặp. ΔR dương khi E3 lấy lại nhiều hơn blend phần khoảng cách từ S đến stem sạch vượt sàn của bộ tách.

| Lưới blend | α tại PQ đích | Bộ tách | ΔR, điểm phần trăm [CI95 có điều kiện] | Lượt khớp blend / tổng |
|---:|---:|---|---:|---:|
| 11 | 0.13706 | HTDemucs | +6.36 [+2.82, +15.31] | 9420 / 10000 |
| 11 | 0.13706 | SCNet-small | +4.34 [-0.47, +15.59] | 9420 / 10000 |
| 11 | 0.13706 | Mel-Band RoFormer | +6.90 [+2.68, +17.55] | 9420 / 10000 |
| 16 | 0.13719 | HTDemucs | +6.02 [+2.16, +11.42] | 9420 / 10000 |
| 16 | 0.13719 | SCNet-small | +4.12 [-1.17, +11.05] | 9420 / 10000 |
| 16 | 0.13719 | Mel-Band RoFormer | +6.09 [-0.28, +13.32] | 9420 / 10000 |

CI95 lấy từ 10000 lượt bootstrap theo nguồn, giữ các lượt khớp blend.
Bảng sau duyệt đủ 256 dãy có thứ tự lấy lại chính 4 nguồn. Mỗi dãy được đếm một lần.
Cột cuối đếm trường hợp stem của E3 gần stem sạch hơn từng đối chứng ở cả ba bộ tách.

| Lưới | Đối chứng tại PQ đích | Có giao / tất cả | Cả ba bộ tách / có giao |
|---:|---|---:|---:|
| 11 | Blend | 241 / 256 | 213 / 241 |
| 11 | Blend và IAD-S | 33 / 256 | 22 / 33 |
| 16 | Blend | 241 / 256 | 205 / 241 |
| 16 | Blend và IAD-S | 33 / 256 | 22 / 33 |

Miền PQ trung bình của IAD-S trên 4 nguồn là [7.21664, 7.33876]. [PQ, khoảng cách stem, ΔR và số dãy của C2](../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads.csv)

### Phục hồi stem so với IAD-S và shuffle tại cùng PQ

| Bộ tách | Nguồn / cặp | ΔR nhỏ nhất trước IAD-S và shuffle, điểm % [CI95] | Cùng khớp / tổng | Cả ba gần stem sạch hơn / cùng khớp |
|---|---:|---:|---:|---:|
| HTDemucs | 17 / 119 | +9.50 [+6.31, +11.65] | 4667 / 10000 | 4667 / 4667 |
| SCNet-small | 17 / 119 | +10.86 [+8.15, +13.42] | 4667 / 10000 | 4667 / 4667 |
| Mel-Band RoFormer | 17 / 119 | +11.29 [+8.10, +14.75] | 4667 / 10000 | 4667 / 4667 |

[Độ phủ và hiệu R trước IAD-S và shuffle](../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning_full17.csv)

### Phục hồi stem so với blend 16, IAD-S và shuffle tại cùng PQ

| Bộ tách | Nguồn / cặp | ΔR nhỏ nhất trước blend 16, IAD-S và shuffle, điểm % [CI95] | Cùng khớp / tổng | Cả ba gần stem sạch hơn / cùng khớp |
|---|---:|---:|---:|---:|
| HTDemucs | 17 / 119 | +4.65 [+1.99, +7.47] | 4635 / 10000 | 4610 / 4635 |
| SCNet-small | 17 / 119 | +4.84 [+2.22, +7.86] | 4635 / 10000 | 4610 / 4635 |
| Mel-Band RoFormer | 17 / 119 | +5.22 [+2.55, +8.44] | 4635 / 10000 | 4610 / 4635 |

[Độ phủ và hiệu R trước blend 16, IAD-S và shuffle](../../outputs/lanes/c2/v34_vocal_matched_controls/three_controls_full17.csv)

## E3 so với cả IAD-S và shuffle tại cùng PQ

Trong mỗi lượt lấy lại nguồn, C2 tìm mọi nghiệm của từng đường đối chứng và lấy hiệu nhỏ hơn riêng cho từng metric. Các CI95 có điều kiện dùng số lượt khớp cả hai trên đúng panel. Các lượt giữ cùng hoán vị nguồn cho (seed 20333).

| Panel | w | Nguồn / cặp | PQ E3 | Δ Mel-SSIM [CI95] | Δ Multi-Mel-SNR, dB [CI95] | Cả hai / tổng | Chỉ IAD-S | Chỉ shuffle | Thiếu cả hai | Cận khớp thêm blend từ S/X |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| DEV_FIT32 | 0 | 32 / 224 | 7.63582 | -0.01044 [-0.01292, +0.00000] | -0.05412 [-0.11780, +0.00000] | 10000 / 10000 | 0 | 0 | 0 | 7562–10000 / 10000 |
| DEV_FIT32 | 0.25 | 32 / 224 | 7.61925 | +0.03883 [+0.03228, +0.04746] | +0.53714 [+0.41245, +0.66641] | 8171 / 10000 | 530 | 861 | 438 | 8170–8171 / 10000 |
| DEV_FIT32 | 0.5 | 32 / 224 | 7.57038 | +0.09529 [+0.08009, +0.10530] | +0.74370 [+0.52803, +0.90240] | 4936 / 10000 | 29 | 4926 | 109 | 4935–4936 / 10000 |
| DEV_FIT32 | 0.75 | 32 / 224 | 7.52290 | — [+0.10529, +0.13598] | — [+0.42721, +0.89021] | 2140 / 10000 | 7 | 7797 | 56 | 2140 / 10000 |
| DEV_FIT32 | 1 | 32 / 224 | 7.46811 | — [+0.11530, +0.14516] | — [+0.21938, +0.77680] | 621 / 10000 | 1 | 9373 | 5 | 621 / 10000 |
| FOCUS/vocal | 0 | 28 / 140 | 7.58095 | -0.00985 [-0.01233, +0.00000] | -0.02948 [-0.11608, +0.00000] | 10000 / 10000 | 0 | 0 | 0 | 7037–10000 / 10000 |
| FOCUS/vocal | 0.25 | 28 / 140 | 7.57027 | +0.03294 [+0.02672, +0.04167] | +0.56102 [+0.37912, +0.74322] | 6462 / 10000 | 1124 | 1154 | 1260 | 6462 / 10000 |
| FOCUS/vocal | 0.5 | 28 / 140 | 7.53410 | +0.08553 [+0.06764, +0.10036] | +0.83992 [+0.51571, +1.12541] | 5095 / 10000 | 215 | 4067 | 623 | 5095 / 10000 |
| FOCUS/vocal | 0.75 | 28 / 140 | 7.49720 | — [+0.09334, +0.13507] | — [+0.49029, +1.20339] | 3123 / 10000 | 78 | 6396 | 403 | 3122–3123 / 10000 |
| FOCUS/vocal | 1 | 28 / 140 | 7.44071 | — [+0.10528, +0.15129] | — [+0.34174, +1.21234] | 1353 / 10000 | 8 | 8562 | 77 | 1353 / 10000 |
| Bản phối có giọng | 0 | 17 / 119 | 7.25702 | -0.00965 [-0.01234, +0.00000] | -0.06589 [-0.18338, +0.00000] | 10000 / 10000 | 0 | 0 | 0 | 9889–10000 / 10000 |
| Bản phối có giọng | 0.25 | 17 / 119 | 7.23186 | +0.04066 [+0.03276, +0.04676] | +0.59327 [+0.41102, +0.73040] | 4667 / 10000 | 558 | 4492 | 283 | 4454–4667 / 10000 |
| Bản phối có giọng | 0.5 | 17 / 119 | 7.16271 | — [+0.07886, +0.10418] | — [+0.53702, +1.03328] | 2071 / 10000 | 51 | 7796 | 82 | 1991–2071 / 10000 |
| Bản phối có giọng | 0.75 | 17 / 119 | 7.09540 | — [+0.10141, +0.13168] | — [+0.44120, +1.02706] | 939 / 10000 | 10 | 9007 | 44 | 908–939 / 10000 |
| Bản phối có giọng | 1 | 17 / 119 | 7.02039 | — [+0.10888, +0.13991] | — [+0.25560, +0.92181] | 386 / 10000 | 2 | 9606 | 6 | 378–386 / 10000 |

Cận dưới của cột cuối đếm các lượt khớp cả hai đối chứng điều kiện và được S/X kẹp PQ. Cận trên là số lượt khớp IAD-S và shuffle. Khi hai cận bằng nhau, bảng ghi số lượt chính xác. Các bảng so với blend báo fidelity tại nghiệm theo độ phủ của từng lưới.

[Các panel của C2](../../outputs/lanes/c2/v34_conditioning_joint_pq.csv) · [FOCUS theo nguồn](../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv)

## Blend 16 mức, IAD-S và shuffle tại PQ của E3 w=0,25

Mỗi metric lấy hiệu nhỏ nhất của E3 trước ba đối chứng tại cùng PQ. CI95 có điều kiện trên các lượt đạt cả ba giao. Trong mỗi panel, các biến thể có trọng số đều trong từng nguồn.

| Panel | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Khớp cả ba / tổng | Hai hiệu dương |
|---|---:|---|---|---:|---:|
| DEV_FIT32 | 32 / 224 | +0.03849 [+0.02974, +0.04608] | +0.24981 [+0.10005, +0.46111] | 8171 / 10000 | 8163 |
| FOCUS/vocal | 28 / 140 | +0.03294 [+0.02151, +0.04069] | +0.26265 [+0.01456, +0.55145] | 6462 / 10000 | 6334 |
| Bản phối có giọng | 17 / 119 | +0.03696 [+0.01970, +0.04471] | +0.23319 [-0.04556, +0.53099] | 4635 / 10000 | 4417 |

Trên FOCUS, các lượt có giao với blend được phân loại theo vị trí PQ so với hai đầu S/X và theo việc IAD-S có đạt PQ đích. Các hiệu trong bảng này lấy E3 trừ riêng blend.

| Các lượt FOCUS có giao blend | Số lượt | ΔMel ≤ 0 | ΔMulti-Mel-SNR ≤ 0 | Cả hai hiệu dương |
|---|---:|---:|---:|---:|
| Giữa S/X, khớp IAD-S | 6466 | 20 | 125 | 6338 |
| Giữa S/X, thiếu IAD-S | 1153 | 0 | 10 | 1143 |
| Chỉ nhờ nội điểm, khớp IAD-S | 383 | 23 | 25 | 351 |
| Chỉ nhờ nội điểm, thiếu IAD-S | 420 | 187 | 148 | 202 |
| Tất cả lượt có giao blend | 8422 | 230 | 308 | 8034 |

[Phân hoạch và các hiệu của C2 ở cả năm w](../../outputs/lanes/c2/v34_blend16_support_partition.csv)

## Đóng góp của xband vào hiệu E3 trừ IAD-S trên FOCUS

Ở PQ của E3 w=0,25, cả hai phần dùng nghiệm mạnh nhất của IAD-S trên toàn panel cho từng metric. Các biến thể được chia thành hai nhóm và giữ nguyên trọng số trong nguồn. Tổng hai đóng góp bằng hiệu panel. Một nguồn có thể góp biến thể cho cả hai nhóm. CI95 dùng các lượt nguồn ghép được PQ đích.

| Metric | Toàn panel, nguồn / cặp | Xband, nguồn / cặp | Trọng số xband | Đóng góp xband [CI95] | Phần còn lại, nguồn / cặp | Đóng góp còn lại [CI95] | Lượt có giao / tổng |
|---|---:|---:|---:|---|---:|---|---:|
| mel_ssim | 28 / 140 | 8 / 9 | 12.84% | +0.00528 [+0.00161, +0.01041] | 27 / 131 | +0.02766 [+0.01992, +0.03704] | 7586 / 10000 |
| mmsnr | 28 / 140 | 8 / 9 | 12.84% | +0.04279 [-0.00070, +0.09352] | 27 / 131 | +0.51823 [+0.34732, +0.71727] | 7586 / 10000 |

[Phân rã ở cùng w và ở cùng PQ của C2](../../outputs/lanes/c2/v34_xband_panel_contribution.csv)

## ViSQOL và PQ khi tăng hệ số w của E3

Mỗi hiệu lấy mức w sau trừ mức trước trên cùng biến thể. CI95 lấy mẫu lại nguồn. Cột cuối đếm các nguồn có cả hai hiệu âm.

| Panel | w | Nguồn / cặp | ΔViSQOL [CI95] | ΔAudiobox PQ [CI95] | Cả hai giảm |
|---|---|---:|---|---|---:|
| DEV_FIT32 | 0.25 → 0.5 | 32 / 224 | +0.04946 [+0.03369, +0.06546] | -0.04886 [-0.08265, -0.01275] | 3 / 32 |
| DEV_FIT32 | 0.75 → 1 | 32 / 224 | -0.02253 [-0.03405, -0.01141] | -0.05479 [-0.07334, -0.03658] | 22 / 32 |
| FOCUS/vocal | 0.25 → 0.5 | 28 / 140 | +0.04436 [+0.02421, +0.06384] | -0.03617 [-0.07536, +0.00480] | 5 / 28 |
| FOCUS/vocal | 0.75 → 1 | 28 / 140 | -0.02522 [-0.03946, -0.01214] | -0.05649 [-0.07601, -0.03771] | 19 / 28 |

[Bốn metric và năm mức w của C2](../../outputs/lanes/c2/v34_visqol_operating_points.csv)

## ViSQOL của E3 tại PQ khớp với các đối chứng đầu vào

Mỗi đường được ghép ở Audiobox PQ của E3 w=0,25. C2 lấy ViSQOL cao nhất của từng đối chứng trên các nghiệm phù hợp. Hàng “Cả hai” lấy mức lợi nhỏ hơn trong từng lượt khớp đồng thời IAD-S và shuffle. ViSQOL đo bản phối bằng điểm MOS-LQO so với bản sạch.

| Panel | Nguồn / cặp | PQ đích | Đối chứng | ΔViSQOL [CI95] | Lượt dùng cho CI95 | Lượt dương |
|---|---:|---:|---|---|---|---:|
| DEV_FIT32 | 32 / 224 | 7.61925 | IAD-S | +0.03652 [+0.01569, +0.06474] | Có điều kiện · 8701/10000 | 8699 |
| DEV_FIT32 | 32 / 224 | 7.61925 | Shuffle | +0.09012 [+0.06706, +0.11794] | Có điều kiện · 9032/10000 | 9032 |
| DEV_FIT32 | 32 / 224 | 7.61925 | Cả hai | +0.03652 [+0.01587, +0.06484] | Có điều kiện · 8171/10000 | 8169 |
| FOCUS/vocal | 28 / 140 | 7.57027 | IAD-S | +0.05096 [+0.02823, +0.08136] | Có điều kiện · 7586/10000 | 7586 |
| FOCUS/vocal | 28 / 140 | 7.57027 | Shuffle | +0.09273 [+0.07164, +0.12032] | Có điều kiện · 7616/10000 | 7616 |
| FOCUS/vocal | 28 / 140 | 7.57027 | Cả hai | +0.05096 [+0.02883, +0.08143] | Có điều kiện · 6462/10000 | 6462 |
| Bản phối có giọng | 17 / 119 | 7.23186 | IAD-S | +0.04492 [+0.01876, +0.06593] | Có điều kiện · 5225/10000 | 5224 |
| Bản phối có giọng | 17 / 119 | 7.23186 | Shuffle | +0.10626 [+0.07664, +0.18644] | Có điều kiện · 9159/10000 | 9159 |
| Bản phối có giọng | 17 / 119 | 7.23186 | Cả hai | +0.04492 [+0.01867, +0.06448] | Có điều kiện · 4667/10000 | 4666 |

[Hiệu, nghiệm và độ phủ ở cả năm w](../../outputs/lanes/c2/v34_visqol_matched_controls.csv)

## ViSQOL và FAD khi E3 và IAD-S dùng cùng w

Hai hiệu lấy E3 trừ IAD-S trên cùng nguồn và biến thể. ViSQOL cao hơn và FAD thấp hơn thuận lợi. Mỗi lượt lấy lại nguồn dùng chung cho hai hệ, rồi tính lại FAD từ các embedding.

| Panel | w | Nguồn / cặp | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |
|---|---:|---:|---|---|
| DEV_FIT32 | 0 | 32 / 224 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| DEV_FIT32 | 0.25 | 32 / 224 | +0.04981 [+0.02869, +0.07244] | -0.00126 [-0.00907, +0.00878] |
| DEV_FIT32 | 0.5 | 32 / 224 | +0.08735 [+0.05416, +0.12029] | -0.03018 [-0.04759, -0.00465] |
| DEV_FIT32 | 0.75 | 32 / 224 | +0.09050 [+0.05059, +0.12939] | -0.06647 [-0.09905, -0.02594] |
| DEV_FIT32 | 1 | 32 / 224 | +0.07566 [+0.02927, +0.12106] | -0.09041 [-0.13375, -0.04113] |
| FOCUS/vocal | 0 | 28 / 140 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| FOCUS/vocal | 0.25 | 28 / 140 | +0.05897 [+0.03490, +0.08418] | -0.00732 [-0.01759, +0.00245] |
| FOCUS/vocal | 0.5 | 28 / 140 | +0.09490 [+0.05634, +0.13392] | -0.03580 [-0.05292, -0.01625] |
| FOCUS/vocal | 0.75 | 28 / 140 | +0.09480 [+0.04799, +0.14202] | -0.07395 [-0.11410, -0.03226] |
| FOCUS/vocal | 1 | 28 / 140 | +0.07920 [+0.02432, +0.13309] | -0.10343 [-0.15879, -0.04895] |
| Bản phối có giọng | 0 | 17 / 119 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| Bản phối có giọng | 0.25 | 17 / 119 | +0.05338 [+0.02763, +0.07769] | -0.00010 [-0.00981, +0.01023] |
| Bản phối có giọng | 0.5 | 17 / 119 | +0.09456 [+0.05545, +0.13102] | -0.03406 [-0.05932, -0.00712] |
| Bản phối có giọng | 0.75 | 17 / 119 | +0.09171 [+0.05304, +0.12752] | -0.07974 [-0.12829, -0.03086] |
| Bản phối có giọng | 1 | 17 / 119 | +0.06964 [+0.02951, +0.10887] | -0.10478 [-0.16928, -0.04203] |

[Hiệu ViSQOL của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_paired.csv) · [Hiệu FAD của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-e3-fad32-r1/fad32.csv)

## ViSQOL và FAD khi hoán đổi X ở cùng w

Hai hiệu lấy shuffle trừ E3 đúng X trên cùng nguồn và biến thể. ViSQOL cao hơn và FAD thấp hơn thuận lợi. Mỗi lượt lấy lại nguồn dùng chung cho hai hệ, rồi tính lại FAD từ các embedding. Hoán vị nguồn cho cố định ở seed 20333.

| Panel | w | Nguồn / cặp | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |
|---|---:|---:|---|---|
| DEV_FIT32 | 0 | 32 / 224 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| DEV_FIT32 | 0.25 | 32 / 224 | -0.15664 [-0.18736, -0.13008] | +0.04177 [+0.02327, +0.07522] |
| DEV_FIT32 | 0.5 | 32 / 224 | -0.38216 [-0.42521, -0.34114] | +0.10254 [+0.08028, +0.16917] |
| DEV_FIT32 | 0.75 | 32 / 224 | -0.55198 [-0.60359, -0.50177] | +0.15289 [+0.13815, +0.23875] |
| DEV_FIT32 | 1 | 32 / 224 | -0.64989 [-0.70655, -0.59285] | +0.17388 [+0.16174, +0.27922] |
| FOCUS/vocal | 0 | 28 / 140 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| FOCUS/vocal | 0.25 | 28 / 140 | -0.16988 [-0.20621, -0.13843] | +0.06649 [+0.03451, +0.11913] |
| FOCUS/vocal | 0.5 | 28 / 140 | -0.40284 [-0.47308, -0.34306] | +0.12781 [+0.09460, +0.21710] |
| FOCUS/vocal | 0.75 | 28 / 140 | -0.56333 [-0.64825, -0.49112] | +0.17116 [+0.15209, +0.26724] |
| FOCUS/vocal | 1 | 28 / 140 | -0.65613 [-0.74196, -0.58139] | +0.19127 [+0.17777, +0.30197] |
| Bản phối có giọng | 0 | 17 / 119 | +0.00000 [+0.00000, +0.00000] | +0.00000 [+0.00000, +0.00000] |
| Bản phối có giọng | 0.25 | 17 / 119 | -0.14652 [-0.17456, -0.11910] | +0.05186 [+0.02319, +0.09096] |
| Bản phối có giọng | 0.5 | 17 / 119 | -0.37234 [-0.42250, -0.32143] | +0.12355 [+0.09334, +0.17749] |
| Bản phối có giọng | 0.75 | 17 / 119 | -0.54083 [-0.59942, -0.47941] | +0.19048 [+0.16169, +0.27261] |
| Bản phối có giọng | 1 | 17 / 119 | -0.63270 [-0.69223, -0.57002] | +0.22923 [+0.18802, +0.35804] |

[Hiệu ViSQOL của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-quality32-r2/e3_paired.csv) · [Hiệu FAD của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-quality32-r2/fad32.csv)

## Mức phục hồi giọng của E3 so với S

C3 tính R bằng tỉ số hai trung bình nguồn. Tử là mức giảm khoảng cách đến stem C, mẫu là phần khoảng cách của S vượt sàn theo cùng separator. CI95 lấy mẫu lại nguồn và tính lại cả tỉ số.

| w | Separator | Nguồn đủ / đích | Cặp | Tử | Mẫu | R (%) [CI95] | Lượt mẫu số thiếu |
|---:|---|---:|---:|---:|---:|---|---:|
| 0 | HTDemucs | 17 / 17 | 119 | -0.00001 | 0.57698 | -0.00 [-0.01, 0.00] | 0 |
| 0.25 | HTDemucs | 17 / 17 | 119 | 0.05388 | 0.57698 | 9.34 [6.97, 11.77] | 0 |
| 0.5 | HTDemucs | 17 / 17 | 119 | 0.09477 | 0.57698 | 16.43 [11.86, 22.05] | 0 |
| 0.75 | HTDemucs | 17 / 17 | 119 | 0.11216 | 0.57698 | 19.44 [14.06, 25.77] | 0 |
| 1 | HTDemucs | 17 / 17 | 119 | 0.10435 | 0.57698 | 18.09 [11.95, 24.66] | 0 |
| 0 | Mel-Band RoFormer | 17 / 17 | 119 | -0.00063 | 0.57287 | -0.11 [-0.39, 0.04] | 0 |
| 0.25 | Mel-Band RoFormer | 17 / 17 | 119 | 0.06315 | 0.57287 | 11.02 [7.98, 14.37] | 0 |
| 0.5 | Mel-Band RoFormer | 17 / 17 | 119 | 0.11360 | 0.57287 | 19.83 [14.30, 26.81] | 0 |
| 0.75 | Mel-Band RoFormer | 17 / 17 | 119 | 0.14170 | 0.57287 | 24.73 [17.08, 34.83] | 0 |
| 1 | Mel-Band RoFormer | 17 / 17 | 119 | 0.14208 | 0.57287 | 24.80 [16.35, 35.71] | 0 |
| 0 | SCNet-small | 17 / 17 | 119 | 0.00000 | 0.58268 | 0.00 [-0.00, 0.00] | 0 |
| 0.25 | SCNet-small | 17 / 17 | 119 | 0.05966 | 0.58268 | 10.24 [7.82, 12.99] | 0 |
| 0.5 | SCNet-small | 17 / 17 | 119 | 0.09678 | 0.58268 | 16.61 [12.28, 21.59] | 0 |
| 0.75 | SCNet-small | 17 / 17 | 119 | 0.10843 | 0.58268 | 18.61 [13.02, 24.76] | 0 |
| 1 | SCNet-small | 17 / 17 | 119 | 0.10057 | 0.58268 | 17.26 [10.90, 23.78] | 0 |

[Ước lượng R của C3 theo separator](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint17-r1/vocal_summary.csv) · [Ba R ở w=0,25 tính lại từ khoảng cách gốc trên 17 nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-practical-vocal-k4-r1/practical_vocal_k4.csv)

| Bộ tách | Nguồn / cặp | Khoảng cách stem E3 w=0,25 trừ DFT0 w=1 [CI95] |
|---|---:|---:|
| HTDemucs | 17 / 119 | -0.09606 [-0.13092, -0.06152] |
| SCNet-small | 17 / 119 | -0.09274 [-0.12805, -0.05954] |
| Mel-Band RoFormer | 17 / 119 | -0.09440 [-0.12518, -0.06430] |

[Khoảng cách đến stem sạch trên cùng các nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint17-r1/vocal_paired.csv)

## E2 giữ cố định latent sạch E(C)

C3 giữ E(C) như nhau cho decoder gốc và E2. Tử là mức giảm khoảng cách từ giọng tách đến stem C so với vòng codec của C, mẫu là phần khoảng cách của vòng codec vượt sàn cùng separator. Bảng E2 dùng hai nguồn có giọng, 14 biến thể ghép cặp. CI95 lấy mẫu lại nguồn và tính lại cả tỉ số.

| w | Separator | Nguồn đủ / đích | Cặp | Tử | Mẫu | R (%) [CI95] | Lượt mẫu số thiếu |
|---:|---|---:|---:|---:|---:|---|---:|
| 0.25 | HTDemucs | 2 / 2 | 14 | 0.03842 | 0.35037 | 10.97 [10.59, 12.11] | 0 |
| 0.5 | HTDemucs | 2 / 2 | 14 | 0.06530 | 0.35037 | 18.64 [18.18, 20.03] | 0 |
| 0.75 | HTDemucs | 2 / 2 | 14 | 0.08420 | 0.35037 | 24.03 [22.60, 28.38] | 0 |
| 1 | HTDemucs | 2 / 2 | 14 | 0.09458 | 0.35037 | 26.99 [24.54, 34.43] | 0 |
| 0.25 | Mel-Band RoFormer | 2 / 2 | 14 | 0.04681 | 0.37769 | 12.39 [10.83, 16.97] | 0 |
| 0.5 | Mel-Band RoFormer | 2 / 2 | 14 | 0.08660 | 0.37769 | 22.93 [19.83, 31.98] | 0 |
| 0.75 | Mel-Band RoFormer | 2 / 2 | 14 | 0.11419 | 0.37769 | 30.23 [26.20, 42.03] | 0 |
| 1 | Mel-Band RoFormer | 2 / 2 | 14 | 0.13423 | 0.37769 | 35.54 [31.09, 48.53] | 0 |
| 0.25 | SCNet-small | 2 / 2 | 14 | 0.03740 | 0.35860 | 10.43 [8.99, 16.00] | 0 |
| 0.5 | SCNet-small | 2 / 2 | 14 | 0.06650 | 0.35860 | 18.54 [15.85, 28.99] | 0 |
| 0.75 | SCNet-small | 2 / 2 | 14 | 0.08701 | 0.35860 | 24.26 [20.61, 38.44] | 0 |
| 1 | SCNet-small | 2 / 2 | 14 | 0.09709 | 0.35860 | 27.07 [22.72, 43.96] | 0 |

[Ước lượng R của C3 theo separator](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-oracle2-resume-r1/oracle_vocal_summary.csv) · [C3 đã tính lại ba tỷ lệ và CI95 ở w=1 từ khoảng cách gốc](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-oracle-vocal-k4-r1/oracle_vocal_k4.csv)

## Hiệu ghép theo nguồn của E3 dùng đúng X

Hiệu là E3 trừ hệ so sánh. C3 ghép lại PQ trong mỗi lượt bootstrap cho blend và IAD-S. S, M1, DFT0 và IAD-S ở w ghi cụ thể được so trực tiếp trên các cặp đã chấm. Độ phủ ghi số nguồn và số cặp có kết quả trên số dự kiến của từng quần thể.

| Quần thể | w | Hệ so sánh | Metric | Nguồn · cặp | Hiệu [CI95] | CI95 trên lượt có giao | Lượt thiếu giao / tổng |
|---|---:|---|---|---:|---|---|---:|
| DEV_FIT32 | 0 | S | Mel-SSIM | 32/32 · 224/224 | -0.0000 [-0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.0000 [-0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | S | Audiobox PQ | 32/32 · 224/224 | -0.0000 [-0.0001, +0.0000] | — | — |
| DEV_FIT32 | 0 | M1 | Mel-SSIM | 32/32 · 224/224 | -0.1194 [-0.1378, -0.1014] | — | — |
| DEV_FIT32 | 0 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -4.0503 [-5.6867, -2.3613] | — | — |
| DEV_FIT32 | 0 | M1 | Audiobox PQ | 32/32 · 224/224 | +0.0291 [-0.0620, +0.1027] | — | — |
| DEV_FIT32 | 0 | DFT0 thực dụng | Mel-SSIM | 32/32 · 224/224 | -0.0067 [-0.0130, -0.0000] | — | — |
| DEV_FIT32 | 0 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5232 [+0.3585, +0.6970] | — | — |
| DEV_FIT32 | 0 | DFT0 thực dụng | Audiobox PQ | 32/32 · 224/224 | +0.1006 [+0.0172, +0.1773] | — | — |
| DEV_FIT32 | 0 | IAD-S, w=0 | Mel-SSIM | 32/32 · 224/224 | +0.0000 [+0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | IAD-S, w=0 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.0000 [+0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | IAD-S, w=0 | Audiobox PQ | 32/32 · 224/224 | +0.0000 [+0.0000, +0.0000] | — | — |
| DEV_FIT32 | 0 | Blend, PQ khớp | Mel-SSIM | 32/32 · 224/224 | -0.0000 [—] | [-0.0157, -0.0000] | 2432 / 10000 |
| DEV_FIT32 | 0 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -0.0010 [—] | [-0.4068, -0.0000] | 2432 / 10000 |
| DEV_FIT32 | 0 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | -0.0104 [-0.0129, +0.0000] | — | 0 / 10000 |
| DEV_FIT32 | 0 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -0.0541 [-0.1178, +0.0000] | — | 0 / 10000 |
| DEV_FIT32 | 0.25 | S | Mel-SSIM | 32/32 · 224/224 | +0.0494 [+0.0420, +0.0571] | — | — |
| DEV_FIT32 | 0.25 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5806 [+0.4312, +0.7459] | — | — |
| DEV_FIT32 | 0.25 | S | Audiobox PQ | 32/32 · 224/224 | -0.0166 [-0.0416, +0.0074] | — | — |
| DEV_FIT32 | 0.25 | M1 | Mel-SSIM | 32/32 · 224/224 | -0.0699 [-0.0878, -0.0522] | — | — |
| DEV_FIT32 | 0.25 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.4697 [-5.1291, -1.7705] | — | — |
| DEV_FIT32 | 0.25 | M1 | Audiobox PQ | 32/32 · 224/224 | +0.0126 [-0.0625, +0.0778] | — | — |
| DEV_FIT32 | 0.25 | DFT0 thực dụng | Mel-SSIM | 32/32 · 224/224 | +0.0428 [+0.0349, +0.0512] | — | — |
| DEV_FIT32 | 0.25 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +1.1038 [+0.9411, +1.2709] | — | — |
| DEV_FIT32 | 0.25 | DFT0 thực dụng | Audiobox PQ | 32/32 · 224/224 | +0.0841 [-0.0157, +0.1707] | — | — |
| DEV_FIT32 | 0.25 | IAD-S, w=0.25 | Mel-SSIM | 32/32 · 224/224 | +0.0423 [+0.0353, +0.0499] | — | — |
| DEV_FIT32 | 0.25 | IAD-S, w=0.25 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5291 [+0.3996, +0.6747] | — | — |
| DEV_FIT32 | 0.25 | IAD-S, w=0.25 | Audiobox PQ | 32/32 · 224/224 | -0.0337 [-0.0792, +0.0058] | — | — |
| DEV_FIT32 | 0.25 | Blend, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0385 [—] | [+0.0296, +0.0483] | 693 / 10000 |
| DEV_FIT32 | 0.25 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.2498 [—] | [+0.0960, +0.4567] | 693 / 10000 |
| DEV_FIT32 | 0.25 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0388 [—] | [+0.0323, +0.0475] | 1299 / 10000 |
| DEV_FIT32 | 0.25 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.5371 [—] | [+0.4155, +0.6720] | 1299 / 10000 |
| DEV_FIT32 | 0.5 | S | Mel-SSIM | 32/32 · 224/224 | +0.1034 [+0.0901, +0.1161] | — | — |
| DEV_FIT32 | 0.5 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7709 [+0.5465, +1.0160] | — | — |
| DEV_FIT32 | 0.5 | S | Audiobox PQ | 32/32 · 224/224 | -0.0655 [-0.1203, -0.0069] | — | — |
| DEV_FIT32 | 0.5 | M1 | Mel-SSIM | 32/32 · 224/224 | -0.0160 [-0.0339, +0.0025] | — | — |
| DEV_FIT32 | 0.5 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.2795 [-4.9472, -1.5629] | — | — |
| DEV_FIT32 | 0.5 | M1 | Audiobox PQ | 32/32 · 224/224 | -0.0363 [-0.0967, +0.0265] | — | — |
| DEV_FIT32 | 0.5 | DFT0 thực dụng | Mel-SSIM | 32/32 · 224/224 | +0.0967 [+0.0846, +0.1088] | — | — |
| DEV_FIT32 | 0.5 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +1.2940 [+1.0867, +1.5027] | — | — |
| DEV_FIT32 | 0.5 | DFT0 thực dụng | Audiobox PQ | 32/32 · 224/224 | +0.0352 [-0.0865, +0.1485] | — | — |
| DEV_FIT32 | 0.5 | IAD-S, w=0.5 | Mel-SSIM | 32/32 · 224/224 | +0.0930 [+0.0803, +0.1050] | — | — |
| DEV_FIT32 | 0.5 | IAD-S, w=0.5 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7133 [+0.5301, +0.9171] | — | — |
| DEV_FIT32 | 0.5 | IAD-S, w=0.5 | Audiobox PQ | 32/32 · 224/224 | -0.0708 [-0.1547, +0.0125] | — | — |
| DEV_FIT32 | 0.5 | Blend, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0737 [—] | [+0.0607, +0.0874] | 81 / 10000 |
| DEV_FIT32 | 0.5 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.2569 [—] | [+0.0749, +0.4588] | 81 / 10000 |
| DEV_FIT32 | 0.5 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0953 [—] | [+0.0801, +0.1053] | 5035 / 10000 |
| DEV_FIT32 | 0.5 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7721 [—] | [+0.5515, +0.9114] | 5035 / 10000 |
| DEV_FIT32 | 0.75 | S | Mel-SSIM | 32/32 · 224/224 | +0.1329 [+0.1168, +0.1479] | — | — |
| DEV_FIT32 | 0.75 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7437 [+0.4637, +1.0400] | — | — |
| DEV_FIT32 | 0.75 | S | Audiobox PQ | 32/32 · 224/224 | -0.1129 [-0.1928, -0.0273] | — | — |
| DEV_FIT32 | 0.75 | M1 | Mel-SSIM | 32/32 · 224/224 | +0.0136 [-0.0048, +0.0325] | — | — |
| DEV_FIT32 | 0.75 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.3067 [-4.9891, -1.5886] | — | — |
| DEV_FIT32 | 0.75 | M1 | Audiobox PQ | 32/32 · 224/224 | -0.0838 [-0.1513, -0.0131] | — | — |
| DEV_FIT32 | 0.75 | DFT0 thực dụng | Mel-SSIM | 32/32 · 224/224 | +0.1263 [+0.1119, +0.1401] | — | — |
| DEV_FIT32 | 0.75 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +1.2668 [+1.0211, +1.5167] | — | — |
| DEV_FIT32 | 0.75 | DFT0 thực dụng | Audiobox PQ | 32/32 · 224/224 | -0.0123 [-0.1541, +0.1238] | — | — |
| DEV_FIT32 | 0.75 | IAD-S, w=0.75 | Mel-SSIM | 32/32 · 224/224 | +0.1222 [+0.1067, +0.1365] | — | — |
| DEV_FIT32 | 0.75 | IAD-S, w=0.75 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.7071 [+0.4888, +0.9455] | — | — |
| DEV_FIT32 | 0.75 | IAD-S, w=0.75 | Audiobox PQ | 32/32 · 224/224 | -0.0857 [-0.1996, +0.0295] | — | — |
| DEV_FIT32 | 0.75 | Blend, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0858 [—] | [+0.0693, +0.1030] | 38 / 10000 |
| DEV_FIT32 | 0.75 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.1587 [—] | [-0.0547, +0.3881] | 38 / 10000 |
| DEV_FIT32 | 0.75 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | Ngoài miền PQ | [+0.1053, +0.1360] | 7853 / 10000 |
| DEV_FIT32 | 0.75 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | Ngoài miền PQ | [+0.4592, +0.9053] | 7853 / 10000 |
| DEV_FIT32 | 1 | S | Mel-SSIM | 32/32 · 224/224 | +0.1452 [+0.1277, +0.1614] | — | — |
| DEV_FIT32 | 1 | S | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.6341 [+0.3018, +0.9785] | — | — |
| DEV_FIT32 | 1 | S | Audiobox PQ | 32/32 · 224/224 | -0.1677 [-0.2604, -0.0674] | — | — |
| DEV_FIT32 | 1 | M1 | Mel-SSIM | 32/32 · 224/224 | +0.0259 [+0.0073, +0.0451] | — | — |
| DEV_FIT32 | 1 | M1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | -3.4162 [-5.1069, -1.6929] | — | — |
| DEV_FIT32 | 1 | M1 | Audiobox PQ | 32/32 · 224/224 | -0.1386 [-0.2171, -0.0584] | — | — |
| DEV_FIT32 | 1 | DFT0 thực dụng | Mel-SSIM | 32/32 · 224/224 | +0.1386 [+0.1231, +0.1532] | — | — |
| DEV_FIT32 | 1 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +1.1573 [+0.8738, +1.4418] | — | — |
| DEV_FIT32 | 1 | DFT0 thực dụng | Audiobox PQ | 32/32 · 224/224 | -0.0671 [-0.2170, +0.0803] | — | — |
| DEV_FIT32 | 1 | IAD-S, w=1 | Mel-SSIM | 32/32 · 224/224 | +0.1373 [+0.1202, +0.1527] | — | — |
| DEV_FIT32 | 1 | IAD-S, w=1 | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.6364 [+0.3842, +0.9027] | — | — |
| DEV_FIT32 | 1 | IAD-S, w=1 | Audiobox PQ | 32/32 · 224/224 | -0.1012 [-0.2281, +0.0296] | — | — |
| DEV_FIT32 | 1 | Blend, PQ khớp | Mel-SSIM | 32/32 · 224/224 | +0.0782 [—] | [+0.0588, +0.0965] | 2 / 10000 |
| DEV_FIT32 | 1 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | +0.0236 [—] | [-0.2275, +0.2957] | 2 / 10000 |
| DEV_FIT32 | 1 | IAD-S, PQ khớp | Mel-SSIM | 32/32 · 224/224 | Ngoài miền PQ | [+0.1153, +0.1451] | 9378 / 10000 |
| DEV_FIT32 | 1 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 32/32 · 224/224 | Ngoài miền PQ | [+0.2599, +0.7896] | 9378 / 10000 |
| FOCUS/vocal | 0 | S | Mel-SSIM | 28/28 · 140/140 | -0.0000 [-0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.0000 [-0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | S | Audiobox PQ | 28/28 · 140/140 | -0.0000 [-0.0001, +0.0000] | — | — |
| FOCUS/vocal | 0 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.1536 [-0.1853, -0.1237] | — | — |
| FOCUS/vocal | 0 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.8793 [-15.6364, -4.8428] | — | — |
| FOCUS/vocal | 0 | M1 | Audiobox PQ | 28/28 · 140/140 | +0.0148 [-0.0916, +0.1090] | — | — |
| FOCUS/vocal | 0 | DFT0 thực dụng | Mel-SSIM | 28/28 · 140/140 | -0.0049 [-0.0115, +0.0021] | — | — |
| FOCUS/vocal | 0 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.6462 [+0.4244, +0.8813] | — | — |
| FOCUS/vocal | 0 | DFT0 thực dụng | Audiobox PQ | 28/28 · 140/140 | +0.0984 [+0.0024, +0.1817] | — | — |
| FOCUS/vocal | 0 | IAD-S, w=0 | Mel-SSIM | 28/28 · 140/140 | +0.0000 [+0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | IAD-S, w=0 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.0000 [+0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | IAD-S, w=0 | Audiobox PQ | 28/28 · 140/140 | +0.0000 [+0.0000, +0.0000] | — | — |
| FOCUS/vocal | 0 | Blend, PQ khớp | Mel-SSIM | 28/28 · 140/140 | -0.0000 [—] | [-0.0763, -0.0000] | 2778 / 10000 |
| FOCUS/vocal | 0 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -0.0026 [—] | [-0.6946, -0.0000] | 2778 / 10000 |
| FOCUS/vocal | 0 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | -0.0099 [-0.0123, +0.0000] | — | 0 / 10000 |
| FOCUS/vocal | 0 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -0.0295 [-0.1161, +0.0000] | — | 0 / 10000 |
| FOCUS/vocal | 0.25 | S | Mel-SSIM | 28/28 · 140/140 | +0.0429 [+0.0350, +0.0509] | — | — |
| FOCUS/vocal | 0.25 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.5807 [+0.3813, +0.8210] | — | — |
| FOCUS/vocal | 0.25 | S | Audiobox PQ | 28/28 · 140/140 | -0.0107 [-0.0402, +0.0180] | — | — |
| FOCUS/vocal | 0.25 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.1108 [-0.1407, -0.0820] | — | — |
| FOCUS/vocal | 0.25 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.2986 [-15.1107, -4.2325] | — | — |
| FOCUS/vocal | 0.25 | M1 | Audiobox PQ | 28/28 · 140/140 | +0.0042 [-0.0861, +0.0930] | — | — |
| FOCUS/vocal | 0.25 | DFT0 thực dụng | Mel-SSIM | 28/28 · 140/140 | +0.0380 [+0.0301, +0.0456] | — | — |
| FOCUS/vocal | 0.25 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +1.2269 [+1.0409, +1.4191] | — | — |
| FOCUS/vocal | 0.25 | DFT0 thực dụng | Audiobox PQ | 28/28 · 140/140 | +0.0877 [-0.0270, +0.1853] | — | — |
| FOCUS/vocal | 0.25 | IAD-S, w=0.25 | Mel-SSIM | 28/28 · 140/140 | +0.0361 [+0.0286, +0.0437] | — | — |
| FOCUS/vocal | 0.25 | IAD-S, w=0.25 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.5416 [+0.3717, +0.7528] | — | — |
| FOCUS/vocal | 0.25 | IAD-S, w=0.25 | Audiobox PQ | 28/28 · 140/140 | -0.0270 [-0.0797, +0.0183] | — | — |
| FOCUS/vocal | 0.25 | Blend, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0342 [—] | [-0.0045, +0.0440] | 1578 / 10000 |
| FOCUS/vocal | 0.25 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.2626 [—] | [-0.0377, +0.5376] | 1578 / 10000 |
| FOCUS/vocal | 0.25 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0329 [—] | [+0.0264, +0.0417] | 2414 / 10000 |
| FOCUS/vocal | 0.25 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.5610 [—] | [+0.3963, +0.7531] | 2414 / 10000 |
| FOCUS/vocal | 0.5 | S | Mel-SSIM | 28/28 · 140/140 | +0.0937 [+0.0769, +0.1107] | — | — |
| FOCUS/vocal | 0.5 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8334 [+0.5156, +1.2078] | — | — |
| FOCUS/vocal | 0.5 | S | Audiobox PQ | 28/28 · 140/140 | -0.0469 [-0.1109, +0.0207] | — | — |
| FOCUS/vocal | 0.5 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.0599 [-0.0908, -0.0302] | — | — |
| FOCUS/vocal | 0.5 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.0459 [-14.8981, -3.9533] | — | — |
| FOCUS/vocal | 0.5 | M1 | Audiobox PQ | 28/28 · 140/140 | -0.0320 [-0.1061, +0.0544] | — | — |
| FOCUS/vocal | 0.5 | DFT0 thực dụng | Mel-SSIM | 28/28 · 140/140 | +0.0888 [+0.0734, +0.1044] | — | — |
| FOCUS/vocal | 0.5 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +1.4797 [+1.2272, +1.7605] | — | — |
| FOCUS/vocal | 0.5 | DFT0 thực dụng | Audiobox PQ | 28/28 · 140/140 | +0.0516 [-0.0862, +0.1787] | — | — |
| FOCUS/vocal | 0.5 | IAD-S, w=0.5 | Mel-SSIM | 28/28 · 140/140 | +0.0839 [+0.0675, +0.1003] | — | — |
| FOCUS/vocal | 0.5 | IAD-S, w=0.5 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.7985 [+0.5394, +1.1237] | — | — |
| FOCUS/vocal | 0.5 | IAD-S, w=0.5 | Audiobox PQ | 28/28 · 140/140 | -0.0528 [-0.1520, +0.0421] | — | — |
| FOCUS/vocal | 0.5 | Blend, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0673 [—] | [+0.0413, +0.0862] | 435 / 10000 |
| FOCUS/vocal | 0.5 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.2504 [—] | [-0.0212, +0.5936] | 435 / 10000 |
| FOCUS/vocal | 0.5 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0855 [—] | [+0.0676, +0.1002] | 4690 / 10000 |
| FOCUS/vocal | 0.5 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8547 [—] | [+0.5523, +1.1289] | 4690 / 10000 |
| FOCUS/vocal | 0.75 | S | Mel-SSIM | 28/28 · 140/140 | +0.1253 [+0.1037, +0.1468] | — | — |
| FOCUS/vocal | 0.75 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8708 [+0.4910, +1.3035] | — | — |
| FOCUS/vocal | 0.75 | S | Audiobox PQ | 28/28 · 140/140 | -0.0838 [-0.1774, +0.0139] | — | — |
| FOCUS/vocal | 0.75 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.0283 [-0.0596, +0.0014] | — | — |
| FOCUS/vocal | 0.75 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.0085 [-14.8541, -3.9116] | — | — |
| FOCUS/vocal | 0.75 | M1 | Audiobox PQ | 28/28 · 140/140 | -0.0689 [-0.1487, +0.0261] | — | — |
| FOCUS/vocal | 0.75 | DFT0 thực dụng | Mel-SSIM | 28/28 · 140/140 | +0.1204 [+0.1006, +0.1403] | — | — |
| FOCUS/vocal | 0.75 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +1.5171 [+1.2141, +1.8494] | — | — |
| FOCUS/vocal | 0.75 | DFT0 thực dụng | Audiobox PQ | 28/28 · 140/140 | +0.0147 [-0.1487, +0.1691] | — | — |
| FOCUS/vocal | 0.75 | IAD-S, w=0.75 | Mel-SSIM | 28/28 · 140/140 | +0.1153 [+0.0942, +0.1362] | — | — |
| FOCUS/vocal | 0.75 | IAD-S, w=0.75 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8628 [+0.5580, +1.2226] | — | — |
| FOCUS/vocal | 0.75 | IAD-S, w=0.75 | Audiobox PQ | 28/28 · 140/140 | -0.0604 [-0.1929, +0.0716] | — | — |
| FOCUS/vocal | 0.75 | Blend, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0794 [—] | [+0.0495, +0.1071] | 229 / 10000 |
| FOCUS/vocal | 0.75 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.1024 [—] | [-0.2076, +0.4875] | 229 / 10000 |
| FOCUS/vocal | 0.75 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | Ngoài miền PQ | [+0.0932, +0.1350] | 6799 / 10000 |
| FOCUS/vocal | 0.75 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | Ngoài miền PQ | [+0.5314, +1.2050] | 6799 / 10000 |
| FOCUS/vocal | 1 | S | Mel-SSIM | 28/28 · 140/140 | +0.1405 [+0.1169, +0.1640] | — | — |
| FOCUS/vocal | 1 | S | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8279 [+0.3863, +1.3198] | — | — |
| FOCUS/vocal | 1 | S | Audiobox PQ | 28/28 · 140/140 | -0.1403 [-0.2501, -0.0272] | — | — |
| FOCUS/vocal | 1 | M1 | Mel-SSIM | 28/28 · 140/140 | -0.0131 [-0.0441, +0.0165] | — | — |
| FOCUS/vocal | 1 | M1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -9.0514 [-14.9019, -3.9473] | — | — |
| FOCUS/vocal | 1 | M1 | Audiobox PQ | 28/28 · 140/140 | -0.1254 [-0.2172, -0.0225] | — | — |
| FOCUS/vocal | 1 | DFT0 thực dụng | Mel-SSIM | 28/28 · 140/140 | +0.1356 [+0.1141, +0.1573] | — | — |
| FOCUS/vocal | 1 | DFT0 thực dụng | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +1.4741 [+1.1201, +1.8511] | — | — |
| FOCUS/vocal | 1 | DFT0 thực dụng | Audiobox PQ | 28/28 · 140/140 | -0.0418 [-0.2154, +0.1261] | — | — |
| FOCUS/vocal | 1 | IAD-S, w=1 | Mel-SSIM | 28/28 · 140/140 | +0.1333 [+0.1103, +0.1559] | — | — |
| FOCUS/vocal | 1 | IAD-S, w=1 | Multi-Mel-SNR (dB) | 28/28 · 140/140 | +0.8647 [+0.5222, +1.2592] | — | — |
| FOCUS/vocal | 1 | IAD-S, w=1 | Audiobox PQ | 28/28 · 140/140 | -0.0809 [-0.2259, +0.0674] | — | — |
| FOCUS/vocal | 1 | Blend, PQ khớp | Mel-SSIM | 28/28 · 140/140 | +0.0664 [—] | [+0.0351, +0.0949] | 3 / 10000 |
| FOCUS/vocal | 1 | Blend, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | -0.0987 [—] | [-0.5004, +0.3353] | 3 / 10000 |
| FOCUS/vocal | 1 | IAD-S, PQ khớp | Mel-SSIM | 28/28 · 140/140 | Ngoài miền PQ | [+0.1053, +0.1512] | 8639 / 10000 |
| FOCUS/vocal | 1 | IAD-S, PQ khớp | Multi-Mel-SNR (dB) | 28/28 · 140/140 | Ngoài miền PQ | [+0.4129, +1.2121] | 8639 / 10000 |

CI95 trên lượt có giao chỉ mô tả phần bootstrap còn ghép được khi thiếu giao. Số lượt thiếu giao chỉ áp dụng cho phép ghép PQ. [Hiệu ghép, độ phủ và miền PQ của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_paired.csv)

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
| FOCUS/vocal | 28 / 140 | 0 ≤ α < 0.23575 | [0.15167, 0.35371] |

[Miền α của C2 trên từng panel](../../outputs/lanes/c2/v34_blend_fidelity_intervals/alpha_intervals.csv) · [Biên và CI95 từ các nguồn đã áp mask FOCUS](../../outputs/lanes/c2/v34_focus_source_curves/alpha_intervals.csv)

## Sai số thuộc tính và chất lượng trên FOCUS

Mỗi ô là hiệu E3 trừ S [CI95 pointwise] và số nguồn quan sát. Sai số thuộc tính và KL nhỏ hơn là tốt hơn. Hàng KL và ViSQOL dùng hợp FOCUS/vocal. Đối với từng thuộc tính trong bảng này, C3 lấy lại các nguồn mang lỗi đơn tương ứng, giữ cố định số nguồn của loại đó trong mỗi lượt. M là biên lập kế hoạch của G1 theo đơn vị tương ứng.

| Phép so | Biên M | w=0 | w=0.25 | w=0.5 | w=0.75 | w=1 |
|---|---:|---:|---:|---:|---:|---:|
| KL thô | +0,0002743315 | -0.000000 [-0.000000, +0.000000] (n=28) | +0.000078 [+0.000038, +0.000120] (n=28) | +0.000312 [+0.000217, +0.000413] (n=28) | +0.000595 [+0.000433, +0.000775] (n=28) | +0.000825 [+0.000610, +0.001058] (n=28) |
| ViSQOL | −0,02 (cận dưới) | -0.0001 [-0.0001, -0.0000] (n=28) | +0.0890 [+0.0638, +0.1140] (n=28) | +0.1333 [+0.0938, +0.1727] (n=28) | +0.1325 [+0.0845, +0.1799] (n=28) | +0.1073 [+0.0513, +0.1618] (n=28) |
| dark | +0.001759 | +0.000000 [-0.000000, +0.000000] (n=8) | -0.000232 [-0.001474, +0.001038] (n=8) | -0.000662 [-0.004356, +0.002152] (n=8) | +0.000322 [-0.003468, +0.003595] (n=8) | -0.000184 [-0.001525, +0.000934] (n=8) |
| xband | +0.005076 | -0.000000 [-0.000000, +0.000000] (n=8) | +0.004317 [+0.000466, +0.011533] (n=8) | +0.007769 [+0.001540, +0.018740] (n=8) | +0.010884 [+0.002987, +0.023418] (n=8) | +0.014416 [+0.004510, +0.029207] (n=8) |
| comp | +0.002607 | +0.000000 [-0.000000, +0.000000] (n=5) | -0.001943 [-0.003256, -0.000543] (n=5) | -0.003147 [-0.006328, +0.000035] (n=5) | -0.004098 [-0.009761, +0.001566] (n=5) | -0.004717 [-0.012440, +0.003006] (n=5) |
| volume | +0.009284 | -0.000000 [-0.000000, +0.000000] (n=17) | -0.000594 [-0.001763, +0.000451] (n=17) | -0.001890 [-0.004698, +0.000761] (n=17) | -0.001947 [-0.006068, +0.002490] (n=17) | +0.001337 [-0.005311, +0.008395] (n=17) |

Biên áp dụng cho cận trên, riêng ViSQOL dùng cận dưới. Ô trống biểu thị phép đo còn thiếu. FAD-CLAP có bảng riêng. [Sai số thuộc tính của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_type_errors.csv) · [Các biên theo loại](../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv) · [Luật G1](../v33/G1_RULE.md)

## Đối chứng IAD-S trên xband đơn lỗi

Hiệu cùng w=0,25 là E3 đúng X trừ IAD-S trên cùng các nguồn và biến thể. Hai chỉ số fidelity tăng khi gần bản sạch hơn. Sai số cosin tăng khi thuộc tính phổ sai lệch nhiều hơn.

| Phép đo ở cùng w=0,25 | Nguồn / cặp | Hiệu [CI95 theo nguồn] |
|---|---:|---:|
| Mel-SSIM | 8 / 9 | +0.04945 [+0.03125, +0.06824] |
| Multi-Mel-SNR (dB) | 8 / 9 | +0.45643 [+0.02237, +1.00131] |
| Audiobox PQ | 8 / 9 | -0.00372 [-0.02519, +0.01816] |
| Sai số cosin xband | 8 / 9 | +0.00343 [+0.00050, +0.00860] |

[Hiệu cùng w của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_paired.csv) · [Sai số cosin theo mask đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/e3_type_errors.csv)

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

### Sai số cosin ở cùng PQ

E3 được so với sai số cosin **lớn nhất** của IAD-S trong các nghiệm khớp PQ. Hiệu dương nghĩa là E3 tái tạo phổ kém hơn IAD-S ở mọi nghiệm. Cả hai fidelity tăng khi Mel-SSIM và Multi-Mel-SNR đều cao hơn IAD-S ở mọi nghiệm. Điều kiện không kém hơn về xband của G1 so E3 với S.

| w E3 | Nguồn / cặp | Δ sai số cosin [CI95 trên lượt có giao] | Có giao / tổng | Cả hai fidelity tăng | Sai số tăng | Cả ba cùng tăng |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 8 / 9 | +0.003336 [+0.000351, +0.007620] | 8756 / 10000 | 8714 | 8737 | 8695 |
| 0.5 | 8 / 9 | +0.006832 [+0.001376, +0.013837] | 7701 / 10000 | 7275 | 7701 | 7275 |
| 0.75 | 8 / 9 | — [+0.002355, +0.013282] | 2109 / 10000 | 1925 | 2109 | 1925 |
| 1 | 8 / 9 | — [+0.003712, +0.017897] | 3396 / 10000 | 2692 | 3396 | 2692 |

[Sai số và fidelity trên cùng các lượt khớp IAD-S](../../outputs/lanes/c2/v34_xband_source_sensitivity/cosine_at_matched_pq.csv)

Ở w E3=0,25, hiệu ViSQOL so với IAD-S là +0.05430 MOS-LQO [CI95 -0.01292, +0.15345]. Trong 8756 lượt có giao, 8156 lượt có cả ba fidelity cao hơn. Trong đó 8138 lượt cũng có sai số cosin lớn hơn ở mọi nghiệm. [ViSQOL trên cùng các lượt nguồn](../../outputs/lanes/c2/v34_xband_source_sensitivity/cosine_visqol_at_matched_pq.csv)

### E3 trừ blend tại PQ của riêng các nguồn xband

C2 khớp blend với PQ của E3 w=0,25 trên các biến thể xband đơn. Mỗi CI95 dùng các lượt có giao. Hai fidelity trong cột cuối là Mel-SSIM và Multi-Mel-SNR.

| Lưới | Nguồn / cặp | PQ đích | α tại PQ đích | Metric | Hiệu [CI95] | Có giao / tổng | Hai fidelity tăng / có giao |
|---:|---:|---:|---:|---|---:|---:|---:|
| 11 | 8 / 9 | 8.00146 | 0.86447 | Mel-SSIM | -0.15948 [-0.20747, +0.05691] | 7832 / 10000 | 517 / 7832 |
| 11 | 8 / 9 | 8.00146 | 0.86447 | Multi-Mel-SNR (dB) | +2.36405 [-0.09428, +3.55101] | 7832 / 10000 | 517 / 7832 |
| 11 | 8 / 9 | 8.00146 | 0.86447 | ViSQOL | -0.01571 [-0.21297, +0.21260] | 7832 / 10000 | 517 / 7832 |
| 16 | 8 / 9 | 8.00146 | 0.86447 | Mel-SSIM | -0.15948 [-0.20747, +0.05743] | 7832 / 10000 | 515 / 7832 |
| 16 | 8 / 9 | 8.00146 | 0.86447 | Multi-Mel-SNR (dB) | +2.36405 [-0.10355, +3.55101] | 7832 / 10000 | 515 / 7832 |
| 16 | 8 / 9 | 8.00146 | 0.86447 | ViSQOL | — | 7832 / 10000 | 515 / 7832 |

[Hai lưới blend và cả năm mức w trên xband](../../outputs/lanes/c2/v34_xband_source_sensitivity/blend_matched_pq.csv)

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
| dark/xband | EQ trừ M1 | Audiobox PQ | 16/16 · 17/17 | -0.16790 | [-0.23485, -0.10938] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | ViSQOL | 16/16 · 17/17 | -0.23023 | [-0.30524, -0.15889] | Toàn bộ · 10000 |
| dark/xband | EQ trừ blend ở PQ khớp (16 mức) | Mel-SSIM | 16/16 · 17/17 | — | [+0.16066, +0.24330] | Có điều kiện · 39/10000 |
| dark/xband | EQ trừ blend ở PQ khớp (16 mức) | Multi-Mel-SNR (dB) | 16/16 · 17/17 | — | [-7.30632, -3.86647] | Có điều kiện · 39/10000 |
| dark | EQ trừ S | Sai số dark | 8/8 · 8/8 | +0.00481 | [-0.00220, +0.01170] | Toàn bộ · 10000 |
| dark | EQ trừ blend ở PQ khớp (16 mức) | Mel-SSIM | 8/8 · 8/8 | — | [+0.08277, +0.28276] | Có điều kiện · 656/10000 |
| dark | EQ trừ blend ở PQ khớp (16 mức) | Multi-Mel-SNR (dB) | 8/8 · 8/8 | — | [-12.97344, -2.56532] | Có điều kiện · 656/10000 |
| xband | EQ trừ S | Sai số cosin xband | 8/8 · 9/9 | +0.11611 | [+0.05460, +0.17873] | Toàn bộ · 10000 |
| xband | EQ trừ blend ở PQ khớp (16 mức) | Mel-SSIM | 8/8 · 9/9 | — | [+0.05989, +0.26960] | Có điều kiện · 93/10000 |
| xband | EQ trừ blend ở PQ khớp (16 mức) | Multi-Mel-SNR (dB) | 8/8 · 9/9 | — | [-4.68983, -1.37508] | Có điều kiện · 93/10000 |
| dark/xband | Điểm EQ | FAD-CLAP | 16/16 · 17/17 | +0.15450 | [+0.11557, +0.21099] | Toàn bộ · 10000 |
| dark/xband | EQ trừ S | FAD-CLAP | 16/16 · 17/17 | -0.30741 | [-0.39432, -0.22924] | Toàn bộ · 10000 |
| dark/xband | EQ trừ X | FAD-CLAP | 16/16 · 17/17 | +0.02160 | [-0.00515, +0.05235] | Toàn bộ · 10000 |
| dark/xband | EQ trừ M1 | FAD-CLAP | 16/16 · 17/17 | +0.06100 | [+0.03515, +0.09578] | Toàn bộ · 10000 |

[Điểm, hiệu ghép và miền PQ của EQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_eq_summary.csv) · [FAD-CLAP trên đúng nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_eq_fad.csv)

### E3 w=0,25 trừ DeepAFx-ST trên từng loại EQ

C2 so hai điểm vận hành đã đo. Xband có CI95 ghép trực tiếp theo nguồn. Với dark, C2 lấy hiệu của hai trung bình so với cùng S trên cùng tám nguồn. Hai CI95 riêng so với S được ghi trong CSV.

| Lỗi đơn | Nguồn / cặp | Metric | Hiệu E3 trừ EQ | CI95 ghép |
|---|---:|---|---:|---|
| xband | 8 / 9 | Audiobox PQ | +0.18097 | [+0.03404, +0.33921] |
| xband | 8 / 9 | Mel-SSIM | -0.16899 | [-0.21442, -0.11712] |
| xband | 8 / 9 | Multi-Mel-SNR (dB) | +4.07102 | [+2.54132, +5.25695] |
| xband | 8 / 9 | Sai số cosin xband | -0.11179 | [-0.17575, -0.05157] |
| dark | 8 / 8 | Audiobox PQ | +0.20519 | — |
| dark | 8 / 8 | Mel-SSIM | -0.17972 | — |
| dark | 8 / 8 | Multi-Mel-SNR (dB) | +7.07249 | — |
| dark | 8 / 8 | Sai số dark | -0.00505 | — |

[Số đo xband](../../outputs/lanes/c2/v34_focus_deepafx/xband_paired.csv) · [Số đo dark](../../outputs/lanes/c2/v34_focus_deepafx/dark_mean_contrasts.csv)

Khoảng cách stem đo trên các nguồn có giọng của từng lỗi đơn. Hiệu âm nghĩa là giọng tách từ DeepAFx-ST gần stem sạch hơn giọng tách từ E3.

| Lỗi | Bộ tách | Nguồn / cặp | Khoảng cách EQ trừ E3 w=0,25 [CI95] |
|---|---|---:|---:|
| dark | HTDemucs | 6 / 6 | -0.10433 [-0.37079, +0.15772] |
| dark | SCNet-small | 6 / 6 | -0.06412 [-0.28083, +0.17552] |
| dark | Mel-Band RoFormer | 6 / 6 | -0.05887 [-0.27351, +0.15447] |
| xband | HTDemucs | 3 / 3 | -0.10978 [-0.15926, -0.08023] |
| xband | SCNet-small | 3 / 3 | -0.10620 [-0.17649, -0.05661] |
| xband | Mel-Band RoFormer | 3 / 3 | -0.09496 [-0.11077, -0.07057] |

[So sánh stem trên các biến thể EQ có giọng](../../outputs/lanes/c2/v34_focus_deepafx/vocal_distance_complete.csv)

Trên toàn bộ các biến thể EQ có giọng, hiệu âm cho biết stem của EQ gần stem sạch hơn hệ tham chiếu.

| Bộ tách | Hệ tham chiếu | Nguồn / cặp | Khoảng cách EQ trừ tham chiếu [CI95] |
|---|---|---:|---:|
| HTDemucs | S | 9 / 9 | -0.20050 [-0.37855, -0.01675] |
| HTDemucs | M1 | 9 / 9 | +0.25061 [+0.08615, +0.40031] |
| SCNet-small | S | 9 / 9 | -0.19894 [-0.36627, -0.01835] |
| SCNet-small | M1 | 9 / 9 | +0.26081 [+0.08173, +0.42466] |
| Mel-Band RoFormer | S | 9 / 9 | -0.20613 [-0.37886, -0.02815] |
| Mel-Band RoFormer | M1 | 9 / 9 | +0.25051 [+0.08601, +0.39375] |

[Khoảng cách EQ trước S và M1 trên các nguồn có giọng](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint17-r1/vocal_focus_eq.csv)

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

Biên lập kế hoạch +0,02 áp dụng cho hiệu E3 trừ S trên hợp FOCUS/vocal. E3 w=0 dùng cùng renderer FLOAT với các mức w dương. S là tham chiếu PCM16. Các panel chồng lấn theo nguồn. Cột bản phối có giọng dùng embedding của cả bản phối. [FAD-CLAP của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/fad32.csv) · [Hai tham chiếu waveform tại w=0](../v33/PRECISION_AND_EXPORT.md)

Hàng cuối của hình lấy FAD của shuffle trừ FAD của E3 đúng X tại cùng w. Mỗi hàng dùng chung thang dọc giữa ba panel. [Hiệu FAD của phép hoán đổi](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-quality32-r2/fad32.csv)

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
