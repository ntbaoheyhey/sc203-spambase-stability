H-C1 ở w=0,50 phục hồi thêm lỗi giọng so với E3 tại cùng PQ bản phối trên 17 bài DEV_FIT có giọng (119 cặp). CI95 của HTDemucs và SCNet-small nằm trên 0. CI95 của Mel-Band RoFormer chứa 0. C3 đã tính lại sáu hiệu C1-153 từ PQ và khoảng cách từng biến thể trên Kaggle. Cả sáu hàng khớp với C2-161. [Sáu hàng K4](frozen_e3_stems_k4.csv)

| Bộ tách | ΔR ở cùng PQ, điểm phần trăm [CI95 có điều kiện] | ΔR ở cùng w=0,50, điểm phần trăm [CI95] |
|---|---:|---:|
| HTDemucs | +3,41 [+1,01 đến +5,75] | +3,09 [+1,36 đến +5,76] |
| SCNet-small | +2,78 [+1,36 đến +4,18] | +2,49 [+1,41 đến +3,91] |
| Mel-Band RoFormer | +2,50 [−0,79 đến +3,93] | +2,10 [+1,16 đến +3,39] |

Tại PQ bản phối 7,16587, đường E3 của panel gốc có nghiệm w=0,48858. Trong 10.000 lượt lấy lại nguồn, 9.993 lượt có giao PQ và 9.621 lượt cho cả ba stem H-C1 gần stem sạch hơn. Bảy lượt thiếu giao góp 0 thắng. Ở cùng w=0,50, cả ba stem gần sạch hơn trong 10.000/10.000 lượt. Ba hàng cùng w cũng khớp phép tính đã xuất từ batch giọng gốc. [Điểm cùng w](../sc203-c3-v34-vocal-hc1-prompt32-r1/vocal_paired.csv)

ΔR bằng 100 × [d(E3,C) − d(H-C1,C)] / [d(S,C) − sàn]. Mỗi lượt cân đều nguồn sau khi lấy trung bình bảy biến thể mỗi bài. Mỗi bộ tách dùng nghiệm PQ cho khoảng cách E3 nhỏ nhất. Mẫu số dương ở mọi lượt có giao. Seed là 20261120. Độ phục hồi được đo qua ba bộ tách trên các bài SonicMaster đã thấy khi huấn luyện. [Khoảng cách từng biến thể](../sc203-c3-v34-vocal-hc1-prompt32-r1/distances.jsonl)
