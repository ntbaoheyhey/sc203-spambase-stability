E3 tiếp tục dừng trước DEV_GATE theo C1-128. G1 DRAFT_E0_REQUIRED, 0 lần mở. H-C1 đang ở bước render/chấm DEV_FIT.
UTC 2026-11-21T13:30:55+00:00
FOCUS khóa ở 0096927e26 cho dark, xband, comp, volume cùng panel vocal. Hợp gồm 28/32 nguồn FIT, 256/300 GATE và 522/600 CONFIRM. Cả 32 nguồn FIT đều thuộc danh mục huấn luyện SonicMaster.
E0 E3 đủ 325 kịch bản. Cả bốn w dương dưới 80% ở n=64/90/128/192/256. Theo phân bố FIT, w=0,25 đạt 12,81% [CI95 MC 12,17 đến 13,48%] ở n=128 và 48,05% [47,07 đến 49,03%] ở n=256. Có 25 nguồn GATE có tổ hợp nhãn vắng trong FIT.
C4 đã khóa blend 16 và DFT0 w=1. Trên 32/224, E3 w=0,25 trừ blend tại PQ khớp +0,03849 Mel [CI95 +0,02957 đến +0,04832], +0,24981 dB [+0,09602 đến +0,45670], 9.307/10.000 lượt.
FOCUS 28/140, cùng phép so +0,03422 Mel [−0,00446 đến +0,04403], +0,26265 dB [−0,03767 đến +0,53758], 8.422 lượt. Trên 6.462 lượt khớp thêm cả IAD-S và shuffle, 6.334 lượt E3 tăng hai fidelity trước cả ba đối chứng.
C1-130, C3-v34-092/095 (5fc9c311ac). Ở PQ của E3 w=0,25 trên 32/224, lợi ViSQOL nhỏ hơn trước hai đối chứng +0,03652 MOS-LQO [CI95 +0,01587 đến +0,06484], 8.169/8.171 lượt khớp dương. FOCUS 28/140 đạt +0,05096 [+0,02883 đến +0,08143], 6.462/6.462 lượt dương. Bài 6+1 trang, Bảng 2 trang 4, ViSQOL trang 5.
C2-136/137, xband đơn 8 nguồn/9 cặp. PQ 8,00146 của E3 w=0,25 khớp IAD-S w=0,28454. Sai số cosin tăng +0,003336 [CI95 +0,000351 đến +0,007620]. 8.695/8.756 lượt vừa tăng Mel và Multi-Mel-SNR vừa tăng sai số. Khi thêm điều kiện ViSQOL tăng, còn 8.138 lượt.
C3-v34-093, 17 nguồn có giọng/119 cặp, w=0,25. R của E3 so S là 9,34% [CI95 6,97 đến 11,77%], 10,24% [7,82 đến 12,99%], 11,02% [7,98 đến 14,37%] theo HTDemucs/SCNet-small/Mel-Band RoFormer. C3-v34-097 hoàn tất K4 C1-132 từ 714 khoảng cách gốc. Trang 3 của bài báo ba R.
C2-137 (78abe7cd27). Trên 17/119, E3 ở PQ 7,23186 trừ blend 16 (α=0,11227) có ΔR +4,65 [CI95 +2,17 đến +7,33], +4,84 [+2,36 đến +7,77], +5,22 [+2,72 đến +8,34] điểm phần trăm. 9.242/9.282 lượt gần stem C hơn ở cả ba bộ tách. Với blend và IAD-S, 4.800/4.825. C2-139 bổ sung 4.610/4.635 khi thêm shuffle. C1-134 gửi C3 cho phép so với blend 16 trong bài.
Bốn nguồn/28 cặp ban đầu có 9.420/10.000 lượt khớp blend. Duyệt 256 dãy có thứ tự, 241 dãy khớp mỗi lưới, 213/241 thuận cả ba bộ tách ở lưới 11 và 205/241 ở lưới 16. Chỉ 33 dãy khớp thêm IAD-S, 22 dãy thuận.
DFT0 lúc đầu ghép năm nguồn/35 cặp. C3-v34-096 và C2-137 đã đủ 17/119. Các hiệu R E3 trừ DFT0 w=1 là +16,65/+15,92/+16,48 điểm phần trăm, CI95 dương cả ba. PQ trừ DFT0 +0,02827 [−0,14975 đến +0,18140].
C1-131 đã đóng. H-C1 có hai checkpoint 2.000 bước/147 TRAIN (prompt-vocal và no-vocal). No-prompt nối từ 1.978. C1-133 đã tạo đủ ba inode cho C2-138. C2 chọn điểm hoạt động, gửi FREEZE khi có kết quả. C3 chạy E0 theo ứng viên.
D3 KILL cả hai cách phối trên 2 nguồn/14 cặp. EXT đã stage 94/100 và có 0 điểm. OFFICIAL cần F8 có chữ ký. POWER_RESERVE chỉ dùng trước CONFIRM. Xem docs/v34/BLOCKED.md.
END_REASON=ACTIVE_WORK
