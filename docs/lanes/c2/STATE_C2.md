# C2 theo v34 và HANDOFF_v35
UTC 2026-11-21T23:29:39Z
C2-147 khóa prompt-vocal ở w=0,50 tại 358a4e64bb. Ba cấu hình có 459.812 tham số học, 2.000 bước/147 nguồn TRAIN, seed 20333 và loss tái tạo E3. Checkpoint full 5868c197dcaa, bỏ stem 738b5e3d9b33, bỏ nhãn 51bcbdcc9b7a.
Mỗi arm render 32 nguồn DEV_FIT/224 biến thể ở năm mức w. C2-154/155 giao hai ablation tại 42eb71dbfa. 224 waveform ở w=0 của mỗi arm trùng E3. TRAIN và DEV_FIT thuộc danh mục SonicMaster đã thấy khi huấn luyện.
C3-v35-029 tại 7160e132b4 giao hai lưới ablation, K4 sáu hiệu FOCUS và endpoint giọng của ứng viên. C1 đã đưa kết quả vào P1 tại 7943c16f5e.
Trên FOCUS 28 nguồn/140 biến thể, tại PQ 7,53381, full trừ bỏ stem ở w đối chứng 0,39662 có ΔMel +0,02523 [+0,01511 đến +0,05184], ΔMulti-Mel-SNR +0,10974 dB [+0,03850 đến +0,25929]. 9.537/10.000 lượt giao, 9.515 lượt cùng dương.
Trước bản bỏ nhãn tại w đối chứng 0,52448, hai hiệu là −0,00042 [−0,01849 đến +0,00260] và +0,00608 dB [−0,00670 đến +0,03222]. Đủ 10.000 lượt giao, 4.405 lượt cùng dương. CI95 ghép PQ theo các lượt có giao.
Ở cùng w=0,50, ΔPQ của full trước bỏ stem là +0,01983 [+0,01032 đến +0,02991] và trước bỏ nhãn là −0,00445 [−0,00944 đến −0,00056]. Ở cùng PQ, ΔLSD tương ứng là −0,58431 và +0,04986 dB.
Trên FOCUS, số nguồn tăng cả Mel-SSIM và Multi-Mel-SNR ở cùng w rồi cùng PQ panel là 12/28 rồi 22/28 khi thêm stem, 16/28 rồi 8/28 khi thêm nhãn. LSD giảm trên 28/28 và 1/28 nguồn ở cùng PQ. C3-v35-033 tại e9a30ef013 khớp bốn số đếm ở cùng PQ và dấu từng bài.
Trên bản phối của 17 nguồn có giọng/119 biến thể, hai số nguồn ở cùng PQ là 14/17 và 7/17. Trên toàn DEV_FIT32, số nguồn tương ứng là 25/32 và 17/32.
Ở PQ 7,53381 của FOCUS, phần ngoài xband đơn (27 nguồn/131 biến thể) của hiệu khi thêm stem là +0,02111 Mel và +0,10373 dB. Chín biến thể xband đơn (8 nguồn, trọng số 12,84%) góp +0,00412 và +0,00601 dB. CI95 của cả hai phần khi thêm nhãn đều chứa 0.
Ở PQ 7,99359 của riêng tám nguồn/chín biến thể xband, cả hai fidelity tăng trong 1.346/10.000 lượt trước bỏ stem (9.327 lượt giao) và 1.243/10.000 trước bỏ nhãn (6.123 lượt giao). Bốn CI95 có điều kiện đều chứa 0. Bốn lượt CPU Kaggle của C2 đã thu đủ.
Trên 17 nguồn có giọng/119 biến thể, tại PQ bản phối 7,16587, ứng viên phục hồi thêm so với blend +11,67 điểm % [8,79 đến 16,25] với HTDemucs, +9,80 [6,62 đến 13,58] với SCNet-small, +12,19 [9,82 đến 15,44] với Mel-Band RoFormer. 9.950 lượt có giao và 8.880/10.000 lượt cùng đạt bản phối và giọng.
E3 vòng một w=0,25 đã khóa ở 6794d3ff. C3 xác nhận E3 thắng cả hai fidelity trước blend và DFT0 trong 8.034/10.000 lượt FOCUS. Prompt-vocal w=0,50 có 9.363/10.000 lượt thắng. Khi so trực tiếp với E3 ở cùng PQ, cả hai CI95 chứa 0.
C1-143 giữ G1 đóng cho cả năm cỡ mẫu 64–256, DEV_GATE có 0 lần mở và 0 điểm. Cận trên power ở n=256 là 34,04% [CI95 Monte Carlo 33,12 đến 34,97]. Cả bốn w dương vượt biên điểm xband và w=0,50 vượt thêm biên raw KL.
Ở PQ 7,53381 của toàn FOCUS, 17 nguồn có giọng/119 biến thể góp +0,01664 Mel và +0,04360 dB vào hiệu khi thêm stem, 11 nguồn nhạc cụ/21 biến thể góp +0,00860 và +0,06615 dB. Cả bốn CI95 của đóng góp dương. Bốn CI95 khi thêm nhãn đều chứa 0.
Ở cùng w=0,50 trên FOCUS 28/140, raw KL của full trừ bỏ stem là +7,24 [−16,24 đến +32,51] và full trừ bỏ nhãn +6,34 [−11,50 đến +19,52], mỗi số theo đơn vị 10⁻⁶. Full trừ S là +278,08 [+184,13 đến +381,93] so với biên +274,33 của C1. C3-v35-031 đã kiểm độc lập 10/10 hiệu và CI95 gồm raw KL trên FOCUS và bốn sai số thuộc tính đơn của hai ablation ở 0fff7b354b.
Nút w=0 có sẵn 119 khoảng cách của mỗi bộ tách theo phép ghép PCM E3 cho cả hai ablation. C3 tiếp tục chấm stem ở w dương và ViSQOL/FAD-CLAP. C2 chạy round2-stem khi có khoảng cách đối chứng ở w=0,50. C3 phụ trách E0 toàn luật.
END_REASON=ACTIVE_WORK
