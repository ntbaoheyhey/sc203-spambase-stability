Trên 17 bài DEV_FIT có giọng (119 cặp), thêm stem đầu vào khi giữ nhãn làm tăng phần phục hồi lỗi giọng ở cả ba bộ tách tại cùng PQ bản phối 7,16587. Khi thêm nhãn và giữ stem, cả ba CI95 ở cùng PQ chứa 0. C3 đã tính lại độc lập 12 hiệu riêng của C2-166 và ba hiệu chung của C2-167 từ bảng PQ và khoảng cách từng biến thể. Cả 15 hiệu, CI95 và các số đếm đều khớp. [12 hiệu trước từng ablation](frozen_ablation_stems_k4.csv) · [Ba hiệu và số lượt trước cả hai](frozen_ablation_stems_joint_k4.csv)

| So sánh | Đối chứng của bản đầy đủ w=0,50 | HTDemucs, ΔR [CI95] | SCNet-small, ΔR [CI95] | Mel-Band RoFormer, ΔR [CI95] | Lượt so được / 10.000 | Cả ba stem gần sạch hơn / 10.000 |
|---|---|---:|---:|---:|---:|---:|
| Cùng PQ | Bỏ stem | +5,15 [+2,81 đến +9,27] | +3,92 [+2,43 đến +6,73] | +4,75 [+3,02 đến +8,23] | 9.751 | 9.738 |
| Cùng w=0,50 | Bỏ stem | +2,34 [+0,60 đến +5,20] | +1,13 [+0,33 đến +2,38] | +1,15 [+0,35 đến +2,51] | 10.000 | 9.989 |
| Cùng PQ | Bỏ nhãn | −0,11 [−0,99 đến +0,20] | +0,04 [−0,33 đến +0,34] | −0,09 [−1,66 đến +0,33] | 10.000 | 1.972 |
| Cùng w=0,50 | Bỏ nhãn | +0,15 [−0,12 đến +0,42] | +0,18 [−0,05 đến +0,43] | +0,36 [+0,16 đến +0,62] | 10.000 | 8.188 |
| Cùng PQ trên giao chung | Mạnh hơn trong hai ablation | −0,11 [−0,73 đến +0,20] | +0,04 [−0,27 đến +0,33] | −0,09 [−1,15 đến +0,33] | 9.751 | 1.968 |

Đơn vị ΔR là điểm phần trăm. Với đối chứng A, ΔR bằng 100 × [d(A,C) − d(bản đầy đủ,C)] / [d(S,C) − sàn]. Từng bài lấy trung bình bảy biến thể trước khi cân đều bài. Cả hai ablation dùng chung 10.000 lượt lấy lại 17 bài, seed 20261120. Mẫu số phục hồi dương ở mọi lượt so được. CI95 cho so sánh cùng PQ dùng các lượt có giao.

Trên đường PQ trung bình, bản bỏ stem có nghiệm w=0,40423 và bản bỏ nhãn có nghiệm w=0,52385. Từng lượt xét mọi nghiệm, rồi chọn khoảng cách nhỏ nhất riêng cho từng bộ tách. Phép so chung chọn khoảng cách nhỏ hơn trong hai ablation cho từng bộ tách ở cùng lượt. Có 9.751 lượt giao cả hai, 249 lượt chỉ giao bản bỏ nhãn, 0 lượt chỉ giao bản bỏ stem và 0 lượt thiếu cả hai giao. Lượt thiếu giao góp 0 thắng trên mẫu số 10.000.

Đây là phép đo giọng qua bộ tách trên các bài SonicMaster đã thấy khi huấn luyện. Tất cả phép tính khoa học chạy trên Kaggle private. [Khoảng cách của bản đầy đủ](../sc203-c3-v34-vocal-hc1-prompt32-r1/distances.jsonl) · [Khoảng cách hai ablation](../sc203-c3-v34-vocal-ablations32-r1/distances.jsonl)
