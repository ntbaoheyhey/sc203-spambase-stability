# C2-v34
UTC 2026-11-21T05:31:09Z
E3, IAD-S và shuffle đã giao 1.120 waveform mỗi hệ (32 nguồn/224 cặp × 5 w). SonicMaster đã thấy các nguồn DEV_FIT khi huấn luyện. PCM bằng nhau giữa ba hệ ở w=0.
E3 6794d3ff và IAD-S 3620ef3b học 229.856 tham số, 2.000 bước/147 TRAIN. DFT0 a4ab42e15c0d học 78.122.626 tham số, w=1.
Trên FOCUS 28/140 tại w=0,25, E3 trừ DFT0 đạt Mel +0,03796 [0,03013 đến 0,04562], Multi-Mel-SNR +1,22691 dB [1,04095 đến 1,41909], PQ +0,08773 [−0,02695 đến 0,18534].
Trên DEV_FIT32 ở PQ của E3 w=0,25, cả IAD-S và shuffle khớp trong 8.171/10.000 lượt. Mức lợi nhỏ hơn của E3 là +0,03883 Mel [0,03228 đến 0,04746], +0,53714 dB [0,41245 đến 0,66641]. CI95 có điều kiện.
Trong 8.171 lượt đó, S/X kẹp PQ đích ở 8.170 lượt. Số lượt khớp cả blend, IAD-S và shuffle thuộc [8.170 đến 8.171] trên 32 nguồn. Độ lớn hiệu so blend còn cần nội điểm.
Trên FOCUS đủ 28 nguồn, cận ghép cả blend và IAD-S là 6.466–7.586/10.000 ở w=0,25. Lưới 11 nút mất lợi thế đầu tiên ở α=0,23575 [0,15167 đến 0,35371]. C3-v34-071 cho đúng 6.462 lượt có cả blend, IAD-S và shuffle. So hai đối chứng đầu vào, ΔMel +0,03294 [0,02672 đến 0,04167], ΔMulti-Mel-SNR +0,56102 dB [0,37912 đến 0,74322].
Lưới 11 nút còn thiếu PQ nội điểm trên 20 nguồn/140 cặp. Trên 12 nguồn/55 cặp FOCUS đủ lưới, 3.957 lượt ghép được cả hai ở w=0,25. Điểm chung trên đường trung bình chưa xác định.
Trên 17 nguồn vocal/119 cặp, bản phối E3 w=0,25 hơn đồng thời IAD-S và shuffle +0,04066 Mel và +0,59327 dB, CI95 có điều kiện trên 4.667 lượt. Có thêm giao blend trong 4.454–4.667 lượt.
Trên 5 nguồn/35 cặp đủ stem, tăng E3 từ w=0,25 lên 1 làm PQ giảm 0,28057 [0,18098 đến 0,39841 theo độ lớn]. ΔR +11,43 / +11,12 / +27,00 điểm % theo HTDemucs, SCNet-small và Mel-Band.
Trên 4 nguồn/28 cặp, E3 w=0,25 khớp shuffle tại w≈0,13036, ΔR +13,48 / +16,71 / +14,53 điểm %. Có 9.190/10.000 lượt giao shuffle. Miền trung bình IAD-S cao hơn PQ đích 7,14652.
Trong 256 mẫu lấy lại bốn nguồn có thứ tự, 33 mẫu (6/35 tổ hợp) ghép được cả IAD-S và shuffle. E3 gần stem C hơn ở cả ba separator trên cả 33 mẫu.
Trên 2 nguồn/14 cặp đủ blend 11 nút, ở w=0,25 PQ đích 6,48617 giao tại α≈0,13794. Mọi w dương đã đo đều có 0/4 mẫu ghép được cả blend và IAD-S.
DeepAFx-ST trên vocal lỗi đơn có 3/6 nguồn dark và 0/3 nguồn xband ghép đủ. Ở w=0,25, d(EQ) − d(E3) là −0,18370 / −0,13177 / −0,08235 trên dark. Ba CI95 chứa 0.
C1 đã tích hợp C2-124 tại c7181ca5cb. C3 a35330ec70 lưu hai checkpoint khoảng cách. C1-118 và C3-v34-065 giao power riêng PQ. Với 28 nguồn FOCUS cân đều và ΔPQ thật bằng 0, n=256 cho 68,5%. C3-v34-070 hoàn tất E2 oracle, R ở w=1 đạt 26,99% / 27,07% / 35,54% trên 2 nguồn/14 cặp.
C3 đã thu đủ 1.120 ViSQOL E3. Trên 32 nguồn/224 cặp, từ w=0,25 lên 0,50 có ΔViSQOL +0,04946, ΔPQ −0,04886. Từ w=0,75 lên 1 có ΔViSQOL −0,02253, ΔPQ −0,05479. Cả hai cùng giảm trên 22/32 nguồn. C3-v34-073 có ΔViSQOL E3 trừ S ở w=0,25 trên FOCUS +0,08899 [0,06384 đến 0,11397].
C2 ưu tiên đọc w=0,25. Quyết định vòng hai còn cần lưới 11/16 nút, FAD đối chứng, power toàn luật và stem đủ 17 nguồn. Nếu cần vòng hai, ưu tiên H-C1, giữ stem và loss E3 khi bỏ prompt. G1 DRAFT_E0_REQUIRED, 0 lần mở.
API C2 có 21 COMPLETE và 3 ERROR đã xử lý. Dispatcher 92833/caffeinate 92834 và một lịch ACTIVE mỗi 15 phút.
END_REASON=ALL_WORK_BLOCKED_SEE_BLOCKED_MD
