G1 DRAFT_E0_REQUIRED, 0 lần mở. Blend đã có lưới đầy đủ trên 12/32 nguồn, gồm 12/28 nguồn FOCUS. Ở w=1, CI95 có điều kiện của Multi-Mel-SNR E3 trừ blend chứa 0.
UTC 2026-11-21T01:56:02+00:00
Đọc docs/v34/WAKE_READS.md. FOCUS khóa 0096927e26 cho dark, xband, comp, volume và panel vocal. Hợp 28/32 FIT, 256/300 GATE, 522/600 CONFIRM.
DEV_FIT32 gồm bốn nguồn E2 và 28 nguồn bổ sung thuộc danh mục huấn luyện SonicMaster, bảy biến thể mỗi nguồn. E3, IAD-S và shuffle đều có 1.120 waveform.
C3-v34-053 tại 452f924684. E3 w=1 trừ blend trên 12 nguồn/84 cặp đạt +0,10071 Mel [CI95 0,06713 đến 0,12978] và +0,35526 dB [−0,11261 đến +0,89540]. Có điều kiện trên 9.999/10.000 lượt.
FOCUS 12 nguồn/55 cặp ở w=1 có +0,10910 Mel [0,05707 đến 0,14883] và +0,38120 dB [−0,13526 đến +1,09247], có điều kiện trên 9.779 lượt. Mọi w thiếu giao ở cả hai panel.
Ở w=0,25, E3 trừ blend trên 12 nguồn đạt +0,04220 Mel [0,03046 đến 0,05848] và +0,30022 dB [0,09959 đến 0,75732] trên 9.419 lượt có giao. FOCUS có 9.248/10.000 lượt.
Trên bốn nguồn E2/28 cặp, POST trừ S có ΔPQ +0,01317 [0,00137 đến 0,02424] và ΔViSQOL −0,20421 [−0,27424 đến −0,12168]. C3-v34-054 tái lập đủ C1-110. Paper có hai hiệu ở trang 4, đã kiểm 6+1 trang.
Ở PQ của E3 w=0,25, E3 trừ IAD-S trên 32 nguồn đạt +0,03883 Mel [0,03228 đến 0,04746] và +0,53714 dB [0,41553 đến 0,67202]. CI95 có điều kiện trên 8.701 lượt, FOCUS 7.586. K4 C1-106 khớp 26/26.
C2-116. Tám nguồn xband/9 cặp, E3 w=0,25 trừ IAD-S ở PQ khớp +0,04905 Mel [0,02816 đến 0,06952] và +0,45516 dB [0,10034 đến 1,02223], CI95 có điều kiện trên 8.756/10.000 lượt. Một nguồn chiếm 84,9% tổng tăng sai số cosin so S.
C2 ưu tiên xét w=0,25 trên DEV_FIT, chưa FREEZE. H-C1 là phép thử vòng hai nếu cần sau blend đầy đủ. w=0,75 và 1 còn vượt biên KL so S trên FOCUS.
D3 KILL cả SEP_SM và SEP_SM_V trên 2 nguồn/14 cặp. Cả hai đạt ngưỡng PQ trung bình, cả hai giảm Multi-Mel-SNR giọng ở mỗi nguồn. C3 tính lại đủ 4/4 hiệu và CI95. Paper trang 3 tại 8c18588640, 6+1 trang.
Có thể chia 256 nguồn GATE thành 128/128 cân bằng 5 cờ. Mỗi bên có 42 xband và 53 nguồn vừa FOCUS vừa vocal. Ở w=0,25 và δ=0, cận power mô hình cho riêng bốn phép NI là 75,8–81,9% mỗi panel.
C3-v34-050. Trong 23 tổ hợp GATE có tám ô vắng tại FIT (25 nguồn GATE) và bảy ô có một đại diện FIT (123 nguồn GATE). Trên 18 cách chia cân bằng, có 11–14 nguồn mỗi panel ở ô vắng và 73–75 ở ô có tối đa một đại diện.
C2-117. Riêng 8 nguồn bổ sung/56 cặp ở w=0,25, E3 trừ blend +0,04608 Mel [0,03240 đến 0,06039] và +0,37211 dB [0,09696 đến 0,56639], CI95 trên 8.440/10.000 lượt. Miền fidelity toàn tập đến α<0,29631, FOCUS đến α<0,23575.
C3-v34-055 tại 2f63a886ce. ViSQOL tham chiếu 32 nguồn/224 cặp gồm S 3,82225 [CI95 3,74525 đến 3,89744], X 3,66884 [3,53731 đến 3,79270] và Cv(X) 3,27150 [3,14058 đến 3,39515]. ViSQOL E3/IAD-S/shuffle còn chấm.
NEXT nhận 20 nguồn blend còn thiếu, DFT0 thực dụng và các endpoint chất lượng/vocal. C1-111 đã gửi C3 giả định cho power tham chiếu FIT và power theo cơ cấu GATE. G1 còn đóng.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
