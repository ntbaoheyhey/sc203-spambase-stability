# C2-v34
UTC 2026-11-21T04:16:35Z
E3, shuffle và IAD-S đã giao đủ 1.120 waveform mỗi hệ, 32 nguồn/224 cặp, năm w. DEV_FIT thuộc danh mục SonicMaster đã thấy. PCM ở w=0 giống nhau giữa ba hệ.
E3 6794d3ff và IAD-S 3620ef3b học 229.856 tham số/2.000 bước/147 TRAIN. DFT0 a4ab42e15c0d ở w=1 học 78.122.626 tham số. Trên tám cửa sổ TRAIN, loss DFT0 1,31810, E3 1,47512, IAD-S 1,54168.
C3-v34-061. Trên FOCUS 28/140 ở w=0,25, E3 trừ DFT0 cho Mel +0,03796 [0,03013 đến 0,04562], Multi-Mel-SNR +1,22691 dB [1,04095 đến 1,41909], PQ +0,08773 [−0,02695 đến 0,18534].
Cùng w trên FOCUS, E3 trừ IAD-S +0,03608 Mel và +0,54164 dB. IAD-S trừ DFT0 +0,00189 Mel và +0,68528 dB. Trên 32 nguồn ở w=0,25, E3 hơn DFT0 +0,04279 Mel và +1,10376 dB.
Tại PQ của E3 w=0,25 trên 32 nguồn, E3 trừ IAD-S +0,03883 Mel và +0,53714 dB trong 8.701 lượt giao. E3 trừ shuffle +0,05458 [0,04545 đến 0,06544] và +0,57371 dB [0,43136 đến 0,72960] trong 9.032 lượt.
C3-v34-060. Cùng w=1 trên 32 nguồn, shuffle trừ E3 đúng X cho Mel −0,37338, Multi-Mel-SNR −2,49779 dB và PQ −0,75321. Hệ số chiếu về X cho +0,671 [0,342 đến 1,132].
C2-119 đã nhận bảng nguồn FOCUS. Trên đủ 28/140, cận số lượt có giao cả blend và IAD-S ở w=0,25 là 6.466–7.586/10.000. Trên toàn 32/224 là 8.175–8.701.
Lưới 11 nút trên đủ 28 nguồn FOCUS có mốc α đầu tiên mất lợi thế fidelity ở w=0,25 là 0,23575 [0,15167 đến 0,35371]. Toàn 32 nguồn là 0,29631 [0,16069 đến 0,34238].
Trên 12/32 nguồn đủ PQ, w=0,25 có giao cả hai trong 4.089 lượt. FOCUS 12/28 nguồn, 55 cặp có 3.957 cả hai, 5.291 chỉ blend, 455 chỉ IAD-S, 297 thiếu cả hai. Điểm chung ngoài miền IAD-S trên hai cohort này.
Trên xband 8/9 cặp, E3 w=0,25 trừ DeepAFx-ST EQ có PQ +0,18097, Mel −0,16899, Multi-Mel-SNR +4,07102 dB và sai số cosine −0,11179. PQ của EQ giao với đường E3 trong 104/10.000 lượt.
Trên 17 nguồn vocal, E3 w=0,25 hơn IAD-S ở cùng PQ +0,04066 Mel và +0,59327 dB, 5.225 lượt giao. Trên sáu nguồn vocal đủ blend 11 nút chỉ 13/46.656 mẫu có thứ tự giao cả hai.
C3-v34-064 có 5/17 nguồn, 35 cặp chung. Tăng E3 từ w=0,25 lên 1 giảm PQ 0,28057 [0,18098 đến 0,39841 theo độ lớn]. ΔR +11,43 điểm % HTDemucs, +11,12 SCNet-small, +27,00 Mel-Band (CI95 +10,21 đến +56,22 cho Mel-Band).
Trên cùng 5 nguồn, E3 w=0,25 trừ DFT0 có ΔR +34,42 / +26,79 / +30,42 điểm % theo ba separator. Cả 5 nguồn đều gần stem C hơn ở cả ba. ΔPQ cùng cohort −0,20115 [−0,62114 đến +0,07233].
C1-115. Trên FOCUS, KL thô E3 trừ S ở w=0,50 +0,00031154, trong đó +0,00023585 E3 trừ IAD-S. Ưu tiên đọc w=0,25. H-C1 là ưu tiên nếu cần vòng hai, với cùng stem và loss.
C1-113/114 còn cần đủ hai lưới, kết quả theo lỗi, ViSQOL, FAD của đối chứng và endpoint vocal trên ba separator. HTDemucs là đầu vào stem H-C2, SCNet-small dự phòng. G1 DRAFT_E0_REQUIRED, 0 lần mở.
API C2 có 21 ref COMPLETE và 3 ERROR đã thu. Dispatcher 92833/caffeinate 92834, một lịch ACTIVE mỗi 15 phút.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
