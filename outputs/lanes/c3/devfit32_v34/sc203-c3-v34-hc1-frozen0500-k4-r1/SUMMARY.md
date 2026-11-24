Tại w=0,50 do C2 khóa, C3 tính lại từ các số đo gốc và xác nhận **9.363/10.000 lượt** prompt-vocal vượt cả blend cùng PQ và DFT0 ở cả hai thước đo fidelity trên FOCUS. Kết quả trên cả ba panel và sáu chỉ số bảo vệ đã đo khớp bảng C2 dùng để chọn w. [Điểm và CI95](frozen_operating_k4.csv) · [Chỉ số bảo vệ và CI95](frozen_guard_k4.csv)

| Panel | Nguồn / cặp | Lượt có giao / 10.000 | Lượt thắng cả bốn / 10.000 | α tại PQ trung bình |
|---|---:|---:|---:|---:|
| FOCUS | 28 / 140 | 9.768 | 9.363 | 0,23590 |
| Toàn DEV_FIT32 | 32 / 224 | 9.973 | 9.946 | 0,21130 |
| Bản phối của nguồn có giọng | 17 / 119 | 9.950 | 8.880 | 0,24284 |

Mỗi panel có một nghiệm trên đường PQ trung bình của blend 16 mức. C3 cân đều nguồn sau khi lấy trung bình các biến thể trong nguồn. Hai thước đo dùng chung 10.000 lượt lấy lại nguồn với seed 20261120. Mỗi lượt thiếu giao đóng góp 0 vào số thắng. DEV_FIT32 gồm các nguồn SonicMaster đã thấy khi huấn luyện.

Trên FOCUS, trước blend ở PQ khớp, ΔMel-SSIM đạt +0,07014 [CI95 +0,03734 đến +0,08959] và ΔMulti-Mel-SNR đạt +0,26838 dB [−0,02743 đến +0,62657]. Hai khoảng dùng 9.768 lượt có giao. Trước DFT0 ở w=1, hai hiệu đạt +0,09183 [+0,07604 đến +0,10758] và +1,49943 dB [+1,23288 đến +1,79311] trên cả 10.000 lượt.

Sai số xband trừ S tăng +0,00966209 [CI95 +0,00155975 đến +0,02557389] trên 8 nguồn/9 cặp, vượt biên điểm +0,00507621. Raw KL trừ S tăng +0,00027808 [+0,00018413 đến +0,00038193] trên 28 nguồn/140 cặp, vượt biên điểm +0,00027433. Cả hai khoảng đều chứa biên tương ứng. Sai khác số học lớn nhất ở ba panel nhỏ hơn 8 × 10⁻¹⁴. ViSQOL và FAD-CLAP có trạng thái `PENDING_QUALITY` trong lần kiểm này.

Arm `IAD_PLABELS_VSTEM_SONIC_w0500` dùng checkpoint `5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db`. Hai CSV ghi commit FREEZE C2-147 và commit C3 chứa bảng gốc đã đối chiếu.
