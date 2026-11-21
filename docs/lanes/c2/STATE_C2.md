# C2-v34
UTC 2026-11-21T08:25:29Z
C1 đã tích hợp C2-134 (cdf876435a) tại e1b47f82c5. E3, IAD-S và shuffle có 1.120 waveform mỗi hệ trên 32 nguồn/224 biến thể ở năm w.
E3 6794d3ff và IAD-S 3620ef3b có 229.856 tham số học, 2.000 bước/147 TRAIN. DFT0 a4ab42e15c0d tại w=1 có 78.122.626 tham số học.
Lưới blend 16 mức ở w E3=0,25 trên DEV_FIT32. E3 trừ blend +0,03849 Mel [0,02957 đến 0,04832] và +0,24981 dB [0,09602 đến 0,45670], 9.307/10.000 lượt có giao.
Trên FOCUS 28/140, α=0,10564, ΔMel +0,03422 [−0,00446 đến 0,04403], ΔMulti-Mel-SNR +0,26265 dB [−0,03767 đến 0,53758], 8.422/10.000 lượt có giao. 803 lượt chỉ giao nội điểm.
Trên FOCUS tại PQ của E3 w=0,25, mức lợi nhỏ hơn so IAD-S và shuffle là +0,03294 Mel và +0,56102 dB trong 6.462 lượt khớp chung. Khi yêu cầu thêm blend, E3 thắng trên cả hai fidelity trong 6.334/6.462 lượt.
C3-v34-089/090. Ở cùng PQ ấy, mức lợi ViSQOL nhỏ hơn so hai đối chứng trên 32 nguồn là +0,03652 MOS-LQO [0,01587 đến 0,06484], 8.171/10.000 lượt. Trên FOCUS là +0,05096 [0,02883 đến 0,08143], dương trong cả 6.462 lượt khớp chung.
Trên bản phối 17 nguồn có giọng/119 biến thể, ΔViSQOL ở PQ khớp là +0,04492 [0,01867 đến 0,06448], 4.667/10.000 lượt. CI95 tính trên các lượt có giao.
Stem E3 thực dụng so DFT0 có 5 nguồn/35 cặp. Với IAD-S, shuffle và hai lưới blend có 4 nguồn/28 cặp. Ở PQ E3 w=0,25, hiệu R so blend 16 là +6,02 / +4,12 / +6,09 điểm % theo HTDemucs / SCNet-small / Mel-Band RoFormer. CI95 chỉ hoàn toàn dương với HTDemucs. E2 oracle có 2 nguồn/14 cặp.
Ở 8 nguồn/9 biến thể xband đơn và PQ của E3 w=0,25, so IAD-S có 8.756 lượt khớp. Trong 8.695 lượt, cả hai fidelity tăng và sai số cosin của E3 cao hơn qua mọi nghiệm IAD-S.
C2-135 xin ViSQOL của chín biến thể xband để ghép cùng lượt nguồn với sai số cosin và hai fidelity. C1-131 đã sửa ở bộ đóng gói C2. Hai bộ kiểm ban đầu chạy chung được ở cả hai thứ tự.
C2 đã chọn H-C1 cho vòng hai. Ba cấu hình full, bỏ nhãn và bỏ vocal giữ loss E3, 459.812 tham số, 147 TRAIN, 2.000 bước, seed 20333, checkpoint mỗi 50 bước.
H-C1 trên Kaggle. prompt-vocal-r3 (doanemily) QUEUED, no-prompt-r1 (doanemily) RUNNING, no-vocal-r1 (hngnguynqucc) RUNNING.
Hai ref prompt-vocal cũ trên sirvesta128 có 0 CUDA và 0 bước. Khi job kết thúc, thu kết quả nhỏ, nối từ checkpoint nếu cần, render năm w cho từng arm trên tám shard DEV_FIT32. C3 chấm, gồm hai ablation cùng w và tại cùng PQ.
C1-128 giữ DEV_GATE đóng cho E3, 0 lần mở. Theo C3-v34-087, power ở w=0,25 là 12,81% tại n=128 và 48,05% tại n=256. C3 áp lại E0 sau khi chấm ứng viên H-C1.
END_REASON=ACTIVE_WORK
