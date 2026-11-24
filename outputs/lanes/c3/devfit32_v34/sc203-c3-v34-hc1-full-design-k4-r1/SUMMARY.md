C3 đã tính lại độc lập cả năm hàng thiết kế E0 của H-C1 w=0,50. Ở n=256, có 2.291/10.000 lượt qua đủ 12 điều kiện, tương ứng power 22,91% [CI95 Monte Carlo 22,10% đến 23,74%]. Cả năm số đếm toàn luật, các khoảng Wilson và số đếm qua bốn và mười điều kiện đều khớp. [Năm hàng K4](frozen_full_design_k4.csv)

| Số nguồn mô phỏng | Qua bốn điều kiện fidelity | Qua mười điều kiện | Qua đủ 12 điều kiện | Power toàn luật [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|
| 64 | 8.396 | 56 | 9 | 0,09% [0,05% đến 0,17%] |
| 90 | 9.154 | 162 | 47 | 0,47% [0,35% đến 0,62%] |
| 128 | 9.642 | 830 | 277 | 2,77% [2,47% đến 3,11%] |
| 192 | 9.923 | 1.982 | 1.055 | 10,55% [9,96% đến 11,17%] |
| 256 | 9.991 | 3.404 | 2.291 | 22,91% [22,10% đến 23,74%] |

Mỗi hàng dùng phân bố của 28 nguồn/140 cặp FOCUS trên DEV_FIT, với 10.000 lượt hiệu chuẩn và 10.000 lượt thử, seed 20261120. Kịch bản giả định hiệu thật +0,03 Mel-SSIM và +0,5 dB Multi-Mel-SNR so với mỗi đối chứng. Chênh PQ với DFT0 và các chênh lệch dùng cho điều kiện bảo vệ đều bằng 0. C3 dùng hạng nguyên để kiểm ngưỡng và SVD từ vector CLAP gốc để tính lại FAD trên Kaggle. CI95 mô tả độ bất định Monte Carlo của từng kịch bản thiết kế. Theo C1-143, DEV_GATE vẫn có 0 lần mở và 0 điểm. [Kết quả E0 của cả 65 kịch bản](../sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv)
