Khi thay X đích bằng X của một nguồn khác, E3 dịch output về phía nguồn cho và làm tăng sai số so với C đích ở cả bốn mức w dương trên 32 nguồn DEV_FIT. Ở w = 0, hai bản render cho cùng kết quả.

## Đối chứng IAD-shuffle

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
