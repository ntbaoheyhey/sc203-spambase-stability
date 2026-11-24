Trên FOCUS, H-C1 ở w=0,50 so với bản bỏ stem có ΔViSQOL +0,03635 tại PQ khớp và ΔFAD-CLAP +0,00592 ở cùng w. So với bản bỏ nhãn, hai hiệu lần lượt là +0,00349 và −0,00195. Hai CI95 của FAD trên FOCUS đều chứa 0. Trên toàn DEV_FIT32, CI95 của hiệu FAD trước bản bỏ stem nằm trên 0.

Mỗi hiệu lấy bản đầy đủ trừ đối chứng. ViSQOL dương và FAD-CLAP âm thuận lợi cho H-C1. CI95 của ViSQOL được tính trên những lượt có giao PQ. [ViSQOL, LSD, nghiệm và độ phủ](matched_lsd_visqol.csv) · [Sáu phép kiểm FAD từ vector gốc](frozen_ablation_fad_k4.csv)

| Panel | Đối chứng | Bài/cặp ViSQOL | PQ đích | ΔViSQOL [CI95] | Lượt có giao / 10.000 | Bài/cặp FAD | ΔFAD-CLAP cùng w [CI95] |
|---|---|---:|---:|---:|---:|---:|---:|
| Tất cả DEV_FIT | Bỏ stem | 32/224 | 7,56636 | +0,02759 [+0,01768 đến +0,04129] | 9.966 | 32/224 | +0,00593 [+0,00215 đến +0,01037] |
| Tất cả DEV_FIT | Bỏ nhãn | 32/224 | 7,56636 | +0,00481 [+0,00295 đến +0,00698] | 10.000 | 32/224 | −0,00094 [−0,00277 đến +0,00076] |
| FOCUS | Bỏ stem | 28/140 | 7,53381 | +0,03635 [+0,02380 đến +0,06000] | 9.537 | 28/140 | +0,00592 [−0,00025 đến +0,01178] |
| FOCUS | Bỏ nhãn | 28/140 | 7,53381 | +0,00349 [+0,00114 đến +0,00673] | 10.000 | 28/140 | −0,00195 [−0,00551 đến +0,00058] |
| Bản phối có giọng | Bỏ stem | 17/119 | 7,16587 | +0,03987 [+0,02900 đến +0,05688] | 9.751 | 17/119 | +0,00376 [−0,00287 đến +0,01143] |
| Bản phối có giọng | Bỏ nhãn | 17/119 | 7,16587 | +0,00456 [+0,00205 đến +0,00833] | 10.000 | 17/119 | −0,00260 [−0,00551 đến +0,00038] |

Có 6/6 hiệu ViSQOL tại PQ riêng của panel và 6/6 hiệu FAD cùng w khớp phép kiểm độc lập. Lượt ghép cũng khớp 12 hàng C1-154 trên các mask dark, comp và volume. Bootstrap dùng seed 20261120 và lấy lại bài theo cặp. DEV_FIT gồm các bản thu thuộc danh mục SonicMaster đã thấy khi huấn luyện.

Bảng chi tiết có 10.164 hàng theo bài, arm và chỉ số. Bảng xband có 198 hàng cho chín biến thể của tám bài. [Các giá trị theo bài](round_two_source_arm_metric.csv) · [Biến thể xband](round_two_xband_variants.csv) · [Các hiệu theo panel và loại lỗi](e3_paired.csv)
