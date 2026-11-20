# Baseline DEV_FIT: giữ kết quả bất lợi và cohort riêng

POST làm giảm Mel-SSIM và làm xấu LSD/raw KL trên bốn nguồn đã chấm; chưa có PQ/FAD để kết luận về đánh đổi fidelity–quality. C1 kiểm metadata nguồn và bảng C3 đã tính trên Kaggle, không tính lại metric hoặc bootstrap trên Mac.

| Metric, POST − S | n nguồn / cặp | Delta [CI95] |
|---|---:|---|
| mel_ssim | 4 / 28 | -0.02665268 [-0.03321782; -0.01881347] |
| mmsnr | 4 / 28 | -0.2067321 [-0.4209877; 0.0193824] |
| lsd | 4 / 28 | 5.732565 [4.715449; 7.39682] |
| kl | 4 / 28 | 0.0002574524 [0.000102236; 0.0004126688] |

CI percentile theo nguồn, 10.000 draw/seed 20261120, pointwise và chỉ thăm dò. MMSNR CI cắt 0; không dùng bảng này để chọn baseline hoặc thay verdict gate. Giữ 320 bảng/604 dòng theo nguồn và 56 score bindings. Các bảng theo loại/nhóm/vocal giữ n/missingness; nhóm chồng lấn không tạo thêm quan sát độc lập.

Kết quả C3 pin `c1735e80fc69d4c74308a933b4131934afdfaf6b`, SHA `4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d`. [Receipt C1](../../outputs/v33/provenance/c3_post_summary_review_v33.json). C3-083 đã merge tại `e13cc9c9736822fb255baa57b610f8dde89d2e31`; các bản sao C4/C2 giữ nguyên số, lần lượt tích hợp tại `78dc204d333916fbe135e6b8ccbe2b58f8a8f10f` và `5959d6980cef1d3cb9b7d7006e0888dcc5043f16`.

BLEND/M1 cohort mới gồm 28 nguồn khác E2, 196 cặp và 2.352 waveform outputs; đã merge qua C4-104 tại `4224267178224a185547a56be66120d43dd39f8d`. Độ phủ metadata đủ 19 loại/5 nhóm, gồm 15 nguồn vocal/105 cặp và 13 nguồn instrumental/91 cặp. Các số này mô tả coverage, không phải metric quality hoặc chứng minh power. [Receipt C4 intake](../../outputs/v33/provenance/c4_devfit196_final_merge_intake_v33.json).

C3 sẽ ghép bảy shard fast vào summary riêng bằng trung bình đều nguồn và bootstrap cặp theo nguồn; không trung bình các shard means, không bootstrap 2.352 outputs như độc lập, không gộp với bốn nguồn E2 khi arm coverage chưa đồng nhất. Không thêm GPU reservation, chọn alpha hoặc tuyên bố Pareto từ continuation này.
