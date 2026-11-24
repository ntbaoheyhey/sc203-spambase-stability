C3 đã hiệu chuẩn đủ 75 kịch bản của hai phép so fidelity tại PQ khớp cho prompt-vocal. Ở w=0,50 và ΔPQ quan sát trên FIT, bộ hiệu chuẩn thiếu giao ở 2/10.000 lượt tại n=128 và 0 lượt tại n=256. Các cỡ n là giả định trên phân bố của 28 nguồn/140 cặp FOCUS. [Bảng hiệu chuẩn](matched_null_calibration.csv)

| w | n giả định | ΔPQ ứng viên trừ DFT0 | Thiếu giao trong bộ hiệu chuẩn / 10.000 | Thiếu giao trong bộ kiểm tra / 10.000 | Tỷ lệ bác bỏ ít nhất một giả thuyết blend dưới null [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|---:|
| 0,25 | 128 | +0,08789 | 100 | 83 | 0,00% [0,00% đến 0,04%] |
| 0,25 | 256 | +0,08789 | 5 | 8 | 0,84% [0,68% đến 1,04%] |
| 0,50 | 128 | +0,05127 | 2 | 1 | 1,02% [0,84% đến 1,24%] |
| 0,50 | 256 | +0,05127 | 0 | 0 | 1,08% [0,90% đến 1,30%] |

Mỗi kịch bản dùng hai bộ 10.000 lượt nguồn với seed 20261120, blend 16 mức và DFT0 cố định. CI95 Monte Carlo điều kiện trên bộ hiệu chuẩn. Để ước lượng power toàn luật G1, C3 còn cần ViSQOL và FAD trên chính ứng viên. DEV_GATE tiếp tục đóng.
