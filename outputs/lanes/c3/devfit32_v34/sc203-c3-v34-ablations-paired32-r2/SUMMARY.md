Trên 28 nguồn FOCUS và 140 cặp, cấu hình đầy đủ w=0,50 có cả hai hiệu fidelity dương trước bản bỏ stem khi ghép tại PQ của cấu hình đầy đủ. Hai CI95 trước bản bỏ nhãn chứa 0. Các số dưới đây dùng cùng 10.000 lượt nguồn với seed 20261120. [Bảng hiệu theo đối chứng và panel](e3_paired.csv)

| Đối chứng | ΔMel-SSIM cùng PQ [CI95 có điều kiện] | ΔMulti-Mel-SNR cùng PQ, dB [CI95 có điều kiện] | Có giao / cả hai hiệu dương, trên 10.000 lượt | ΔPQ cùng w=0,50 [CI95] |
|---|---:|---:|---:|---:|
| Bỏ nhãn lỗi, giữ stem | −0,00042 [−0,01849 đến +0,00260] | +0,00608 [−0,00670 đến +0,03222] | 10.000 / 4.405 | −0,00445 [−0,00944 đến −0,00056] |
| Bỏ stem, giữ nhãn lỗi | +0,02523 [+0,01511 đến +0,05184] | +0,10974 [+0,03850 đến +0,25929] | 9.537 / 9.515 | +0,01983 [+0,01032 đến +0,02991] |

Cả hai đường trung bình đều có giao tại PQ đích. Mỗi hiệu dùng giá trị lớn nhất của đối chứng trên tất cả nghiệm cho metric đó. Ở cùng PQ trên FOCUS, ΔLSD của ứng viên trước bản bỏ stem đạt −0,58431 dB [CI95 −1,23462 đến −0,34629], trước bản bỏ nhãn đạt +0,04986 dB [−0,01220 đến +0,42087]. K4 từ các điểm theo biến thể khớp 12/12 hàng LSD trên ba panel. [LSD và độ phủ từng hàng](matched_lsd_visqol.csv)

Mỗi ablation đủ năm w cho PQ, Mel-SSIM, Multi-Mel-SNR, LSD và raw KL ở 32 nguồn/224 cặp, FOCUS 28/140 và bản phối có giọng 17/119. Bảng xband có đủ chín biến thể trên tám nguồn cho mỗi w và mỗi arm. Có 224 alias PCM trùng E3 ở w=0 cho từng ablation. [10.164 hàng theo nguồn, arm và metric](round_two_source_arm_metric.csv) · [198 hàng theo biến thể xband và arm](round_two_xband_variants.csv) · [Hiệu sai số theo loại](e3_type_errors.csv)

C2-154/155 ở `42eb71dbfa68bf430a00efe6f7a508f742b2b1c9`. C2-147 khóa cấu hình đầy đủ ở `358a4e64bb7094e3f13d962421bdbb89daa95906`. Tất cả nguồn thuộc danh mục huấn luyện SonicMaster. ViSQOL, FAD-CLAP và stem của hai ablation có các batch riêng.

C1-149 đã kiểm lại từ bốn batch điểm gốc. Cả sáu hiệu tại điểm đã khóa, các khoảng và các số đếm đều khớp. [K4 độc lập của C3](../sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv)
