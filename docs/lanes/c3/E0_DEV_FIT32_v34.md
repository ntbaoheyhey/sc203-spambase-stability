E0 cho mốc lập kế hoạch ban đầu **90 nguồn FOCUS đủ điều kiện** nếu chênh lệch PQ thật bằng 0 và phương sai của IAD so với blend tương đương phương sai thăm dò hiện có. Dữ liệu hiện tại chưa đủ để C1 mở G1.

Phép tính dùng hợp 28 nguồn DEV_FIT theo FOCUS 0096927e26. Trong mỗi nguồn vocal, lấy đủ bảy biến thể. Với nguồn khác, lấy đúng biến thể đơn dark/xband/comp/volume có hidden clipping bằng false. Mỗi nguồn chỉ góp một trung bình. Ở độ phủ hiện có, hiệu BLEND_02 − S cho paired SD Mel-SSIM 0,01495 và Multi-Mel-SNR 0,47861 dB (n=28). Paired SD PQ là 0,15102 (n=4). Hiệu này cho phương sai thay thế, trong khi endpoint G1 sẽ so IAD với blend ở cùng PQ. [Hiệu, số nguồn và hiệp phương sai](../../../outputs/lanes/c3/devfit32_v34/focus_covariance.csv)

| Giả định về PQ thật của IAD trừ blend | Khoảng cách tới biên NI −0,05 | n đạt 80% power cho riêng PQ |
|---|---:|---:|
| −0,025 | 0,025 | 350 |
| 0 | 0,050 | 90 |
| +0,025 | 0,075 | 42 |

Dùng kiểm t ghép một phía với phân phối t phi tâm, alpha 0,0125. Kịch bản thứ nhất vượt 256 nguồn DEV_GATE đủ điều kiện. Sai số giữa nguồn quyết định power. Cả 56 phép đo PQ lặp cùng waveform X hoặc S đều trùng nhau (bốn nguồn). Kiểm lặp đó chưa đo độ ổn định trên quần thể nguồn mới. [Bảng độ nhạy](../../../outputs/lanes/c3/devfit32_v34/focus_planning.csv) · [Hai lần đo Audiobox](../../../outputs/lanes/c3/devfit32_v34/pq_repeatability.csv)

Nếu dùng SD thay thế ở 28 nguồn và alpha 0,003125 cho một trong bốn kiểm superiority, n phát hiện true gap +0,03 Mel-SSIM hoặc +0,5 dB lần lượt là 7 và 16. Các n trên là cho từng kiểm. Điều kiện AND, sai số nội suy, các biên NI theo loại và bất định estimation ở n=4 chưa được quy thành joint power. Bảng khớp PQ trên FOCUS báo số draw ra ngoài từng đoạn cố định. Cần PQ của cả lưới trên 32 nguồn và waveform E3 ghép cặp để hoàn tất khuyến nghị G1. [Các đoạn nội suy](../../../outputs/lanes/c3/devfit32_v34/matched_pq.csv) · [Điểm tuyệt đối và chênh với C theo mask khóa](../../../outputs/lanes/c3/devfit32_v34/focus_scores.csv)

## Biên NI theo loại đã khóa

C1 giữ 90% phần cải thiện có căn cứ của S so với X. Sai số lấy từ scalar tương ứng của SonicMaster trên biến thể đơn không clipping ẩn.

| Loại | n nguồn | Trung bình err(X) − err(S) | CI95 | Biên NI |
|---|---:|---:|---:|---:|
| dark | 8 | 0.0508401 | [0.0175921, 0.0895101] | 0.00175921 |
| xband | 8 | 0.117311 | [0.0507621, 0.189626] | 0.00507621 |
| comp | 5 | 0.0503555 | [0.0260702, 0.0748349] | 0.00260702 |
| volume | 17 | 0.143477 | [0.0928376, 0.20099] | 0.00928376 |

Mỗi biên bằng 0 khi cận dưới không dương. Để qua safeguard tương ứng cần cận trên một phía của err(IAD) − err(S) dưới biên ấy. [Bảng nguồn và độ phân tán](../../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv)
