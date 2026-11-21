Ở PQ khớp với blend tại w=1 trên 12/32 nguồn, 84 cặp, E3 trừ blend có Mel +0,10071 [0,06713 đến 0,12978] và Multi-Mel-SNR +0,355 dB [−0,113 đến 0,895]. CI95 có điều kiện trên 9.999/10.000 draw. FOCUS có 12/28 nguồn, 55 cặp và 9.779/10.000 draw có giao.
UTC 2026-11-21T01:48:35Z
Đã thu e3-pq-fast32-r2 đủ 2.240/2.240 thành phần và e3-scalar32-r1 đủ 15 bảng. Đường E3 đủ 32 nguồn/224 cặp cho cả năm w, FOCUS đã khóa ở 0096927e26 có 28 nguồn/140 cặp.
E3 w=1 so với S trên DEV_FIT32 tăng Mel-SSIM +0,14525 [0,12772 đến 0,16138] và Multi-Mel-SNR +0,634 dB [0,302 đến 0,978], giảm PQ −0,16773 [−0,26043 đến −0,06742].
C1-105, w=1 có ít nhất 9.992/10.000 draw với giao PQ trên 32 nguồn và 9.915/10.000 trên FOCUS từ hai đầu S/X. Có 80 ô hiệp phương sai E3−S trên FOCUS. Bảng e3_pq_support.csv ghi đủ năm w, không ngoại suy.
FOCUS w=1 so S có PQ −0,14025 [−0,25013 đến −0,02722] và KL thô +0,000825 [0,000610 đến 0,001058]. Bảng sai số từng loại và số nguồn nằm cùng gói scalar.
C1-106 đã kiểm lại 26/26 hàng IAD-S từ hai output scalar gốc, sai khác lớn nhất 5,50 × 10⁻¹⁵. Ở w=0,25 FOCUS có 7.586/10.000 draw có giao. Bảng iad_s_k4.csv giữ mọi khoảng có điều kiện.
Blend32-r1 đã thu 1.960/6.160 thành phần. Recovery chạy trên 140 cặp thiếu, E3 ViSQOL còn chạy. ViSQOL tham chiếu đã thu 812/812, gồm 563 ô giữ và 249 bổ sung. Ghép 84 ô gốc đủ 896/896 trên 32 nguồn. Bốn bảng chính ở reference-post-tables-r1.
C2-108 đã có đủ IAD-S PQ/fast trên 32 nguồn. Cùng w=1, E3 đúng X trừ IAD-S cho Mel +0,13725 [0,12024 đến 0,15271] và Multi-Mel-SNR +0,6364 dB [0,3842 đến 0,9027]. Tại cùng PQ, w=0,75 và 1 ngoài miền IAD-S trên cả hai panel. Shuffle và IAD-S CLAP/ViSQOL còn chạy.
C1-099, C1-100 đã hoàn tất K4 donor (15/15) và K4 FAD (15/15 so S, 12 hiệu so off). Trên FOCUS 28 nguồn, FAD w=1 trừ off +0,05421 [0,00785 đến 0,09867]. C1/C2 đã nhận C3-v34-033.
FAD thăm dò E3 trừ S trên FOCUS ở w=0,25 là −0,0560 [−0,1037 đến −0,0155], ở w=1 là +0,0023 [−0,0300 đến +0,0359]. C1 đã tích hợp d7ab51bdc9.
Vocal-practical32-r1 đang chạy trên 17 nguồn, ba separator, tiếp checkpoint 333 khoảng cách. DFT0 thực dụng và POST mở rộng còn thiếu waveform. POST có đủ 56/56 thành phần trên bốn nguồn. So S, PQ +0,01317 [0,00137 đến 0,02424] và ViSQOL −0,20421 [−0,27424 đến −0,12168]. K4 POST khớp 2/2 cho C1-110.
DEV_GATE đã stage 2.100 hàng. p000-r3 hoàn tất 73/73 hàng, cộng dồn 196 latent trên 28 nguồn đủ bảy biến thể. p001-r1, p002-r1 và p003-r1 đều RUNNING trên ba slice rời nhau, mỗi slice 56 nguồn kế tiếp. G1 DRAFT, 0 điểm gate.
EXT đã stage 94/100 bài. Có 40 bài MedleyDB với quyền nghiên cứu phi thương mại và 54 DSD cần xác nhận. Trên 94 bài, 85 không trùng tên TRAIN. Trong 11 cặp ứng viên còn lại, 10 có nghệ sĩ khác nhau và ID 1333793 còn thiếu nghệ sĩ. Chưa chấm EXT.
C1-102/C2-110 đã thu hai clip. 1656490_deg6 tái hiện L2 off–S PCM16 = 0,479833, S FLOAT–PCM16 = 0,482116, đọc S hai lần L2 = 0. C1-103 có 21/21 MATCH (≤8,89 × 10⁻¹⁶). C1 đã tích hợp hai K4 và đưa số E3 vào bản thảo ở f50dd483d6.
D3 đã thu đủ 42/42 hàng vocal trên hai nguồn/14 cặp. SEP_SM trừ S có vocal −1,375 dB [−2,212 đến −0,537], SEP_SM_V −1,679 dB [−3,122 đến −0,237]. Cả hai đạt ngưỡng PQ và nhận KILL theo luật probe. K4 C1-108 khớp 4/4 hiệu, cả hai cận CI95 và hai điều kiện cho mỗi arm. C1 đã tích hợp K4 vào bản thảo ở 8c18588640.
C2-114 đã trích đủ 99 hàng xband đơn từ điểm gốc cho tám nguồn/chín biến thể, có PQ, Mel, Multi-Mel-SNR và lỗi cosin ở 11 cấu hình. C1 đã tích hợp kết quả D3 và xband ở 6636e823d4.
Lease v4. Dispatcher 96845, caffeinate 96846 và một lịch C3 ACTIVE mỗi 15 phút. Quota và session đang chạy được đọc từ đúng tài khoản trước mỗi lượt nộp.
C1-109. Trong 256 nguồn DEV_GATE đủ điều kiện, 25 thuộc tổ hợp năm cờ vắng ở DEV_FIT và 123 thuộc tổ hợp chỉ có một nguồn đại diện. C3-v34-050 đã giao bảng đếm cho C1. C1-111 thu hẹp số nguồn thuộc ô vắng còn 11–14 mỗi panel 128. Power toàn cơ cấu GATE chưa xác định.
END_REASON=ACTIVE_WORK
