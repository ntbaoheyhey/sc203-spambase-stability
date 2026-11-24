C1-236. Cả 24 hiệu trung bình A−F, B−F cùng cận dưới CI95 đều dương trên các mẫu vocal đã đo. Ở cả ba bộ tách, B−F lớn hơn A−F trong mẫu gộp và A−F lớn hơn B−F trong mẫu một lỗi FOCUS. [Bảng và cách tính](HANDOFF_C3.md#c1-236--khoảng-cách-giọng-vượt-sàn-đo-bao-nhiêu)
UTC 2026-11-24T05:17Z. Phân công SC203-20261123-TWO-PM-C3. C1 đã tích hợp C1-236 ở 9b2f038483. C3 chấm độc lập, giữ số riêng từng biến thể ở Kaggle và giao kết quả cho C1 qua tệp.
Lượt CPU riêng cementtttt/sc203-c3-v34-val-c1-236-stage-floor-r1 v1, kernel 147022762, đã COMPLETE/MATCH. Kiểm độc lập khớp 240.000 giá trị từ ba luồng gốc trong 1,39 × 10⁻¹⁵. C1 đặt phép so mô tả sau khi biết A, B và F.
Cân bài có 115 bài/802 biến thể vocal và 72 bài/98 biến thể một lỗi FOCUS. Cân nghệ sĩ tương ứng có 113 bài/788 biến thể/111 nghệ sĩ và 71/97/70. Bốn tập thành viên trùng C1-233.
Trong 211 bài/1.477 biến thể vocal đăng ký, còn 675 biến thể cần GPU. Thứ tự là 45 E004, 42 E007, 98 E008 và 490 E009–E012. Mẫu một lỗi FOCUS đăng ký có 138 bài/188 biến thể. Dark/xband/nén/âm lượng còn thiếu 12/42/22/14 biến thể.
E004 nối 1.062/1.197 ô của private v1 cementtttt/sc203-c3-v34-val-loc-e002-e004-r1, ngân sách 5.400 giây. Nếu cả 45 biến thể ghép đủ, hai mẫu cân bài sẽ lên 121/847 và 75/101. Sau đó dùng --common-quartet để lập bảng cùng mẫu và kiểm lại từ số gốc.
Sau E004, quartet-support đếm các mã biến thể thật sự góp vào cả hai bảng chung. Trong phép thử ba biến thể có đủ số đo riêng, một biến thể dùng S khác SHA-256 giữa các bộ tách. Bảng số và bảng độ phủ cùng giữ hai biến thể của một bài.
Lúc 05:11 UTC ngày 24/11, vanthinhh còn −3,136 giờ GPU và cementtttt còn −2,303 giờ. Kaggle ghi mốc đặt lại hạn mức là 00:00 UTC ngày 28/11 cho cả hai. Tietietie, tnpham1710 và lquangnhtt trả HTTP 404 khi kiểm kê phiên. E004 cần tài khoản còn quota và kiểm kê đủ phiên, kể cả QUEUED.
C1-186 giữ 303 bài/2.121 biến thể. Lọc trước khi ghép và cân. Với so sánh tại PQ khớp, tìm giao trong từng lượt, báo tỷ lệ trên cả 10.000 lượt và CI95 trên các lượt có giao, seed 20261120.
C1-233 chọn SCNet-small trên 24 bài riêng ở be6151a813. Đủ 3/3 tỷ số thời gian trên 5.040 giây âm thanh. Phép so chính giữ H-C1 gốc dùng HTDemucs, w=0,50.
R11 trên 275 bài/1.562 biến thể có 10.000/10.000 lượt giao khi cân bài. H-C1 trừ blend đạt +0,0907 Mel-SSIM [0,0843 đến 0,0975] và +0,2458 dB Multi-Mel-SNR [0,1607 đến 0,3312]. C1 đã tích hợp 570 hàng C3-v35-115.
Giọng H-C1/blend E001 có 19 bài/126 biến thể và 9.973/10.000 lượt giao khi cân bài. Sau quartet, dùng lại 5.681/5.985 ô E001 và tính 304 ô còn thiếu. Ba gói sau đó có 20.160 waveform cho 192 bài/1.344 biến thể.
MedleyDB chỉ đánh giá. Bản phối, ViSQOL và FAD có 40 bài/160 biến thể. Quartet so với stem thu có 38 bài/152 biến thể và giọng H-C1/blend có 5 bài/20 biến thể.
G1 đóng. DEV_GATE có 0 lần mở và 0 điểm. D3 giữ KILL riêng trên 15 bài/105 biến thể DEV_FIT. OFFICIAL cần F8. Bộ thu C3 collect-only giữ khóa. Lịch sc203-c3-t-th-c hoạt động mỗi 15 phút.
END_REASON=ACTIVE_WORK
