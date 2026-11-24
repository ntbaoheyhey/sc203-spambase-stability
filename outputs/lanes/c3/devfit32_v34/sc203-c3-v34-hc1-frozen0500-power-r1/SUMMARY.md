Trong kịch bản thiết kế của C1, prompt-vocal w=0,50 đạt power toàn luật 2,77% ở n=128 và 22,91% ở n=256. Cả năm cỡ mẫu có power dưới mục tiêu 80% theo phân bố nguồn DEV_FIT. Tại n=256, 9.991/10.000 lượt vượt cả bốn kiểm fidelity, 3.404 lượt qua thêm sáu kiểm NI đã có và 2.291 lượt qua đủ 12 điều kiện khi thêm ViSQOL và FAD-CLAP. [65 kịch bản toàn luật](joint_power.csv)

| Số nguồn mô phỏng | Qua bốn fidelity | Qua mười điều kiện trước | Qua đủ mười hai | Power toàn luật [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|
| 64 | 8.396 | 56 | 9 | 0,09% [0,05% đến 0,17%] |
| 90 | 9.154 | 162 | 47 | 0,47% [0,35% đến 0,62%] |
| 128 | 9.642 | 830 | 277 | 2,77% [2,47% đến 3,11%] |
| 192 | 9.923 | 1.982 | 1.055 | 10,55% [9,96% đến 11,17%] |
| 256 | 9.991 | 3.404 | 2.291 | 22,91% [22,10% đến 23,74%] |

Mỗi hàng dùng 10.000 lượt hiệu chuẩn và 10.000 lượt thử độc lập theo cùng phân bố 28 nguồn FOCUS, gồm 140 biến thể đã ghép trong nguồn. Giả định thiết kế là +0,03 Mel-SSIM và +0,5 dB Multi-Mel-SNR trước từng đối chứng, ΔPQ trước DFT0 bằng 0 và các chênh lệch bảo vệ bằng 0. Bốn phép superiority dùng Holm, tám phép NI dùng α một phía 0,0125. Mỗi lượt phải qua mọi điều kiện. Lượt thiếu giao PQ hoặc thiếu dữ liệu ở điều kiện cần xét vẫn nằm trong mẫu số. Khoảng Wilson mô tả sai số Monte Carlo có điều kiện trên phân bố FIT và bộ hiệu chuẩn. [Cận trên từng kịch bản đã giao](../sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv)

Cả 65 hàng khớp tử số của bốn và mười kiểm, mọi số lượt qua toàn luật đều nằm trong cận tương ứng. Bộ kết quả có 29 phần tử hiệp phương sai theo nguồn và 1.170 phần tử theo lượt. C2-147 khóa điểm vận hành tại 358a4e64bb. C1-143 giữ G1 đóng, DEV_GATE có 0 lần mở và 0 điểm. [Hiệp phương sai theo nguồn](frozen_focus_covariance.csv) · [Hiệp phương sai theo lượt](frozen_trial_covariance.csv)
