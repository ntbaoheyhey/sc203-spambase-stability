Ở PQ khớp với blend tại w=1 trên 12/32 nguồn, 84 cặp, E3 trừ blend có Mel +0,10071 [0,06713 đến 0,12978] và Multi-Mel-SNR +0,355 dB [−0,113 đến 0,895]. CI95 có điều kiện trên 9.999/10.000 draw. FOCUS có 12/28 nguồn, 55 cặp và 9.779/10.000 draw có giao.
UTC 2026-11-21T03:54:21Z
Đã thu e3-pq-fast32-r2 đủ 2.240/2.240 thành phần và e3-scalar32-r1 đủ 15 bảng. Đường E3 đủ 32 nguồn/224 cặp cho cả năm w, FOCUS đã khóa ở 0096927e26 có 28 nguồn/140 cặp.
E3 w=1 so với S trên DEV_FIT32 tăng Mel-SSIM +0,14525 [0,12772 đến 0,16138] và Multi-Mel-SNR +0,634 dB [0,302 đến 0,978], giảm PQ −0,16773 [−0,26043 đến −0,06742].
C1-105, w=1 có ít nhất 9.992/10.000 draw với giao PQ trên 32 nguồn và 9.915/10.000 trên FOCUS từ hai đầu S/X. Có 80 ô hiệp phương sai E3−S trên FOCUS. Bảng e3_pq_support.csv ghi đủ năm w, không ngoại suy. Trên 12 nguồn/55 cặp FOCUS tại w=1, nội điểm cứu thêm 17 lượt và có 23 lượt nhiều nghiệm α.
FOCUS w=1 so S có PQ −0,14025 [−0,25013 đến −0,02722] và KL thô +0,000825 [0,000610 đến 0,001058]. Bảng sai số từng loại và số nguồn nằm cùng gói scalar.
C1-106 đã kiểm lại 26/26 hàng IAD-S từ hai output scalar gốc, sai khác lớn nhất 5,50 × 10⁻¹⁵. Ở w=0,25 FOCUS có 7.586/10.000 draw có giao. Bảng iad_s_k4.csv giữ mọi khoảng có điều kiện.
Blend32-r1 đã thu 1.960/6.160 thành phần. Recovery chấm 140 cặp của 20 nguồn còn thiếu. Bốn tham chiếu đã đủ 896/896 ViSQOL. E3 ViSQOL và IAD-S CLAP/ViSQOL còn chạy.
Trên 32 nguồn/224 cặp, shuffle trừ E3 đúng X ở w=1 có Mel −0,37338 [−0,39566 đến −0,35007], Multi-Mel-SNR −2,498 dB [−2,857 đến −2,134] và PQ −0,75321 [−1,01140 đến −0,51536]. Đã thu 2.496/3.648 thành phần. Shuffle resume đang chạy tiếp phần thiếu.
C1-099, C1-100 đã hoàn tất K4 donor (15/15) và K4 FAD (15/15 so S, 12 hiệu so off). Trên FOCUS 28 nguồn, FAD w=1 trừ off +0,05421 [0,00785 đến 0,09867]. C1/C2 đã nhận C3-v34-033.
FAD thăm dò E3 trừ S trên FOCUS ở w=0,25 là −0,0560 [−0,1037 đến −0,0155], ở w=1 là +0,0023 [−0,0300 đến +0,0359]. C1 đã tích hợp d7ab51bdc9.
C3-v34-061 giao C1/C2/C4 DFT0 đủ 32 nguồn. Trên FOCUS w=0,25, E3 trừ DFT0 có Mel +0,03796 [0,03013 đến 0,04562], Multi-Mel-SNR +1,227 dB [1,041 đến 1,419], PQ +0,08773 [−0,02695 đến 0,18534], SD ΔPQ 0,29220. Hai lượt POST/midpoints và hai lượt vocal đang chạy.
DEV_GATE đã stage 2.100 đầu vào. p002 và p003 mỗi lượt thu đủ 392/392, cộng p000–p003 có 1.372 row_id riêng trên 196 nguồn đủ bảy biến thể. p004 và p005 đang chạy, G1 DRAFT, 0 điểm gate.
EXT đã stage 94/100 bài. Có 40 bài MedleyDB với quyền nghiên cứu phi thương mại và 54 DSD cần xác nhận. Trên 94 bài, 85 không trùng tên TRAIN. Trong 11 cặp ứng viên còn lại, 10 có nghệ sĩ khác nhau và ID 1333793 còn thiếu nghệ sĩ. Chưa chấm EXT.
C1-102/C2-110 đã thu hai clip. 1656490_deg6 tái hiện L2 off–S PCM16 = 0,479833, S FLOAT–PCM16 = 0,482116, đọc S hai lần L2 = 0. C1-103 có 21/21 MATCH (≤8,89 × 10⁻¹⁶). C1 đã tích hợp hai K4 và đưa số E3 vào bản thảo ở f50dd483d6.
D3 đã thu đủ 42/42 hàng vocal trên hai nguồn/14 cặp. SEP_SM trừ S có vocal −1,375 dB [−2,212 đến −0,537], SEP_SM_V −1,679 dB [−3,122 đến −0,237]. Cả hai đạt ngưỡng PQ và nhận KILL theo luật probe. K4 C1-108 khớp 4/4 hiệu, cả hai cận CI95 và hai điều kiện cho mỗi arm. C1 đã tích hợp K4 vào bản thảo ở 8c18588640.
C3-v34-060 giao C2-119 đủ 1.764 hàng trên FOCUS. C1-114 ở w=0,25 trên 12 nguồn/55 cặp có 3.957 lượt giao cả hai đường, 5.291 chỉ blend, 455 chỉ IAD-S và 297 thiếu cả hai. Đích ngoài miền IAD-S. C1-116 đã tích hợp pin b32bd11e15 ở 4d17ec4bcd.
C3-v34-058 đã giao C1/C4 kết quả DeepAFx-ST EQ. Trên 16 nguồn/17 cặp, trừ S có Mel +0,24610 [0,19557 đến 0,29251], Multi-Mel-SNR −4,299 dB [−6,986 đến −1,677] và PQ −0,16949 [−0,29531 đến −0,04320]. Bảy nguồn đủ lưới 11 mức có 48/10.000 lượt giao.
E0 có 25/256 nguồn gate thuộc ô nhãn vắng ở FIT và 123 ở ô đơn. Power toàn cơ cấu GATE còn phụ thuộc mô hình. Lease v4, dispatcher 96845/caffeinate 96846, một lịch 15 phút ACTIVE.
END_REASON=ACTIVE_WORK
