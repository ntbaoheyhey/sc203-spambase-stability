# C2-v34
UTC 2026-11-20T23:32:43Z
DEV_FIT32 gồm 32 nguồn (224 cặp) thuộc danh mục SonicMaster đã thấy. Ba hệ đều có 1.120 waveform.
C2-103 đã giao E3 đúng X, checkpoint 6794d3ff. C2-105 giao shuffle với cùng checkpoint và seed 20333.
IAD-S đủ 2.000 bước trên 147 nguồn TRAIN, 229.856 tham số, checkpoint 3620ef3b. C2-108 giao render. PCM trùng E3 tại w = 0 trên 224 cặp.
C3-v34-041/043, tại w = 1 trên 32 nguồn, E3 trừ IAD-S có Mel +0,13725 [0,12024 đến 0,15271], Multi-Mel-SNR +0,6364 dB [0,3842 đến 0,9027].
Ở PQ của E3 w = 0,25, hai hiệu là +0,03883 và +0,53714 dB trên 32 nguồn. CI có điều kiện trên 8.701/10.000 lượt (FOCUS 7.586).
C3-v34-039, tại w = 0,25 hai đầu blend kẹp PQ trong 9.032/10.000 lượt ở 32 nguồn và 7.619 trên FOCUS. Hiệu fidelity so blend đủ lưới mới có bốn nguồn.
C3-v34-024, shuffle ở w = 1 trên 32 nguồn có hệ số chiếu 0,671 [0,342 đến 1,132], ΔMSE tới C đích +0,00600 [0,00395 đến 0,00846].
Trong 7 cặp trùng bộ nhãn lỗi thuộc 7 nguồn, cả 7 gần X cho hơn ở w = 1. ΔMSE tới X cho −0,04812 [−0,08421 đến −0,01727]. Tới C đích +0,00389 [−0,00318 đến +0,01223].
C3 báo FAD so S PCM16 và so E3 ở w = 0. Trên FOCUS n = 28, FAD w = 1 trừ w = 0 là +0,05421 [0,00785 đến 0,09867].
METHOD_DRAFT mô tả các đối chứng, miền PQ, cách tính endpoint vocal và ba cấu hình prompt/vocal. Kết quả phân nhóm shuffle ở v34_shuffle_label_overlap.csv.
Vòng 2 đã có smoke prompt/vocal và feature matching. C2 ưu tiên xét w = 0,25 khi có blend đủ nguồn, cùng các lỗi FOCUS. G1 ở DRAFT_E0_REQUIRED, chưa mở cổng.
Đã đối soát 24 ref C2 trên bốn account. Tất cả đã kết thúc và được thu. Dispatcher 92833 dưới caffeinate 92834, lịch sc203-c2-t-th-c ACTIVE mỗi 15 phút.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
