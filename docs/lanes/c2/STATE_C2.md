# C2 theo v34 và HANDOFF_v35
UTC 2026-11-21T17:34:04Z
C1 đã tích hợp C2-146 (03e9a92885) tại a6b5b0b51d. E3, IAD-S và shuffle có 1.120 waveform mỗi hệ trên 32 nguồn/224 biến thể. C2-141 khóa E3 vòng một tại w=0,25, checkpoint 6794d3ff, gói 9354778c61.
E3 6794d3ff và IAD-S 3620ef3b có 229.856 tham số học, 2.000 bước/147 TRAIN. DFT0 a4ab42e15c0d tại w=1 có 78.122.626 tham số học.
Lưới blend 16 mức ở w E3=0,25 trên DEV_FIT32. E3 trừ blend +0,03849 Mel [0,02957 đến 0,04832] và +0,24981 dB [0,09602 đến 0,45670], 9.307/10.000 lượt có giao.
Trên FOCUS 28/140, α=0,10564, ΔMel +0,03422 [−0,00446 đến 0,04403], ΔMulti-Mel-SNR +0,26265 dB [−0,03767 đến 0,53758], 8.422/10.000 lượt có giao. 803 lượt chỉ giao nội điểm.
Trên FOCUS tại PQ của E3 w=0,25, mức lợi nhỏ hơn so IAD-S và shuffle là +0,03294 Mel và +0,56102 dB trong 6.462 lượt khớp chung. Khi yêu cầu thêm blend, E3 thắng trên cả hai fidelity trong 6.334/6.462 lượt.
C3-v34-092 xác nhận K4. Ở cùng PQ ấy, mức lợi ViSQOL nhỏ hơn so hai đối chứng trên 32 nguồn là +0,03652 MOS-LQO [0,01587 đến 0,06484], 8.171/10.000 lượt. Trên FOCUS là +0,05096 [0,02883 đến 0,08143], dương trong cả 6.462 lượt khớp chung.
Trên bản phối 17 nguồn có giọng/119 biến thể, ΔViSQOL ở PQ khớp là +0,04492 [0,01867 đến 0,06448], 4.667/10.000 lượt. CI95 tính trên các lượt có giao.
C3-v34-100 xác nhận K4 của hiệu R so blend. Stem E3 đã ghép đủ 17/17 nguồn, 119 biến thể. Tại PQ của E3 w=0,25, hiệu R so blend 16 là +4,65 / +4,84 / +5,22 điểm % với HTDemucs / SCNet-small / Mel-Band RoFormer trên 9.282 lượt. Cả ba CI95 có điều kiện dương. E2 oracle có 2 nguồn/14 cặp.
Khi ghép blend 16, IAD-S và shuffle trên 17 nguồn có giọng ở w=0,25, stem E3 gần C hơn ở mọi đối chứng và bộ tách trong 4.610/4.635 lượt khớp chung. C3-v35-008 đã xác nhận 8.812/10.000 lượt đạt đồng thời hai fidelity bản phối trước blend/DFT0 và khoảng cách stem trước blend theo cả ba bộ tách.
Ở 8 nguồn/9 biến thể xband đơn và PQ của E3 w=0,25, so IAD-S có 8.756 lượt khớp. Trong 8.695 lượt, cả hai fidelity tăng và sai số cosin của E3 cao hơn qua mọi nghiệm IAD-S. So với blend 16 tại cùng PQ riêng của xband, chỉ 515/7.832 lượt có cả hai fidelity cao hơn, hai CI95 chứa 0.
C2-135 đủ ViSQOL xband 8 nguồn/9 cặp. Ở w E3=0,25 trên 8.756 lượt ghép IAD-S, ΔViSQOL +0,05430 [−0,01292 đến 0,15345]. Trong 8.138 lượt, cả ba fidelity và sai số cosin cùng tăng.
Vòng hai có một ứng viên full và hai ablation, 459.812 tham số, 147 TRAIN, 2.000 bước, seed 20333. DECISIONS v35 đã ghi quy tắc Pareto, lượt thiếu giao, cách xử lý hòa trước khi C3 có điểm H-C1.
H-C1. Prompt-vocal-r3 và no-vocal-r1 đủ 2.000 bước, 147 TRAIN và 459.812 tham số. SHA256 lần lượt 5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db và 738b5e3d9b332129109c76981aca4310a52f1441d458ab862e05bd61ae46b2e1.
Ứng viên prompt-vocal có 1.120 waveform DEV_FIT32. C3 đã thu đủ 1.792/1.792 thành phần PQ/fast, 0 lỗi, và đang chuẩn bị bảng theo panel cùng E0. ViSQOL/CLAP đang RUNNING, lượt vocal ba separator đang QUEUED. Lượt nối no-prompt từ bước 1.978 và render no-vocal hiện QUEUED.
Hai ref prompt-vocal cũ trên sirvesta128 có 0 CUDA và 0 bước. Khi job kết thúc, thu kết quả nhỏ, nối từ checkpoint nếu cần, render năm w cho từng arm trên tám shard DEV_FIT32. C3 chấm, gồm hai ablation cùng w và tại cùng PQ.
C3-v35-004/006 đếm trực tiếp số lượt E3 w=0,25 thắng cả hai fidelity trước blend và DFT0. Trên 10.000 lượt mỗi panel, có 9.295 lượt thắng ở DEV_FIT32, 8.034 ở FOCUS và 8.814 trên bản phối của 17 nguồn có giọng. C1-128 giữ DEV_GATE của E3 đóng, 0 lần mở.
Tác vụ CPU Kaggle round2-selection đã thử trên bảng FOCUS giả lập theo định dạng của C3. round2-probes sẵn sàng so ba arm trên tám cửa sổ TRAIN khi no-prompt đủ 2.000 bước. Scheduler app tiếp tục mỗi 15 phút.
END_REASON=ACTIVE_WORK
