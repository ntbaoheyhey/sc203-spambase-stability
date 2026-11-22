Trong kịch bản thiết kế của C1, cả bốn mức w dương của E3 đều có xác suất qua toàn luật G1 dưới 80% ở cả năm cỡ mẫu đã thử. Ở w=0,25, xác suất là 12,81% [CI95 Monte Carlo 12,17% đến 13,48%] tại n=128 và 48,05% [47,07% đến 49,03%] tại n=256. C1-128 quyết định giữ DEV_GATE đóng cho E3 trong thiết kế này. Số lần mở là 0.

## Xác suất qua toàn luật G1

Mô phỏng lấy mẫu đều từ 28 nguồn/140 cặp FOCUS của DEV_FIT. Mỗi lần rút một nguồn dùng chung cho tất cả arm và endpoint, chia trọng số của nguồn cho các biến thể đủ điều kiện. C3 dựng lại đường blend 16 mức, giữ đối chứng DFT0 ở w=1 và tính lại FAD-CLAP trong từng lượt. Bốn kiểm superiority dùng Holm với α một phía 0,0125. Tám kiểm không kém hơn gồm PQ, ViSQOL, KL, FAD và bốn sai số dark, xband, comp, volume. Mỗi kịch bản có 10.000 lượt kiểm tra độc lập với 10.000 lượt hiệu chuẩn, seed 20261120. CI95 Wilson chỉ phản ánh sai số mô phỏng khi giữ cố định FIT và bộ hiệu chuẩn.

Kịch bản thiết kế quy định lợi ích +0,03 Mel-SSIM và +0,5 dB ở từng đối chứng, chênh PQ thật so với DFT0 bằng 0, các hiệu chất lượng và thuộc tính còn lại bằng 0. Phương sai và liên hệ giữa các endpoint lấy từ FIT tại từng w. Bốn hiệu fidelity là giả định lập kế hoạch cho bốn phép kiểm. C1-127 ghi nhận rằng blend và DFT0 có mức fidelity khác nhau ở cùng PQ.

| w của E3 | n=128, xác suất qua [CI95 MC] | n=256, xác suất qua [CI95 MC] |
|---:|---:|---:|
| 0, adapter tắt | 35,62% [34,69% đến 36,56%] | 81,17% [80,39% đến 81,92%] |
| 0,25 | 12,81% [12,17% đến 13,48%] | 48,05% [47,07% đến 49,03%] |
| 0,50 | 0,73% [0,58% đến 0,92%] | 19,70% [18,93% đến 20,49%] |
| 0,75 | 0,11% [0,06% đến 0,20%] | 6,02% [5,57% đến 6,50%] |
| 1,00 | 0,36% [0,26% đến 0,50%] | 4,01% [3,64% đến 4,41%] |

Ở w=0, con số 81,17% dùng độ phân tán của arm tắt và giả định sẵn các lợi ích fidelity dương. Khi dùng chính các hiệu đo trên FIT của arm tắt, n=256 có 0/10.000 lượt qua. Ở w=0,25, giữ kịch bản thiết kế và thử n=64, 90, 192 cho xác suất lần lượt 1,56%, 4,08% và 29,48%. [Toàn bộ 325 kịch bản trên Kaggle](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv)

### Độ nhạy với các hiệu thật

| Kịch bản ở w=0,25 | n=128, xác suất qua [CI95 MC] | n=256, xác suất qua [CI95 MC] |
|---|---:|---:|
| Fidelity bằng nửa thiết kế, ΔPQ và hiệu guard bằng 0 | 5,08% [4,67% đến 5,53%] | 30,81% [29,91% đến 31,72%] |
| Fidelity thiết kế, ΔPQ = −0,025, hiệu guard còn lại bằng 0 | 2,47% [2,18% đến 2,79%] | 14,33% [13,66% đến 15,03%] |
| Fidelity thiết kế, ΔPQ = 0, các hiệu guard còn lại theo FIT | 2,05% [1,79% đến 2,35%] | 5,52% [5,09% đến 5,98%] |
| Fidelity, PQ và các hiệu guard đều theo FIT | 0,00% [0,00% đến 0,04%] | 8,42% [7,89% đến 8,98%] |

Cả 325 hàng đều có đủ điểm và embedding đầu vào. Đường trung bình có giao cho cả 75 tổ hợp w, n và PQ giả định. Ở w=0,25 với ΔPQ quan sát, có 280/10.000 lượt kiểm tra thiếu giao tại n=128 và 37 tại n=256. Với ΔPQ thật bằng 0, cả hai cỡ mẫu có đủ giao. Mọi xác suất toàn luật tại n=128 và 256 đều nằm dưới hoặc bằng trần bảy điều kiện NI của kịch bản tương ứng (130 phép đối chiếu). [Bảy điều kiện NI](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-guard-power-r3/e0_scalar_guard_power.csv) · [Độ phủ của nghiệm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-matched-null16-r1/matched_null_calibration.csv)

Power của toàn bộ cơ cấu DEV_GATE còn chưa xác định. Trong 256 nguồn đủ nhãn, 25 nguồn thuộc tổ hợp vắng ở FIT và 123 nguồn thuộc tổ hợp chỉ có một đại diện FIT. Bảng mô phỏng áp dụng cho phân bố thực nghiệm cân đều của 28 nguồn SonicMaster đã thấy khi huấn luyện. C2 quyết định điểm vận hành và C1 quyết định cỡ mẫu cùng luật mở cổng. G1 hiện ở DRAFT với 0 điểm gate. [Số nguồn theo tổ hợp nhãn](../../../outputs/lanes/c3/devfit32_v34/e0_label_profile_support.csv)

## Hiệu chuẩn phép ghép PQ trong mô phỏng toàn luật

Trên FOCUS 28 nguồn/140 cặp DEV_FIT, C3 dựng lại mọi giao trên lưới blend 16 mức cho từng lượt. PQ trung bình của blend trải từ 7,10253 đến 7,58096. Ở w=0,25, PQ đích của E3 là 7,57027 khi giữ chênh PQ quan sát so với DFT0 w=1, giảm xuống 7,48254 khi giả định ΔPQ thật bằng 0 và 7,45754 khi giả định −0,025. Cả 75 tổ hợp w, n và ΔPQ đều có giao tại đường trung bình.

| n mô phỏng | ΔPQ giả định của E3 so với DFT0 | Lượt thiếu giao, hiệu chuẩn / kiểm tra (mỗi bộ 10.000) | p nhỏ nhất của mỗi kiểm blend | Bác bỏ nhầm ít nhất một trong hai giả thuyết blend [CI95 Monte Carlo] |
|---:|---|---:|---:|---:|
| 128 | 0 | 0 / 0 | 0,00010 | 1,53% [1,31% đến 1,79%] |
| 128 | −0,025 | 0 / 0 | 0,00010 | 1,83% [1,59% đến 2,11%] |
| 128 | +0,08773 (trung bình FIT) | 299 / 280 | 0,03000 | 0,00% [0,00% đến 0,04%] |
| 256 | 0 | 0 / 0 | 0,00010 | 1,18% [0,99% đến 1,41%] |
| 256 | −0,025 | 0 / 0 | 0,00010 | 1,34% [1,13% đến 1,58%] |
| 256 | +0,08773 (trung bình FIT) | 49 / 37 | 0,00500 | 0,13% [0,08% đến 0,22%] |

Cả hai hiệu fidelity thật tại PQ khớp được đặt bằng 0 để đo tần suất bác bỏ nhầm. Hai kiểm DFT0 được giả định đủ mạnh để qua hai bước đầu của Holm. Khi đó kiểm blend đầu tiên phải đạt p ≤ 0,00625. Mỗi lượt mất giao trong bộ hiệu chuẩn được tính vào đuôi bất lợi của cả hai p. Với 299 lượt mất giao trên 10.000 ở n=128, ngay cả hiệu fidelity rất lớn cũng chỉ cho p ≥ 0,029997. Ở n=256, 49 lượt mất giao cho p ≥ 0,0049995. Các lượt kiểm tra thiếu giao đều được tính vào mẫu số và không thể bác bỏ.

Ở ΔPQ thật bằng 0 và n=128, tỷ lệ 1,53% cao hơn mốc 1,25% trong hai bộ lượt đã dùng. CI95 Wilson chỉ tính dao động của 10.000 lượt kiểm tra khi giữ cố định bộ hiệu chuẩn, 28 nguồn FIT và seed 20261120. Việc suy sang một bộ hiệu chuẩn khác hoặc toàn bộ cơ cấu nhãn DEV_GATE cần thêm giả định. Phép thử này chẩn đoán hai kiểm fidelity tại PQ khớp. Mô phỏng GO còn áp cả hai kiểm DFT0 và tám điều kiện không kém hơn. [75 kịch bản và số lượt](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-matched-null16-r1/matched_null_calibration.csv)

## Miền PQ trên đủ nguồn

Trên DEV_FIT32 và FOCUS, PQ trung bình của E3 nằm giữa PQ của S và X ở cả năm w. C3 lấy lại cùng nguồn cho ba arm trong mỗi draw, cân đều nguồn sau khi lấy trung bình các biến thể đủ điều kiện. Phép đếm dùng cả hai thứ tự của S và X, kể cả khi bằng đầu mút. Với mỗi draw đã nằm giữa hai đầu, đường nối các α theo thứ tự sẽ có ít nhất một đoạn giao. Các draw còn lại vẫn có thể giao ở nội điểm.

| w | Số draw nằm giữa S và X, DEV_FIT32 (32 nguồn / 224 cặp) | Số draw nằm giữa S và X, FOCUS (28 nguồn / 140 cặp) |
|---:|---:|---:|
| 0,00 | 7.562 / 10.000 | 7.037 / 10.000 |
| 0,25 | 9.032 / 10.000 | 7.619 / 10.000 |
| 0,50 | 9.860 / 10.000 | 9.162 / 10.000 |
| 0,75 | 9.935 / 10.000 | 9.520 / 10.000 |
| 1,00 | 9.992 / 10.000 | 9.915 / 10.000 |

Ở w=1, tám draw trên DEV_FIT32 và 85 draw trên FOCUS có PQ của E3 cao hơn cả hai đầu. Không có draw nào bằng đầu mút trong dữ liệu lần này. Lưới đủ 11 điểm hiện có 12 nguồn trên mỗi panel (84 cặp DEV_FIT, 55 cặp FOCUS), nên số draw chỉ giao ở nội điểm và số không giao được để trống cho toàn cohort. Các số đếm mô tả miền PQ trong 10.000 draw với seed 20261120. Tính hiệu fidelity cần hai giá trị fidelity ở đoạn giao. [Đếm theo từng chiều và độ phủ của lưới](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

Đã tính hiệp phương sai ghép của E3 trừ S trên FOCUS cho Mel-SSIM, Multi-Mel-SNR, PQ và KL. Mỗi ma trận 4 × 4 dùng cùng 28 nguồn và cùng 140 cặp. Ở w=1, phương sai của hiệu PQ là 0,096207 điểm². Các khối có ViSQOL và DFT0 sẽ bổ sung khi có đủ hàng ghép. [Năm ma trận hiệp phương sai](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_focus_covariance.csv)

Trên riêng 12 nguồn đã có đủ lưới, tại w=1 có 9.999/10.000 lượt giao trên 84 cặp và 9.779/10.000 trên 55 cặp FOCUS. Trong cả hai trường hợp, CI95 có điều kiện của hiệu Multi-Mel-SNR chứa 0. Các số đếm này và cận dưới trên toàn cohort dùng hai tập lấy mẫu khác nhau. [Kết quả theo quần thể thực có đủ lưới](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv)

### Vai trò của các điểm α ở giữa trên 12 nguồn

Trên 84 cặp của 12 nguồn đủ lưới, ở cả năm mức w, mọi lượt ghép được đều đã nằm giữa PQ của S và X. Mỗi lượt có giao cho đúng một α. Khi giới hạn cùng 12 nguồn vào 55 cặp FOCUS, các điểm α ở giữa khôi phục thêm lượt có giao. Ở w=0,25, có 25 lượt như vậy, đưa độ phủ lên 9.248/10.000. Ở w=1, có thêm 17 lượt, đưa độ phủ lên 9.779/10.000.

| w | Nằm giữa S/X | Chỉ giao nhờ nội điểm | Không giao | Ít nhất hai α có thể khớp | SE có điều kiện, Mel-SSIM | SE có điều kiện, dB |
|---:|---:|---:|---:|---:|---:|---:|
| 0,00 | 6.320 | 251 | 3.429 | 253 | 0,01135 | 0,1296 |
| 0,25 | 9.223 | 25 | 752 | 39 | 0,01248 | 0,1780 |
| 0,50 | 9.446 | 32 | 522 | 36 | 0,01254 | 0,2023 |
| 0,75 | 9.143 | 8 | 849 | 9 | 0,01756 | 0,2559 |
| 1,00 | 9.762 | 17 | 221 | 23 | 0,02432 | 0,3144 |

Ba cột đầu sau w chia hết 10.000 lượt. Cột nhiều α đếm riêng các lượt có ít nhất hai nghiệm α khác nhau. Một nghiệm đúng tại nút chung của hai đoạn kề chỉ tính một lần. Cả hai panel đều có 0 lượt đích trùng đoạn phẳng. SE là độ lệch chuẩn của hiệu fidelity trong các lượt có giao, dùng cùng nguồn và dựng lại đường trong mỗi lượt. [Bảng hỗ trợ cho cả hai panel](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_pq_support.csv) · [Sai số chuẩn và CI95 của hiệu ghép](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv)

## Các sai số của E3 đã đo trên DEV_FIT

Trên FOCUS (28 nguồn, 140 cặp), KL thô của E3 trừ S là +0,000595 [0,000433 đến 0,000775] ở w=0,75 và +0,000825 [0,000610 đến 0,001058] ở w=1. Trên các biến thể đơn của xband, sai số cosin trung bình tăng theo w và đạt +0,01442 [0,00451 đến 0,02921] ở w=1. Bảng ghi hiệu sai số E3 trừ S và CI95 pointwise từ 10.000 draw theo nguồn, seed 20261120. Các biên vận hành dùng cho cận một phía của phép thử đã định ở G1. [Điểm ghép cho từng lỗi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv) · [Kiểm lại các số dùng trong bản thảo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv)

| w | dark (8 nguồn, 8 cặp) | xband (8 nguồn, 9 cặp) | comp (5 nguồn, 7 cặp) | volume (17 nguồn, 18 cặp) |
|---:|---:|---:|---:|---:|
| 0,00 | 5,2e−09 [−5,3e−09 đến 2e−08] | −7,1e−08 [−2,6e−07 đến 3,7e−08] | 7,5e−10 [−2,5e−08 đến 3e−08] | −1,2e−07 [−4,1e−07 đến 4,3e−08] |
| 0,25 | −0,00023 [−0,00147 đến 0,00104] | 0,00432 [0,00047 đến 0,01153] | −0,00194 [−0,00326 đến −0,00054] | −0,00059 [−0,00176 đến 0,00045] |
| 0,50 | −0,00066 [−0,00436 đến 0,00215] | 0,00777 [0,00154 đến 0,01874] | −0,00315 [−0,00633 đến 0,00003] | −0,00189 [−0,00470 đến 0,00076] |
| 0,75 | 0,00032 [−0,00347 đến 0,00360] | 0,01088 [0,00299 đến 0,02342] | −0,00410 [−0,00976 đến 0,00157] | −0,00195 [−0,00607 đến 0,00249] |
| 1,00 | −0,00018 [−0,00152 đến 0,00093] | 0,01442 [0,00451 đến 0,02921] | −0,00472 [−0,01244 đến 0,00301] | 0,00134 [−0,00531 đến 0,00840] |
| Biên trên | 0,00176 | 0,00508 | 0,00261 | 0,00928 |

## Xác suất qua đồng thời bảy điều kiện không kém hơn

Ở w=0,25, khi giả định mọi hiệu thật bằng 0 và lấy mẫu đều theo cơ cấu DEV_FIT, xác suất qua cả bảy điều kiện là 33,31% với 128 nguồn và 72,52% với 256 nguồn. Đây là trần cho xác suất GO trong cùng kịch bản. GO còn yêu cầu giao PQ với blend, bốn phép kiểm fidelity và FAD.

C3 dùng 28 nguồn FOCUS/140 cặp, giữ cùng một nguồn cho các arm và endpoint trong mỗi lượt. Bảy điều kiện gồm PQ của E3 so với DFT0 w=1, ViSQOL, KL thô và bốn sai số loại của E3 so với S. Mỗi lượt ước lượng lại trung bình của từng loại trên các nguồn đủ điều kiện. Phép kiểm dùng α một phía 0,0125. Hai bộ 10.000 lượt dành cho hiệu chuẩn và mô phỏng, seed 20261120. Khoảng trong bảng là CI95 Wilson cho sai số Monte Carlo khi giữ cố định dữ liệu FIT và bộ lượt hiệu chuẩn.

| w | Giả định cho sáu hiệu so với S, ΔPQ so với DFT0 bằng 0 | n=128, xác suất qua cả bảy [CI95 MC] | n=256, xác suất qua cả bảy [CI95 MC] |
|---:|---|---:|---:|
| 0,25 | Tất cả bằng 0 | 33,31% [32,39% đến 34,24%] | 72,52% [71,64% đến 73,39%] |
| 0,25 | Dùng các trung bình đã đo trên FIT | 2,43% [2,15% đến 2,75%] | 5,60% [5,17% đến 6,07%] |
| 0,50 | Tất cả bằng 0 | 1,04% [0,86% đến 1,26%] | 23,57% [22,75% đến 24,41%] |
| 0,50 | Chỉ KL dùng trung bình FIT, năm hiệu còn lại bằng 0 | 0/10.000 [0% đến 0,0384%] | 0/10.000 [0% đến 0,0384%] |

Ở w=0,25 với các trung bình so S lấy từ FIT, hiệu sai số xband là +0,00432, gần biên +0,00508. Xác suất qua riêng xband là 7,06% và 8,47% ở hai cỡ mẫu. Riêng PQ đạt 45,24% và 73,62% trong mô phỏng thực nghiệm. C1-118 dùng mô hình t ghép cho phép tính riêng PQ. Cơ cấu nhãn của DEV_GATE và các endpoint còn lại cần được xét trong mô phỏng toàn luật. G1 vẫn ở DRAFT. [Đủ 70 hàng theo w, cỡ mẫu, giả định và từng điều kiện](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-guard-power-r3/e0_scalar_guard_power.csv)

## Kịch bản PQ ban đầu

Mốc 90 nguồn trong kịch bản ban đầu áp dụng riêng cho PQ với các giả định dưới đây.

Phép tính dùng hợp 28 nguồn DEV_FIT theo FOCUS 0096927e26. Trong mỗi nguồn vocal, lấy đủ bảy biến thể. Với nguồn khác, lấy đúng biến thể đơn dark/xband/comp/volume có hidden clipping bằng false. Mỗi nguồn chỉ góp một trung bình. Ở độ phủ hiện có, hiệu BLEND_02 − S cho paired SD Mel-SSIM 0,01495 và Multi-Mel-SNR 0,47861 dB (n=28). Paired SD PQ là 0,15102 (n=4). Hiệu này cho phương sai thay thế, trong khi endpoint G1 sẽ so IAD với blend ở cùng PQ. [Hiệu, số nguồn và hiệp phương sai](../../../outputs/lanes/c3/devfit32_v34/focus_covariance.csv)

| Giả định về PQ thật của IAD trừ blend | Khoảng cách tới biên NI −0,05 | n đạt 80% power cho riêng PQ |
|---|---:|---:|
| −0,025 | 0,025 | 350 |
| 0 | 0,050 | 90 |
| +0,025 | 0,075 | 42 |

Dùng kiểm t ghép một phía với phân phối t phi tâm, alpha 0,0125. Kịch bản thứ nhất vượt 256 nguồn DEV_GATE đủ điều kiện. Sai số giữa nguồn quyết định power. Cả 56 phép đo PQ lặp cùng waveform X hoặc S đều trùng nhau (bốn nguồn). Kiểm lặp đó chưa đo độ ổn định trên quần thể nguồn mới. [Bảng độ nhạy](../../../outputs/lanes/c3/devfit32_v34/focus_planning.csv) · [Hai lần đo Audiobox](../../../outputs/lanes/c3/devfit32_v34/pq_repeatability.csv)

Nếu dùng SD thay thế ở 28 nguồn và alpha 0,003125 cho một trong bốn kiểm superiority, n phát hiện true gap +0,03 Mel-SSIM hoặc +0,5 dB lần lượt là 7 và 16. Các n trên là cho từng kiểm. Điều kiện AND, sai số nội suy, các biên NI theo loại và bất định estimation ở n=4 chưa được quy thành joint power. Bảng khớp PQ trên FOCUS báo số draw ra ngoài từng đoạn cố định. Hiện E3 có đủ năm w trên 32 nguồn. Để hoàn tất khuyến nghị G1 cần PQ của cả lưới blend, DFT0 thực dụng và các safeguard ghép cặp. [Các đoạn nội suy](../../../outputs/lanes/c3/devfit32_v34/matched_pq.csv) · [Điểm tuyệt đối và chênh với C theo mask khóa](../../../outputs/lanes/c3/devfit32_v34/focus_scores.csv)

## Biên NI theo loại đã khóa

C1 giữ 90% phần cải thiện có căn cứ của S so với X. Sai số lấy từ scalar tương ứng của SonicMaster trên biến thể đơn không clipping ẩn.

| Loại | n nguồn | Trung bình err(X) − err(S) | CI95 | Biên NI |
|---|---:|---:|---:|---:|
| dark | 8 | 0.0508401 | [0.0175921, 0.0895101] | 0.00175921 |
| xband | 8 | 0.117311 | [0.0507621, 0.189626] | 0.00507621 |
| comp | 5 | 0.0503555 | [0.0260702, 0.0748349] | 0.00260702 |
| volume | 17 | 0.143477 | [0.0928376, 0.20099] | 0.00928376 |

Mỗi biên bằng 0 khi cận dưới không dương. Để qua safeguard tương ứng cần cận trên một phía của err(IAD) − err(S) dưới biên ấy. [Bảng nguồn và độ phân tán](../../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv)

## Power của các phép so chính

Mốc 90 cho riêng PQ chưa đủ căn cứ để mở G1. Lấy bốn nguồn E2 làm phân phối thử trên đúng mask FOCUS và lấy lại nguồn cho mỗi thí nghiệm mô phỏng. Trong 10.000 lần, dựng lại mọi đoạn blend, ghép IAD với DFT0 và áp Holm cho bốn kiểm fidelity một phía ở alpha sự kiện 0,0125. Kịch bản w=1 giả định hiệu thật +0,03 Mel-SSIM và +0,5 dB trước cả hai đối chứng, cùng PQ thật bằng DFT0. Với n dự kiến 90/128/256, xác suất vượt bốn kiểm fidelity và có giao PQ là 26,89%/65,32%/99,05%. Khi thêm PQ NI so DFT0 với biên −0,05, xác suất còn 0,62%/5,40%/17,89%. MCSE ở n=256 khoảng 0,38 điểm phần trăm. Phương sai và quan hệ giữa endpoints đến từ bốn nguồn oracle. Chưa có ViSQOL, KL, FAD và bốn safeguard theo loại trong xác suất này. C3 đề nghị giữ nguyên 256 nguồn đủ điều kiện, tiếp tục giữ mở việc chọn n tới khi đủ dữ liệu thực dụng cho toàn bộ luật G1. [Bảng kịch bản, giả định và số draw ngoài support](../../../outputs/lanes/c3/devfit32_v34/matched_power.csv)

## Độ phủ nhãn khi mô phỏng hai panel 128 nguồn

Trong 256 nguồn DEV_GATE đủ điều kiện ở commit khóa FOCUS, 25 nguồn thuộc tám tổ hợp nhãn vắng ở DEV_FIT32. Thêm 123 nguồn thuộc bảy tổ hợp chỉ có một nguồn đại diện ở DEV_FIT32. Có 108 nguồn còn lại thuộc tám tổ hợp có ít nhất hai nguồn đại diện. Bảng đếm trên toàn manifest, theo bốn cờ lỗi đơn đủ điều kiện và cờ vocal của nguồn. [Số nguồn theo 23 tổ hợp nhãn](../../../outputs/lanes/c3/devfit32_v34/e0_label_profile_support.csv)

C1-109 đưa ra một phương án cân bằng số lượng giữa hai panel, mỗi panel 128 nguồn. Khi chia từng tổ hợp thành hai nửa chênh tối đa một nguồn, mỗi panel chứa ít nhất 10 và nhiều nhất 15 nguồn thuộc các tổ hợp vắng ở DEV_FIT32. Đây là cận từ riêng các số đếm trong từng tổ hợp. Lấy mẫu lại trong một tổ hợp chỉ có một nguồn sẽ luôn trả cùng quan sát DEV_FIT. Khi mô phỏng toàn luật, lấy mẫu đều từ 28 nguồn FOCUS của DEV_FIT và mô phỏng theo thành phần nhãn của DEV_GATE có hai phân phối nguồn khác nhau. Muốn ước lượng power cho cách chia của C1 cần nêu rõ giả định về các hiệu ở những tổ hợp thiếu dữ liệu. C1 còn cân nhắc cỡ mẫu và số sự kiện. C3 sẽ pin seed và danh tính nguồn sau khi C1 chốt thiết kế.

C1-111 xét cả các ràng buộc biên của hai panel. Trong 18 cách chia thỏa điều kiện, mỗi panel có 11–14 nguồn thuộc tổ hợp vắng ở FIT và 73–75 nguồn thuộc tổ hợp có tối đa một đại diện. DEV_FIT có 0 nguồn cùng mang hai cờ dark/xband hoặc xband/comp, trong khi DEV_GATE lần lượt có 7 và 15. Kết quả joint_power.csv dùng trọng số đều của 28 nguồn FOCUS/vocal DEV_FIT. Với trọng số theo nhãn, phần đích có đại diện là 231/256 nguồn và phân tán của ô đơn còn phụ thuộc mô hình vay mượn. Power toàn cơ cấu DEV_GATE hiện chưa xác định từ phân phối thực nghiệm FIT. [Phạm vi mô phỏng theo luật C1](../../v33/G1_RULE.md#độ-phủ-dev_fit-khi-ước-lượng-power-cho-dev_gate)

## Lưới blend đã khóa và đối chứng IAD-S

C1-113 yêu cầu hai kết quả DEV_FIT riêng. Lưới ban đầu có 11 mức α. C4 đã khóa thêm 0,05, 0,15, 0,25, 0,35 và 0,45 trước khi chấm năm mức này. C3 dùng tọa độ α thật trên từng đoạn. Mỗi lượt lấy mẫu lại nguồn dựng lại cả đường, xét mọi điểm giao với PQ đích và lấy fidelity cao nhất của đối chứng riêng cho Mel-SSIM và Multi-Mel-SNR. Một đoạn nằm ngang tại đích giữ cả khoảng α. Bảng e3_blend_crossings.csv ghi các nghiệm của đường trung bình. Tại notebook tổng hợp, e3_blend_draw_roots.npz giữ hai cận nghiệm của từng đoạn trong từng lượt lấy mẫu, cùng thứ tự nguồn và seed. Hai lưới có bảng và số nguồn riêng.

Theo C1-114, phép khảo sát vai trò của X dùng một tập nguồn có đủ E3, mọi điểm blend và đủ năm w của IAD-S. Với mỗi nguồn, C3 lấy đúng biến thể theo mask trước khi tính trung bình. e3_joint_controls.csv đếm lượt có giao cả hai đường, chỉ blend, chỉ IAD-S hoặc thiếu cả hai. Trong lượt có cả hai, hiệu bảo thủ của từng fidelity là hiệu nhỏ hơn giữa E3 trừ blend và E3 trừ IAD-S. Cột conditional_lo/hi dùng các lượt đủ giao. Hiệu ở đường trung bình chỉ xác định khi cả hai đối chứng có giao tại đích. e3_joint_control_crossings.csv ghi từng nghiệm α và w trên tập nguồn chung. C2-119 dùng focus_source_arm_metric.csv với n_variants là số biến thể theo mask và n_eligible là số biến thể đã có điểm cho ô đó.

Đối chứng DFT0_SONIC dùng w=1. e3_dft0_pq_covariance.csv ghép E3 từng w với DFT0 trên toàn DEV_FIT32 và hợp FOCUS/vocal, báo hai phương sai PQ, hiệp phương sai, SD và CI95 của hiệu theo nguồn. Mô phỏng toàn luật dùng lưới 16 mức. Số nguồn G1 và điểm vận hành vẫn do C1 quyết định. [Luật E0 và G1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/5ced51154b1296bd30c8ea45df2fad43dfc6b19c/docs/v33/G1_RULE.md)

Theo C1-115, cùng các lượt mô phỏng nguồn trên FOCUS, C3 xét ba giả định về chất lượng. Lần lượt, hiệu thật bằng 0 cho mọi safeguard, chỉ KL bằng hiệu đã đo trên FIT, và toàn bộ safeguard bằng các hiệu đã đo. Mỗi giả định giữ dấu của ViSQOL, KL, bốn sai số theo loại và FAD. Kịch bản cắm các ước lượng FIT vào toàn luật còn dùng PQ và bốn hiệu fidelity thực đo, mỗi đối chứng có hiệu riêng. Cả bốn cách tính đều dùng độ phân tán của 28 nguồn FIT. Chúng cho thấy mức nhạy của power với giả định về hiệu thật. Power theo toàn cơ cấu 256 nguồn GATE vẫn chưa xác định.

## Độ phân tán của PQ giữa E3 và DFT0 thực dụng

Trên FOCUS, SD ghép của PQ(E3) − PQ(DFT0) tăng từ 0,29220 ở w=0,25 lên 0,47078 ở w=1. Ở w=0,25, PQ chênh +0,08773 [CI95 −0,02695 đến 0,18534] trên 28 nguồn/140 cặp. Phương sai PQ của E3 và DFT0 lần lượt là 0,47975 và 0,46368, với hiệp phương sai 0,42903. Trên toàn bộ 32 nguồn/224 cặp, cùng w có SD 0,27517 và hiệp phương sai 0,40586. Các SD đo sau khi lấy trung bình đúng biến thể trong mỗi nguồn. Cỡ mẫu G1 còn phụ thuộc phép so với lưới blend 16 mức và xác suất qua đồng thời các điều kiện chất lượng. [Cả năm w trên hai panel](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_dft0_pq_covariance.csv)

Trên 12 nguồn thực dụng có đủ lưới 11 mức và DFT0, C3 có thể ước lượng độ nhạy cho bốn phép so fidelity và một điều kiện PQ. Ở w=0,25, giả định E3 hơn cả hai đối chứng 0,03 Mel và 0,5 dB, với hiệu PQ E3 trừ DFT0 thật bằng 0. Với n mô phỏng 128 và 256, cả 10.000 lượt đều có giao và qua bốn phép so fidelity theo Holm. Khi thêm điều kiện PQ NI, tỷ lệ qua còn 31,28% và 53,07% (sai số chuẩn Monte Carlo 0,46 và 0,50 điểm phần trăm). Nếu hiệu PQ thật bằng −0,025, tỷ lệ tương ứng là 9,32% và 14,05%. Lượt pilot này giữ tọa độ E3 và miền blend theo 12 nguồn/55 cặp FIT, với độ phân tán của hiệu PQ lấy từ cùng các nguồn. ViSQOL, KL, FAD và bốn điều kiện theo loại chưa tham gia. Định cỡ G1 dùng toàn luật và lưới 16 mức. [Kịch bản power trên 12 nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/matched_power.csv)

## Điều kiện PQ trên 231 nguồn có tổ hợp nhãn xuất hiện trong FIT

Ở w=0,25, nếu ΔPQ thật bằng 0 thì cả ba giả định về phương sai trong ô đơn đều cần trên 231 nguồn để riêng PQ đạt power 80%. Trong 256 nguồn GATE đủ điều kiện, 231 nguồn thuộc 15 ô đã thấy trên 28 nguồn FIT. Có 123 trong 231 nguồn thuộc bảy ô mà FIT chỉ có một đại diện. SD gộp của ΔPQ trong các ô có lặp là 0,36730 với 13 bậc tự do. Tâm từng ô được giữ bằng trung bình FIT, sau khi cân trọng số theo số nguồn GATE có đại diện. Tâm hỗn hợp là +0,12273 điểm PQ.

| SD giả định trong ô đơn | SD ΔPQ theo cơ cấu có đại diện | Power tại n=128 | Power tại n=231 | n mô hình cho 80% |
|---|---:|---:|---:|---:|
| 0 | 0,29098 | 37,6% | 63,9% | 325 |
| 1 lần SD gộp | 0,39561 | 20,5% | 37,0% | 598 |
| 2 lần SD gộp | 0,60993 | 9,3% | 15,8% | 1.417 |

Bảng giữ ΔPQ thật bằng 0 và xét biên −0,05 với α một phía 0,0125. Khi SD ô đơn bằng SD gộp và n=128, giả định ΔPQ thật bằng −0,025 cho power 6,3%, còn giả định bằng tâm có trọng số +0,12273 cho 99,6%. Mô hình dùng kiểm t một phía với hai mômen của hỗn hợp nguồn độc lập. Độ tập trung của các trọng số FIT tương ứng 12,16 nguồn. Tất cả xác suất trong bảng là giá trị có điều kiện theo mô hình. Có 25 nguồn thuộc ô chưa có đại diện. Hiệu và độ phân tán ở các ô này, cũng như power của toàn luật G1, còn chưa xác định. [120 kịch bản](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-pq-profile-power-r1/dft0_pq_power.csv) · [Số nguồn, mean và CI95 ở từng ô có lặp](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-pq-profile-power-r1/dft0_pq_profiles.csv)

## C1-148 · ứng viên vòng hai ở w=0,50

C2-147 trừ DFT0 w=1 đạt +0,05127 PQ khi cân đều 28 nguồn FOCUS, CI95 [−0,08226 đến +0,17339]. Tái trọng số theo 15 tổ hợp nhãn của 231/256 nguồn cho +0,12736. Giả định SD trong ô đơn bằng 0, 1 hoặc 2 lần SD gộp cho power ở n=231 lần lượt 33,83%, 21,79% và 11,01% nếu ΔPQ thật bằng 0. K4 khớp 24 hàng của một phép NI. Quyết định toàn luật vẫn là C1-143. [Kết quả theo ô, các giả định và khoảng có điều kiện](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/SUMMARY.md)

## E0 toàn luật của C2-147 ở w=0,50

Sau khi có đủ ViSQOL và CLAP, 65/65 kịch bản tái hiện số lượt qua bốn fidelity và mười điều kiện trước đó. Ở n=128, 277/10.000 lượt thiết kế qua đủ 12 điều kiện, power 2,77% [CI95 MC 2,47% đến 3,11%]. Ở n=256 có 2.291/10.000 lượt, 22,91% [22,10% đến 23,74%]. Các giả định và toàn bộ năm cỡ mẫu nằm trong bảng kết quả. C1-143 giữ G1 đóng. [E0 vòng hai trên FOCUS](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/SUMMARY.md)
