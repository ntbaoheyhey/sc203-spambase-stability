G1 DRAFT_E0_REQUIRED, 0 lần mở. Ở w=0,25, E3 cao hơn DFT0 trên hai fidelity ở đủ DEV_FIT32. Lưới blend 11 mức có hiệu ghép trên 12 nguồn, lưới 16 mức còn chấm.
UTC 2026-11-21T04:54:28+00:00
Đọc docs/v34/WAKE_READS.md. FOCUS khóa 0096927e26 cho dark, xband, comp, volume cùng panel vocal. Hợp 28/32 FIT, 256/300 GATE, 522/600 CONFIRM. DEV_FIT32 gồm 4 nguồn E2 và 28 nguồn bổ sung thuộc danh mục huấn luyện SonicMaster.
C4-v34-005 khóa 16 mức blend và DFT0_SONIC w=1 ở 314f0566aa. DFT0 huấn luyện 2.000 bước/147 TRAIN. DFT0, blend, M1 và POST đã có 224 waveform mỗi cấu hình trên 32 nguồn.
C3-v34-061/062. Trên 32 nguồn/224 cặp, E3 w=0,25 trừ DFT0 có +0,04279 Mel [CI95 0,03491 đến 0,05115], +1,10376 dB [0,94112 đến 1,27091] và +0,08406 PQ [−0,01573 đến 0,17067].
FOCUS 28 nguồn/140 cặp, ba hiệu là +0,03796 Mel [CI95 0,03013 đến 0,04562], +1,22691 dB [1,04095 đến 1,41909] và +0,08773 PQ [−0,02695 đến 0,18534]. SD PQ ghép 0,29220. C3-v34-067 tại a35330ec70 hoàn tất C1-117. Bảng 2 trang 4 báo cả hai panel, bài 6+1 trang.
C1-118. Với δPQ=0 và SD điểm của 28 nguồn, riêng NI PQ cần n=328 để đạt 80%. Mô hình cho 37,3%/68,5% ở n=128/256. CI95 của SD cho khoảng n=206–604. C3-v34-063 mô phỏng bốn fidelity, có giao và PQ trên 12 nguồn/55 cặp, đạt 31,28%/53,07% ở n=128/256.
C3-v34-065. Trên 231 nguồn GATE có đại diện, với SD ô đơn bằng SD gộp và δPQ=0, riêng PQ đạt 20,5%/37,0% ở n=128/231. Còn 25 nguồn thuộc ô vắng. POWER_RESERVE theo split dành cho CONFIRM.
C3-v34-060, lưới 11 mức trên 12 nguồn/55 cặp FOCUS tại w=0,25. Có 3.957 lượt giao cả hai, 5.291 chỉ blend, 455 chỉ IAD-S và 297 thiếu cả hai. CI95 có điều kiện của hiệu nhỏ hơn là [0,00810 đến 0,04140] Mel và [−0,01064 đến 0,62778] dB.
C2-122/123 ở 8941c46295. Trên 28 nguồn/140 cặp FOCUS, cận khớp đồng thời 6.466–7.586/10.000. Trên 32/224, cận 8.175–8.701. Điểm C2 ưu tiên xem trên DEV_FIT là w=0,25, IAD chưa FREEZE.
Trên 32/224, E3 w=0,25 trừ shuffle tại PQ khớp đạt +0,05458 Mel [CI95 0,04545 đến 0,06544] và +0,57371 dB [0,43136 đến 0,72960] trong 9.032/10.000 lượt. Ở FOCUS, phép ghép với shuffle mới có số điểm trên đường trung bình.
C3-v34-064/066, trên 5/17 nguồn vocal, 35 cặp, E3 w=0,25 khôi phục 14,66% [CI95 9,26 đến 18,72], 14,98% [10,11 đến 23,33] và 18,12% [13,46 đến 25,99] khoảng cách giọng vượt sàn của S theo HTDemucs, SCNet-small và Mel-Band RoFormer.
Trên cùng 5 nguồn, E3 w=0,25 trừ DFT0 có ΔR +34,42/+26,79/+30,42 điểm phần trăm, ΔPQ −0,20115 [CI95 −0,62114 đến +0,07233]. Tăng E3 từ w=0,25 lên 1 giảm PQ −0,28057 [−0,39841 đến −0,18098].
DeepAFx-ST trừ S trên 16 nguồn/17 cặp tăng Mel, giảm Multi-Mel-SNR và PQ. Trên ba nguồn EQ có stem đủ đối chiếu, M1 gần stem C hơn EQ theo cả ba separator. D3 KILL trên 2 nguồn/14 cặp, có K4. POST K4 trên 4 nguồn/28 cặp.
C3-v34-068 đã chuẩn bị đủ 2.100 biến thể của 300 nguồn DEV_GATE, 0 điểm gate. EXT đã stage 94/100, 0 điểm. OFFICIAL cần F8 có chữ ký. P1 dùng arm_summary.csv ở sc203-c3-v34-dft0-e0-scalar32-r1.
C2-124 ở ef32e59fb0. Trên 4 nguồn/28 cặp đủ stem, E3 w=0,25 trừ shuffle ở PQ khớp có ΔR +13,48/+16,71/+14,53 điểm phần trăm, CI95 có điều kiện trên 9.190/10.000 lượt. Khi cần cả IAD-S, 33/256 dãy lấy nguồn có đủ hai giao. Trên hai nguồn đủ blend, có 0/4 dãy khớp cả blend và IAD-S ở mọi w dương.
NEXT C3 chấm đủ 20 nguồn của lưới 11, năm mức bổ sung, chất lượng còn thiếu, mở rộng vocal 5/17 và mô phỏng toàn luật trên lưới 16. C1 giữ G1 ở bản nháp trước outcome.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
