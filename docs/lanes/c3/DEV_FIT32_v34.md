Blend α = 0,2 tăng fidelity so với S trên cả 32 nguồn DEV_FIT, còn phép so AudioBox PQ của lượt đầu chỉ có bốn nguồn E2.

| Hiệu blend α = 0,2 trừ S | Nguồn | Trung bình | CI95 theo nguồn |
|---|---:|---:|---:|
| Mel-SSIM | 32 | +0,0292 | [+0,0238, +0,0352] |
| Multi-Mel-SNR (dB) | 32 | +0,512 | [+0,350, +0,671] |
| Audiobox PQ | 4 | −0,132 | [−0,254, −0,035] |

Mỗi nguồn đóng góp một trung bình của các biến thể. CI95 pointwise dùng 10.000 draw, seed 20261120. Số nguồn nằm cạnh từng mean trong CSV. PQ n=4 của IAD là E2 dùng latent oracle. C_ORACLE_ROUNDTRIP cũng là điểm w=0 của đường E2. Cv_FLOAT là D(E(X)). C chưa có PQ ở lượt này nên các hiệu PQ so với sạch còn trống. DEV_FIT là nguồn SonicMaster đã thấy trong huấn luyện.

[Bảng baseline theo loại và nhóm](../../../outputs/lanes/c3/devfit32_v34/baseline_by_type.csv) · [Điểm tuyệt đối và CI theo arm](../../../outputs/lanes/c3/devfit32_v34/arm_summary.csv) · [Điểm theo nguồn](../../../outputs/lanes/c3/devfit32_v34/source_arm_metric.csv) · [Hiệu ghép cặp và SD](../../../outputs/lanes/c3/devfit32_v34/e0_baseline_spread.csv)

Trong bản đầu, type và group tính các nhãn chồng lấn. single_type yêu cầu một nhãn nhưng còn gồm năm biến thể có clipping ẩn. Quần thể C1 khóa tại 0096927e26 loại những hàng này khỏi panel loại đơn. Hai panel chỉ bằng nhau ở các loại không có hàng bị loại. Đường Pareto cùng PQ trên 32 nguồn và số nguồn G1 cần thêm kết quả.
