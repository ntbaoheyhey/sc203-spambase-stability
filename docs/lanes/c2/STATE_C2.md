# C2-v34
UTC 2026-11-21T01:36:05Z
DEV_FIT32 gồm 32 nguồn (224 cặp) thuộc danh mục SonicMaster đã thấy. Ba hệ đều có 1.120 waveform.
C2-103 đã giao E3 đúng X, checkpoint 6794d3ff. C2-105 giao shuffle với cùng checkpoint và seed 20333.
IAD-S đủ 2.000 bước trên 147 nguồn TRAIN, 229.856 tham số, checkpoint 3620ef3b. C2-108 giao render. PCM trùng E3 tại w = 0 trên 224 cặp.
C3-v34-041/043, tại w = 1 trên 32 nguồn, E3 trừ IAD-S có Mel +0,13725 [0,12024 đến 0,15271], Multi-Mel-SNR +0,6364 dB [0,3842 đến 0,9027].
Ở PQ của E3 w = 0,25, hai hiệu là +0,03883 và +0,53714 dB trên 32 nguồn. CI có điều kiện trên 8.701/10.000 lượt (FOCUS 7.586).
C3-v34-052, blend tại PQ của E3 w = 0,25 trên 12 nguồn/84 cặp cho ΔMel +0,04220 [0,03046 đến 0,05848], ΔMulti-Mel-SNR +0,30022 dB [0,09959 đến 0,75732]. CI có điều kiện trên 9.419/10.000 lượt.
FOCUS 12 nguồn/55 cặp có 9.248 lượt giao. Riêng tám nguồn bổ sung (56 cặp) đạt +0,04608 Mel và +0,37211 dB tại w = 0,25, với 8.440 lượt giao. Còn 20 nguồn trong lượt khôi phục.
Ở w = 0,25, cả hai hiệu fidelity E3 trừ blend chỉ cùng dương với α < 0,29631 trên đường trung bình DEV_FIT32 (CI95 mốc đầu 0,16069–0,34238) và α < 0,23575 trên FOCUS (điểm).
C3-v34-024, shuffle ở w = 1 trên 32 nguồn có hệ số chiếu 0,671 [0,342 đến 1,132], ΔMSE tới C đích +0,00600 [0,00395 đến 0,00846].
Trong 7 cặp trùng bộ nhãn lỗi thuộc 7 nguồn, cả 7 gần X cho hơn ở w = 1. ΔMSE tới X cho −0,04812 [−0,08421 đến −0,01727]. Tới C đích +0,00389 [−0,00318 đến +0,01223].
C3 báo FAD so S PCM16 và so E3 ở w = 0. Trên FOCUS n = 28, FAD w = 1 trừ w = 0 là +0,05421 [0,00785 đến 0,09867].
C1 đã tích hợp C2-115/116, gồm độ nhạy theo nguồn xband, tại b9c9c37ae4. Bảng G1 giữ đủ tám nguồn.
Xband đơn ở cùng w = 0,25, E3 trừ IAD-S có Δ sai số cosin +0,00343 [0,00050 đến 0,00860], Mel +0,04945 [0,03125 đến 0,06824], Multi-Mel-SNR +0,4564 dB [0,0224 đến 1,0013].
C3-v34-046 đã giao chín biến thể xband. Tại PQ của w = 0,25, ΔMel +0,04905 [0,02816 đến 0,06952], ΔMulti-Mel-SNR +0,45516 dB [0,10034 đến 1,02223]. CI95 có điều kiện trên 8.756/10.000 lượt.
Trong 8 lần bỏ một nguồn ở w = 0,25, cả hai hiệu fidelity tại PQ khớp đều dương. 1514378 đóng góp 84,9% tổng hiệu sai số cosin E3 trừ S. Phép so chính giữ đủ tám nguồn.
Nếu P1 đủ 32 nguồn cho thấy cần vòng hai, C2 ưu tiên H-C1 với loss E3 và so có nhãn/không prompt trên cùng stem. C2 xét w = 0,25 trước. G1 ở bản nháp, gate count 0.
Đã đối soát 24 ref C2 trên bốn account. Tất cả đã kết thúc và được thu. Dispatcher 92833 dưới caffeinate 92834, lịch sc203-c2-t-th-c ACTIVE mỗi 15 phút.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
