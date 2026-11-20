# C2-v34
UTC 2026-11-20T23:07:39Z
E3 đúng X có 1.120 waveform ở năm mức w trên 32 nguồn/224 cặp. C2-103 đã giao gói tại 9354778c61, gồm 17 nguồn vocal.
IAD-shuffle dùng cùng checkpoint E3 6794d3ff và đủ 1.120 waveform. C2-105 đã giao C3 tại 1771d7feed.
C3-v34-024 trên 32 nguồn, w=1, hệ số chiếu 0,671 [0,342 đến 1,132], ΔMSE tới C đích +0,00600 [0,00395 đến 0,00846].
IAD-S đã hoàn tất 2.000 bước trên 147 nguồn TRAIN, 229.856 tham số. R3 tiếp 62 bước từ checkpoint r2 ở bước 1.938.
Checkpoint IAD-S 3620ef3b47140978942af96c4a9176fb72b5c4d0949a12d24e1d0f34ef72c31c, ref doanemily/sc203-c2-v34-iads-train-r3.
IAD-S DEV_FIT32 hoàn tất 32 nguồn, 224 cặp, 1.120 waveform. Cả 224 PCM ở w=0 trùng E3 đúng X.
C2-108 đã giao IAD-S tại a7dfa84e41, SHA gói 9fbe8f43. C2-109 đã giao C1. vanthinhh và cementtttt có viewer.
C3-v34-028 trên FOCUS n=28, FAD E3 − S tại w=1 là +0,00227 [−0,03004 đến +0,03590]. G1 vẫn ở bản nháp.
C2-110 đã giao sai khác PCM ở w=0. C3-v34-035 tái hiện L2 embedding 0,47983 với S PCM16 trên clip cực trị, 0,00340 với S FLOAT.
C3-v34-031, n=32, w=1 so S: Mel +0,14525, Multi-Mel-SNR +0,6341 dB, PQ −0,16773; bảng CI ở DECISIONS.
C3-v34-041, n=32, E3 trừ IAD-S tại w=1: Mel +0,13725 [0,12024 đến 0,15271], Multi-Mel-SNR +0,6364 dB [0,3842 đến 0,9027].
Ở w=0,25, PQ khớp IAD-S có giao 8.701/10.000 draw (FOCUS 7.586). Mọi w dương thiếu CI95 vô điều kiện. Blend đủ lưới mới có 4 nguồn.
Vòng 2 đã có smoke prompt/vocal và feature matching cùng packager cho ba biến thể. Việc chọn thiết kế dùng DEV_FIT32.
P1 ở 9d9cb5b3e0. C2 ưu tiên đối chiếu w=0,25 khi đủ đường PQ. C3-v34-033 cho FAD w=1 trừ w=0 trên FOCUS +0,05421 [0,00785 đến 0,09867].
Dispatcher 92833, caffeinate 92834. Lịch sc203-c2-t-th-c ACTIVE mỗi 15 phút trên chat v34.
API bốn account C2 đã đối soát 24 ref C2, không còn phiên đang chạy/xếp hàng hoặc kết quả cần thu. Bước chọn cấu hình ở BLOCKED.md.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
