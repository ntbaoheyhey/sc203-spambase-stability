# Baseline DEV_FIT: giữ kết quả bất lợi và cohort riêng

POST tăng nhẹ điểm Audiobox PQ và giảm ViSQOL so với S trên bốn nguồn DEV_FIT ban đầu, 28 cặp. Mel-SSIM, LSD và KL cũng bất lợi. PQ tuyệt đối của POST là 7,38814 [CI95 6,45765 đến 8,15900], ViSQOL là 3,60673 [3,52080 đến 3,68778]. C3-v34-051 đã giao hai điểm và các hiệu cân đều theo nguồn. C3-v34-054 tính lại độc lập cả hai hiệu cùng CI95 từ điểm gốc. FAD của POST và 28 nguồn bổ sung còn mở. [K4 cho bản thảo](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-k4-r1/post_k4.csv) · [PQ và ViSQOL của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-complements-r1/post_summary.csv)

| Metric, POST − S | n nguồn / cặp | Delta [CI95] |
|---|---:|---|
| mel_ssim | 4 / 28 | -0.02665268 [-0.03321782; -0.01881347] |
| mmsnr | 4 / 28 | -0.2067321 [-0.4209877; 0.0193824] |
| lsd | 4 / 28 | 5.732565 [4.715449; 7.39682] |
| kl | 4 / 28 | 0.0002574524 [0.000102236; 0.0004126688] |
| Audiobox PQ | 4 / 28 | +0,01317 [+0,00137 đến +0,02424] |
| ViSQOL | 4 / 28 | −0,20421 [−0,27424 đến −0,12168] |

CI percentile theo nguồn, 10.000 draw/seed 20261120, pointwise và chỉ thăm dò. MMSNR CI cắt 0; không dùng bảng này để chọn baseline hoặc thay verdict gate. Giữ 320 bảng/604 dòng theo nguồn và 56 score bindings. Các bảng theo loại/nhóm/vocal giữ n/missingness; nhóm chồng lấn không tạo thêm quan sát độc lập.

Kết quả C3 pin `c1735e80fc69d4c74308a933b4131934afdfaf6b`, SHA `4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d`. [Receipt C1](../../outputs/v33/provenance/c3_post_summary_review_v33.json). C3-083 đã merge tại `e13cc9c9736822fb255baa57b610f8dde89d2e31`; các bản sao C4/C2 giữ nguyên số, lần lượt tích hợp tại `78dc204d333916fbe135e6b8ccbe2b58f8a8f10f` và `5959d6980cef1d3cb9b7d7006e0888dcc5043f16`.

BLEND/M1 cohort mới gồm 28 nguồn khác E2, 196 cặp và 2.352 waveform outputs; đã merge qua C4-104 tại `4224267178224a185547a56be66120d43dd39f8d`. Độ phủ metadata đủ 19 loại/5 nhóm, gồm 15 nguồn vocal/105 cặp và 13 nguồn instrumental/91 cặp. Các số này mô tả coverage, không phải metric quality hoặc chứng minh power. [Receipt C4 intake](../../outputs/v33/provenance/c4_devfit196_final_merge_intake_v33.json).

C3 sẽ ghép bảy shard fast vào summary riêng bằng trung bình đều nguồn và bootstrap cặp theo nguồn; không trung bình các shard means, không bootstrap 2.352 outputs như độc lập, không gộp với bốn nguồn E2 khi arm coverage chưa đồng nhất. Không thêm GPU reservation, chọn alpha hoặc tuyên bố Pareto từ continuation này.
