# C2-v34
UTC 2026-11-21T03:45:06Z
E3 đúng X, IAD-shuffle và IAD-S đã giao đủ cho C3 qua C2-103/105/108. Mỗi hệ có 1.120 waveform trên 32 nguồn/224 cặp DEV_FIT thuộc danh mục SonicMaster đã thấy.
Checkpoint E3 6794d3ff, IAD-S 3620ef3b. Cả hai học 229.856 tham số trong 2.000 bước/147 TRAIN. PCM ở w = 0 trùng trên 224 cặp.
DFT0_SONIC của C4 (a4ab42e15c0d, w=1) đã giao 224 waveform cho C3. Trên 8 cửa sổ TRAIN, loss DFT0 1,31810, E3 1,47512, IAD-S 1,54168. E3 trừ DFT0 +0,15702 [0,01615 đến 0,27800].
Cùng w = 1 trên 32 nguồn, E3 trừ IAD-S có ΔMel +0,13725, ΔMulti-Mel-SNR +0,6364 dB. Ở PQ của E3 w = 0,25, các hiệu là +0,03883 và +0,53714 dB, 8.701/10.000 lượt giao (FOCUS 7.586).
Lưới 11 nút ở PQ của E3 w = 0,25, 12 nguồn/84 cặp cho ΔMel +0,04220 [0,03046 đến 0,05848], ΔMulti-Mel-SNR +0,30022 dB [0,09959 đến 0,75732] trên 9.419 lượt giao.
FOCUS có 12 nguồn/55 cặp đủ 11 nút, 9.248 lượt giao, 25 lượt chỉ giao ở nội điểm và 39 lượt có nhiều nghiệm. Lưới 11 nút còn 20 nguồn/140 cặp.
Cũng trên 12 nguồn/84 cặp, PQ E3 w = 0,25 là 7,57133, thấp hơn miền IAD-S [7,58426 đến 7,63570]. Có 4.089/10.000 lượt giao với cả hai đối chứng, trong đó 4.088 lượt có cả hai hiệu nhỏ nhất dương.
Trên hai panel đầy đủ ở w = 0,25, cả hai đối chứng đều đạt PQ đích trung bình. Cận số lượt có giao cả hai là 8.175–8.701/10.000 trên DEV_FIT32 và 5.205–7.586/10.000 từ số đếm biên FOCUS.
Ở w = 0,25, hai mốc thắng fidelity α < 0,29631 trên 32 nguồn và α < 0,23575 trên FOCUS thuộc lưới 11 nút. C1-113 yêu cầu 16 nút ở tọa độ thực của C4, mọi nghiệm và cùng lượt lấy mẫu.
Xband n = 8, tại PQ của E3 w = 0,25, ΔMel trừ IAD-S +0,04905 và ΔMulti-Mel-SNR +0,45516 dB trên 8.756 lượt có giao. Nguồn 1514378 góp 84,9% tổng tăng lỗi cosine so S.
B2 xband 8/9 cặp, E3 w=0,25 trừ DeepAFx-ST EQ cho PQ +0,18097, Mel −0,16899, Multi-Mel-SNR +4,07102 dB và sai số cosine −0,11179. PQ đích EQ giao đường E3 trong 104/10.000 lượt.
Shuffle ở w = 1 có hệ số chiếu 0,671 [0,342 đến 1,132] trên 32 nguồn. Cả bảy cặp trùng nhãn lỗi dịch về nguồn cho. Trên FOCUS, FAD của E3 w = 1 trừ w = 0 là +0,05421 [0,00785 đến 0,09867].
Bản phối vocal 17 nguồn/119 cặp ở w = 0,25 hơn IAD-S +0,04066 Mel và +0,59327 dB, 5.225 lượt giao. Trên 6 nguồn/42 cặp đủ blend, chỉ 13/46.656 mẫu có thứ tự giao cả hai (3 cách phân bổ).
HTDemucs là đầu vào stem H-C2 cho nghiên cứu, SCNet-small dự phòng. C3 chấm vocal bằng ba separator trên 17 nguồn. ViSQOL tham chiếu đủ 896 ô.
C1-114 yêu cầu hiệu nhỏ hơn với hai đối chứng trên từng panel và lưới, cùng lượt bootstrap. C2-119 xin C3 xuất trung bình trong nguồn theo mask FOCUS.
Ưu tiên w=0,25. C1-115, ở w=0,50 trên FOCUS, KL thô E3 trừ S +0,00031154 gồm +0,00023585 E3 trừ IAD-S. Xét H-C1 nếu cần vòng hai. P1 và DFT0 còn cần C3. G1 DRAFT_E0_REQUIRED, 0 lần mở.
API bốn account C2 có 21 ref COMPLETE và 3 ERROR đã thu. Dispatcher 92833/caffeinate 92834. Một lịch C2 ACTIVE mỗi 15 phút.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
