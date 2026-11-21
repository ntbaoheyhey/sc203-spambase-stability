C3 đang chấm hai ablation của C2 trên DEV_FIT32. C1-143 giữ G1 đóng cho prompt-vocal w=0,50 ở cả năm cỡ mẫu. DEV_GATE có 0 lần mở và 0 điểm.
UTC 2026-11-21T20:21:05Z
C2-154 (no-vocal, bỏ stem) và C2-155 (no-prompt, bỏ nhãn lỗi) ở 42eb71dbfa68bf430a00efe6f7a508f742b2b1c9. Mỗi ablation đủ 32 nguồn/224 cặp, bốn w dương có 896 waveform và 224 PCM ở w=0 khớp E3 theo cặp.
Hai lượt PQ/fast và hai lượt CLAP/ViSQOL của ablation đều RUNNING. Mỗi ablation đo 896 Audiobox PQ, 896 bộ fidelity, 896 ViSQOL và 896 embedding CLAP. Các ref và cờ thu ở NEXT_ACTIONS.md.
Lượt vocal chung cho hai ablation trên cementtttt đang RUNNING. Kế hoạch 17 nguồn/119 cặp có 4.284 khoảng cách, gồm 714 khoảng cách S/E3 nhập từ kết quả cũ. Worker dùng PCM để ghép hai arm ở w=0. C2 cần distances.jsonl và bảng PQ bản phối để so theo từng separator.
Hai GPU trên vanthinhh đang chạy vocal prompt-vocal trên 17 nguồn và D3 trên 15 nguồn. Batch ViSQOL/CLAP của prompt-vocal trên cementtttt đang RUNNING. Sau khi thu đủ điểm của w=0,50, lập hồ sơ chất lượng và E0 toàn luật theo đúng C2-147.
DEV_FIT32 thuộc danh mục huấn luyện SonicMaster. FOCUS đã khóa tại 0096927e26 gồm 28 nguồn/140 cặp, vocal gồm 17 nguồn/119 cặp và xband đơn gồm 8 nguồn/9 cặp. Bootstrap nguồn dùng 10.000 lượt, seed 20261120.
C2-147 khóa prompt-vocal ở w=0,50 theo nhánh mô tả tại 358a4e64bb. Ở FOCUS, K4 khớp 9.363/10.000 lượt cùng vượt blend khớp PQ và DFT0 trên cả hai fidelity, với 9.768 lượt giao. Ước lượng điểm xband và raw KL vượt biên, cả hai CI95 chứa biên.
C1-142 đã có K4 trên FOCUS. Trước E3 ở cùng PQ, hiệu +0,00278 Mel-SSIM và +0,01947 dB Multi-Mel-SNR đều có CI95 có điều kiện chứa 0. Có 9.990 lượt giao và 6.480 lượt cùng dương trên 10.000.
E0 đã có 75 kịch bản hiệu chuẩn và 65 kịch bản cho mười điều kiện đã đo. Ở n=256, 9.991/10.000 lượt qua bốn phép so fidelity và 3.404/10.000 qua mười điều kiện. Cận trên 34,04% có CI95 Monte Carlo 33,12% đến 34,97%. Power toàn luật còn cần ViSQOL và FAD-CLAP.
D3 đã thu đủ PQ trên 15 nguồn/105 cặp. So với S, SEP_SM đạt −0,05907 [CI95 −0,20245 đến +0,05894], SEP_SM_V đạt −0,02858 [−0,08429 đến +0,02615]. SEP_SM_V đạt ngưỡng trung bình PQ. Verdict cần cận dưới CI95 vocal dương trên cùng arm và K4.
C1 đã tích hợp K4 baseline từ 8a6c1e2861 và cập nhật báo cáo thầy tại 9cad01f5c0. Có 35 phương án đủ điểm trên 32/224. Sáu hiệu của POST và DFT0 w=1 so với S về PQ, ViSQOL và FAD-CLAP đã khớp.
E3 vòng một w=0,25 đã có E0 toàn luật và quyết định giữ G1 đóng C1-128. C1-141 đã qua K4 với 8.812/10.000 lượt mà bản phối và cả ba stem cùng được cải thiện trên 17 nguồn/119 cặp.
Đầu vào DEV_GATE đã đủ 2.100 hàng/300 nguồn. EXT đã stage 94 bài (40 MedleyDB, 54 DSD còn chờ quyền), đã chấm 0 lượt. POWER_RESERVE dành cho CONFIRM.
Lịch sc203-c3-t-th-c ACTIVE mỗi 15 phút trong chat C3. Dispatcher collect-only 96845 và caffeinate 96846 đang chạy.
END_REASON=ACTIVE_WORK
