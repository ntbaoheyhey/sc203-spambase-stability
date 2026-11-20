Trên 32 nguồn DEV_FIT, E3 ở w = 1 tăng Mel-SSIM và Multi-Mel-SNR so với S, đồng thời giảm Audiobox PQ. Ở cùng PQ với blend, bốn nguồn có đủ lưới cho hiệu dương trên cả hai thước đo tại w = 1. Phép so trên đủ 32 nguồn còn thiếu PQ của các mức α ở giữa.

## E3 thực dụng trên DEV_FIT32

| w | Nguồn / cặp | Audiobox PQ | Mel-SSIM | Multi-Mel-SNR (dB) | LSD | KL thô |
|---:|---:|---:|---:|---:|---:|---:|
| 0,00 | 32 / 224 | 7,636 [7,391 đến 7,840] | 0,630 [0,608 đến 0,653] | 5,37 [4,74 đến 5,98] | 15,09 [14,43 đến 15,81] | 0,000633 [0,000540 đến 0,000740] |
| 0,25 | 32 / 224 | 7,619 [7,375 đến 7,826] | 0,679 [0,658 đến 0,700] | 5,95 [5,33 đến 6,54] | 13,14 [12,58 đến 13,77] | 0,000723 [0,000617 đến 0,000843] |
| 0,50 | 32 / 224 | 7,570 [7,327 đến 7,784] | 0,733 [0,714 đến 0,751] | 6,14 [5,54 đến 6,73] | 11,81 [11,30 đến 12,39] | 0,000902 [0,000784 đến 0,001034] |
| 0,75 | 32 / 224 | 7,523 [7,277 đến 7,746] | 0,763 [0,744 đến 0,780] | 6,11 [5,51 đến 6,70] | 11,17 [10,67 đến 11,75] | 0,001135 [0,000991 đến 0,001291] |
| 1,00 | 32 / 224 | 7,468 [7,215 đến 7,700] | 0,775 [0,756 đến 0,792] | 6,00 [5,39 đến 6,60] | 10,90 [10,39 đến 11,50] | 0,001322 [0,001146 đến 0,001516] |

Mỗi ô ghi trung bình và CI95 pointwise từ 10.000 lần lấy mẫu theo nguồn, seed 20261120. Mỗi nguồn đóng góp trung bình của bảy biến thể. Đây là các nguồn SonicMaster đã thấy khi huấn luyện. [Bảng theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/source_arm_metric.csv) · [Mọi arm và metric theo cohort](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/arm_summary.csv)

Trên FOCUS (28 nguồn, 140 cặp), ở w = 0,25, hiệu E3 trừ S là +0,0429 Mel-SSIM [0,0350 đến 0,0509], +0,581 dB [0,381 đến 0,821] và −0,0107 PQ [−0,0402 đến +0,0180]. Ở w = 1, các hiệu tương ứng là +0,1405 [0,1169 đến 0,1640], +0,828 dB [0,386 đến 1,320] và −0,1403 [−0,2501 đến −0,0272]. KL thô tăng +0,000825 [0,000610 đến 0,001058] ở w = 1, so với biên lập kế hoạch +0,00027433. Trong nhóm chỉ có lỗi xband (8 nguồn, 9 cặp), lỗi cosin ở w = 1 tăng +0,01442 [0,00451 đến 0,02921] so với S. Đây là CI95 thăm dò. [Các hiệu ghép từng w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv) · [Sai số theo loại lỗi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv) · [Biên theo loại đã ấn định](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/focus_type_margins.csv)

C3 đã kiểm lại 21 ước lượng và các cận CI95 mà C1 yêu cầu cho bản thảo từ điểm gốc theo biến thể. Cả 15 tọa độ của đường E3, ba hiệu w=1 trừ S trên toàn tập, hai hiệu KL trên FOCUS và hiệu lỗi cosin xband đơn đều khớp. Sai khác lớn nhất là 8,88 × 10⁻¹⁶. Trên tám nguồn xband đơn, lỗi cosin tuyệt đối của E3 w=1 là 0,02369 [0,00836 đến 0,04718]. [Bảng kiểm độc lập và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv)

**Blend tại PQ khớp.** Trên bốn nguồn có đủ 11 điểm blend (28 cặp), PQ đích ở w = 1 là 7,0720. E3 trừ blend đạt +0,08678 Mel-SSIM [0,02799 đến 0,13583] và +0,977 dB [0,282 đến 1,886]. Trong FOCUS của cùng bốn nguồn (18 cặp), PQ đích là 7,0818, các hiệu là +0,08083 [0,02438 đến 0,14594] và +1,073 dB [0,638 đến 2,647]. Cả 10.000 lần lấy mẫu đều có giao ở w = 1. Với w = 0 / 0,25 / 0,50 / 0,75 / 1, số lần thiếu giao trên 28 cặp là 3.266 / 1.865 / 197 / 0 / 0, còn trên 18 cặp FOCUS là 6.756 / 369 / 0 / 47 / 0. Từng lần lấy mẫu dùng cùng nguồn cho cả hai đường và chọn fidelity cao nhất của các đoạn α kề nhau có giao cho từng endpoint. Điểm E3 dùng latent dự đoán. Các mốc PQ này chỉ đại diện cho bốn nguồn có đủ lưới. [Bảng miền PQ, độ phủ và khoảng có điều kiện](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv)

Trên 28 nguồn FOCUS, FAD-CLAP của E3 ở w = 0,25 thấp hơn S 0,0560 đơn vị. Ở w = 1, CI95 của hiệu E3 trừ S kéo tới +0,0359 và bao gồm mức xấu đi vượt biên +0,02 đang dùng để lập kế hoạch G1.

## FAD-CLAP của E3 thực dụng

Bảng ghi FAD của E3 trừ FAD của S. Giá trị âm đồng nghĩa với phân phối embedding E3 gần phân phối sạch hơn theo FAD. Mỗi nguồn có trọng số bằng nhau, chia đều cho các biến thể đủ điều kiện của nguồn. Trong mỗi draw C3 tính lại cả hai FAD, rồi lấy hiệu. CI95 pointwise dùng 10.000 draw theo nguồn, seed 20261120. Cột vocal dùng embedding của bản phối có giọng hát.

| w | DEV_FIT32, 32 nguồn/224 cặp [CI95] | FOCUS, 28 nguồn/140 cặp [CI95] | Vocal, 17 nguồn/119 cặp [CI95] |
|---:|---:|---:|---:|
| 0,00 | −0,0513 [−0,0760 đến −0,0254] | −0,0519 [−0,0772 đến −0,0218] | −0,0388 [−0,0697 đến 0,0035] |
| 0,25 | −0,0441 [−0,0721 đến −0,0164] | −0,0560 [−0,1037 đến −0,0155] | −0,0238 [−0,0550 đến 0,0142] |
| 0,50 | −0,0376 [−0,0603 đến −0,0098] | −0,0480 [−0,0908 đến −0,0094] | −0,0180 [−0,0446 đến 0,0189] |
| 0,75 | −0,0189 [−0,0365 đến 0,0061] | −0,0290 [−0,0587 đến 0,0007] | −0,0033 [−0,0269 đến 0,0279] |
| 1,00 | 0,0167 [−0,0020 đến 0,0430] | 0,0023 [−0,0300 đến 0,0359] | 0,0285 [−0,0013 đến 0,0635] |

Ở w = 0, E3 tắt adapter và xuất FLOAT từ các latent chunk đã pin. Bảng dùng tham chiếu S WAV PCM16 của giao thức C3. Chênh lệch giữa hai bản ở w = 0 đã có trước khi tăng w. Dữ liệu DEV_FIT gồm các nguồn SonicMaster đã thấy. Các khoảng trên cung cấp bằng chứng thăm dò cho C1; quyết định cổng cần panel đã khóa. [Bảng FAD tuyệt đối và ghép với tham chiếu](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

**FAD khi bật adapter.** C3 tính lại từ embedding gốc bằng SVD, dùng cùng nguồn ở hai vế. Cả 15 hiệu so với S cùng các cận CI95 khớp bảng đã giao, sai khác tối đa 2,24 × 10⁻¹⁵. Bảng dưới lấy E3 w=0 làm mốc cho cả bốn mức w dương. Trên FOCUS, CI95 ở w=0,25 bao gồm 0. Ở w=1, FAD tăng so với khi tắt adapter trên cả ba panel. Mỗi hàng đủ 10.000 draw, CI95 pointwise. Cột vocal đo bản phối chứa giọng hát. [Cả 27 phép so và độ phủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv)

| w | DEV_FIT32, 32 nguồn / 224 cặp | FOCUS, 28 nguồn / 140 cặp | Bản phối vocal, 17 nguồn / 119 cặp |
|---:|---:|---:|---:|
| 0,25 | +0,00724 [−0,00317 đến +0,01814] | −0,00407 [−0,03970 đến +0,01790] | +0,01497 [+0,00014 đến +0,03059] |
| 0,50 | +0,01372 [−0,00000 đến +0,03209] | +0,00391 [−0,02765 đến +0,02867] | +0,02075 [−0,00352 đến +0,04800] |
| 0,75 | +0,03241 [+0,01260 đến +0,05853] | +0,02296 [−0,00604 đến +0,05084] | +0,03550 [−0,00103 đến +0,07235] |
| 1,00 | +0,06800 [+0,03632 đến +0,10691] | +0,05421 [+0,00785 đến +0,09867] | +0,06732 [+0,00981 đến +0,12374] |

**Chẩn đoán CLAP theo cách xuất waveform.** Trong cùng một lần nạp HTSAT, E3 off và S PCM16 cho kết quả rất gần nhau ở clip có sai khác PCM lớn nhất mà C2 báo. Ở clip có khoảng cách embedding cũ lớn nhất trong 224 cặp, thay S FLOAT bằng S PCM16 làm L2 tăng đến 0,48212. Hai lần đọc S PCM16 có đầu vào lượng tử hóa và vector đầu ra trùng nhau ở cả hai clip.

| Clip chẩn đoán (mỗi hàng một nguồn) | Số mẫu int16 khác, off so S FLOAT / PCM16 | L2 off so S FLOAT / PCM16 | L2 S FLOAT so PCM16 | L2 vector cũ so trích lại, off / PCM16 |
|---|---:|---:|---:|---:|
| 1683638_deg7, C2 chọn theo PCM | 6.238 / 718.643 | 0,0000382 / 0,000535 | 0,000555 | 0 / 0,000000967 |
| 1656490_deg6, L2 cũ cao nhất | 1.835 / 719.180 | 0,003396 / 0,479833 | 0,482116 | 0 / 0 |

Mỗi lần so đếm trên 1.440.000 mẫu đi vào HTSAT, gồm ba cửa sổ mono ở 48 kHz. Ở 1656490_deg6, mô hình tái hiện đúng L2 đã lưu giữa off và S PCM16. Hai clip được chọn có chủ đích trên DEV_FIT nên kết quả chỉ mô tả từng clip. Mức thay đổi FAD của cả panel khi bật adapter nằm ở bảng so với E3 off phía trên. [Số mẫu theo cửa sổ, vector trích lại và phép lặp S](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-clap-export-probe-r1/clap_probe.csv)

## Đối chứng IAD-shuffle

Khi thay X đích bằng X của một nguồn khác, E3 dịch output về phía nguồn cho và làm tăng sai số so với C đích ở cả bốn mức w dương trên 32 nguồn DEV_FIT. Ở w = 0, hai bản render cho cùng kết quả.

C3 đã chấm đủ 224 cặp ở năm mức w, tổng cộng 1.120 phép so. Mỗi cặp dùng cùng checkpoint E3 và latent dự đoán của clip đích. Hệ số chiếu có dấu đo thành phần của thay đổi output dọc theo X cho trừ X đích. Hai cột MSE lấy shuffle trừ E3 đúng X. CI95 pointwise dùng 10.000 draw theo nguồn, seed 20261120, giữ cố định hoán vị nguồn cho seed 20333.

| w | Nguồn | Hệ số chiếu [CI95] | ΔMSE tới X cho [CI95] | ΔMSE tới C đích [CI95] |
|---:|---:|---:|---:|---:|
| 0 | 32 | 0 [0 đến 0] | 0 [0 đến 0] | 0 [0 đến 0] |
| 0,25 | 32 | 0,177 [0,107 đến 0,272] | −0,01218 [−0,01504 đến −0,00954] | 0,00132 [0,00051 đến 0,00225] |
| 0,50 | 32 | 0,355 [0,206 đến 0,562] | −0,02296 [−0,02807 đến −0,01820] | 0,00270 [0,00143 đến 0,00420] |
| 0,75 | 32 | 0,526 [0,288 đến 0,858] | −0,03113 [−0,03775 đến −0,02489] | 0,00427 [0,00263 đến 0,00625] |
| 1,00 | 32 | 0,671 [0,342 đến 1,132] | −0,03585 [−0,04325 đến −0,02880] | 0,00600 [0,00395 đến 0,00846] |

Ở w = 1, MSE tuyệt đối tới X cho là 0,06704 [0,05587 đến 0,07828] khi dùng X cho và 0,10289 [0,08545 đến 0,12067] khi dùng X đích, trên 32 nguồn. Hệ số chiếu là 0,935 [0,317 đến 2,095] trong hợp FOCUS (28 nguồn, 140 cặp) và 0,393 [0,281 đến 0,540] trên các bản phối có vocal (17 nguồn, 119 cặp). Cả 1.120 mẫu số đều dương. Các nguồn DEV_FIT đã có trong dữ liệu huấn luyện của SonicMaster. Phép đo giọng hát tách bằng ba separator và so sánh blend tại PQ khớp được báo riêng khi có kết quả. [Bảng đầy đủ cho năm w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_summary.csv) · [Giá trị theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_sources.csv) · [Kết quả theo biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_variants.csv)

C3 đã tính K4 từ CSV gốc của 1.120 phép so theo yêu cầu C1-099. Cả 15 tổ hợp của ba contrast và năm w đều khớp về n, trung bình và hai đầu CI95. Sai khác tuyệt đối lớn nhất trên 45 giá trị là 2,22 × 10⁻¹⁶. Riêng ΔMSE tới X cho được dựng lại từ hai MSE tuyệt đối ở từng biến thể. [Bảng K4 theo w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv)

## PQ của bốn tham chiếu

Trên 32 nguồn DEV_FIT, Audiobox PQ của S thấp hơn C trung bình 0,228 điểm (CI95 −0,418 đến −0,097).

| Phiên bản | Nguồn | PQ trung bình | CI95 theo nguồn |
|---|---:|---:|---:|
| C sạch | 32 | 7,864 | [7,683, 8,010] |
| X | 32 | 7,049 | [6,784, 7,299] |
| Cv của X | 32 | 6,970 | [6,674, 7,248] |
| S | 32 | 7,636 | [7,391, 7,840] |

Cả bốn phiên bản có PQ trên 224 cặp. PQ của M1, blend ở các alpha giữa hai đầu mút và IAD oracle trong lượt này vẫn có bốn nguồn. Các hiệu S − C, Cv_FLOAT − C và X − C dùng cùng hàng trong từng nguồn. [Bảng baseline 19 loại và 5 nhóm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/baseline_by_type.csv) · [Mean, CI95 và n theo arm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/arm_summary.csv) · [Điểm theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/source_arm_metric.csv)

## Các hiệu ghép với S và kiểm E2

| Hiệu blend α = 0,2 trừ S | Nguồn | Trung bình | CI95 theo nguồn |
|---|---:|---:|---:|
| Mel-SSIM | 32 | +0,0292 | [+0,0238, +0,0352] |
| Multi-Mel-SNR (dB) | 32 | +0,512 | [+0,350, +0,671] |
| Audiobox PQ | 4 | −0,132 | [−0,254, −0,035] |

Mỗi nguồn đóng góp một trung bình của các biến thể. CI95 pointwise dùng 10.000 draw, seed 20261120. Số nguồn nằm cạnh từng mean trong CSV. PQ n=4 của IAD là E2 dùng latent oracle. C_ORACLE_ROUNDTRIP cũng là điểm w=0 của đường E2. Cv_FLOAT là D(E(X)). Lượt K4 E2 dùng bốn nguồn. Bảng tham chiếu ở trên bổ sung PQ so với C sạch trên cả 32 nguồn. DEV_FIT là nguồn SonicMaster đã thấy trong huấn luyện.

[Bảng baseline theo loại và nhóm](../../../outputs/lanes/c3/devfit32_v34/baseline_by_type.csv) · [Điểm tuyệt đối và CI theo arm](../../../outputs/lanes/c3/devfit32_v34/arm_summary.csv) · [Điểm theo nguồn](../../../outputs/lanes/c3/devfit32_v34/source_arm_metric.csv) · [Hiệu ghép cặp và SD](../../../outputs/lanes/c3/devfit32_v34/e0_baseline_spread.csv)

Trong bản đầu, type và group tính các nhãn chồng lấn. single_type yêu cầu một nhãn nhưng còn gồm năm biến thể có clipping ẩn. Quần thể C1 khóa tại 0096927e26 loại những hàng này khỏi panel loại đơn. Hai panel chỉ bằng nhau ở các loại không có hàng bị loại. Đường Pareto cùng PQ trên 32 nguồn và số nguồn G1 cần thêm kết quả.

K4 dựng lại đường blend trong mỗi draw trên bốn nguồn E2. Với w=1, hiệu ở PQ khớp là +0,06221 Mel-SSIM [0,01442, 0,10074] và +4,8343 dB Multi-Mel-SNR [2,7741, 7,3379]. Cả 10.000 draw đều có giao. Với w=0,50 và 0,75, lần lượt 1.239 và 34 draw thiếu giao. CSV ghi riêng khoảng có điều kiện trên các draw có giao. [K4 E2 ghép lại từ điểm gốc](../../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)

FAD-CLAP trên bốn nguồn E2 là mô tả cohort nhỏ. Thiết kế chính dùng đủ 28 biến thể và lặp vector sạch cho đúng biến thể. FAD của S là 0,4499 [0,3543, 0,5497]. Hiệu Cv_FLOAT trừ S là +0,3114 [0,0738, 0,5776]. C3 khôi phục các functional đã lưu từ job trước. [Điểm và hai phân tích độ nhạy](../../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv)
