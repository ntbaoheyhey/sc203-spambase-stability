Ở cùng PQ trên FOCUS, ViSQOL của H-C1 w=0,50 cao hơn bản bỏ stem 0,03635 MOS-LQO và cao hơn bản bỏ nhãn 0,00349 MOS-LQO. Cả hai CI95 có điều kiện đều nằm trên 0. [Hiệu ghép, nghiệm w và số lượt hỗ trợ](matched_lsd_visqol.csv)

| Panel | Đối chứng | Bài/cặp đủ điểm | PQ đích | H-C1 trừ đối chứng, MOS-LQO [CI95] | Lượt có giao / 10.000 | Lượt hiệu dương / 10.000 |
|---|---|---:|---:|---:|---:|---:|
| DEV_FIT32 | Bỏ stem | 32/224 | 7,56636 | +0,02759 [+0,01768 đến +0,04129] | 9.966 | 9.966 |
| DEV_FIT32 | Bỏ nhãn | 32/224 | 7,56636 | +0,00481 [+0,00295 đến +0,00698] | 10.000 | 9.997 |
| FOCUS | Bỏ stem | 28/140 | 7,53381 | +0,03635 [+0,02380 đến +0,06000] | 9.537 | 9.537 |
| FOCUS | Bỏ nhãn | 28/140 | 7,53381 | +0,00349 [+0,00114 đến +0,00673] | 10.000 | 9.913 |
| Bản phối có giọng | Bỏ stem | 17/119 | 7,16587 | +0,03987 [+0,02900 đến +0,05688] | 9.751 | 9.751 |
| Bản phối có giọng | Bỏ nhãn | 17/119 | 7,16587 | +0,00456 [+0,00205 đến +0,00833] | 10.000 | 9.986 |

Từng bản bỏ stem và bỏ nhãn đều đủ ViSQOL ở năm mức w trên 32 bài/224 biến thể, 28/140 trên FOCUS và 17/119 trên bản phối có giọng. Mỗi bài được cân đều sau khi lấy trung bình các biến thể trong panel. Từng lượt bootstrap chọn ViSQOL cao nhất của đối chứng trên mọi đoạn có giao PQ. CI95 dùng các lượt có giao, seed 20261120. Sáu hiệu đều khớp phép nội suy độc lập từ điểm gốc. DEV_FIT gồm các bản thu SonicMaster đã thấy khi huấn luyện.

Bảng theo bài có 10.164 hàng. Mỗi hàng ghi panel, nguồn, arm, metric, số biến thể có điểm và số biến thể đủ điều kiện. Bảng xband có 198 hàng trên chín biến thể của tám bài. [Điểm theo bài](round_two_source_arm_metric.csv) · [Các biến thể xband](round_two_xband_variants.csv)
