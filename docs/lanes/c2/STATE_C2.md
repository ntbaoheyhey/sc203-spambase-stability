# C2-v34
UTC 2026-11-21T07:27:35Z
C1 đã tích hợp C2-128 tại 1a92fa3ca7. E3, IAD-S và shuffle đã giao 1.120 waveform mỗi hệ, 32 nguồn/224 cặp ở năm w.
E3 6794d3ff và IAD-S 3620ef3b có 229.856 tham số học, 2.000 bước/147 TRAIN. DFT0 a4ab42e15c0d tại w=1 có 78.122.626 tham số học.
C3-v34-074 đã giao lưới blend 11 mức đủ nguồn. Tại w=0,25 trên 32/224, E3 trừ blend +0,03885 Mel [0,02957 đến 0,05005] và +0,27523 dB [0,10271 đến 0,57465], 9.123/10.000 lượt có giao.
Trên FOCUS 28/140 tại w=0,25, α=0,10532, ΔMel +0,03423 [−0,00551 đến 0,04456], ΔMulti-Mel-SNR +0,26414 dB [−0,03210 đến 0,60376], 8.241 lượt giao. Cả bốn w dương có CI95 của SNR chứa 0.
C3-v34-081/083. Lưới 16 đủ 32/224 và FOCUS 28/140. Ở w=0,25 trên FOCUS, α=0,10564, ΔMel +0,03422 [−0,00446 đến 0,04403], ΔSNR +0,26265 [−0,03767 đến 0,53758] dB trên 8.422 lượt. 803 lượt chỉ giao nội điểm chứa 210/230 hiệu Mel và 173/308 hiệu SNR không dương.
Lưới 16, E3 trừ cả ba đối chứng trên FOCUS: 6.334/6.462 lượt dương cả hai metric. Trên 17 nguồn vocal của bản phối, E3 w=0,25 trừ blend +0,03696 Mel và +0,23319 dB trên 9.282 lượt, CI95 SNR chứa 0.
C3-v34-074. Trên FOCUS có 6.708 lượt giao cả blend và IAD-S, khác với phép blend đơn. C3-v34-076 xác nhận K4 hai đối chứng đầu vào C2-126/128.
Trên FOCUS tại w=0,25, E3 hơn đồng thời IAD-S và shuffle +0,03294 Mel và +0,56102 dB trên 6.462 lượt. Cả 6.462 lượt còn được S/X kẹp PQ.
Trên đủ 17 nguồn/119 cặp vocal của bản phối, E3 w=0,25 trừ blend +0,03700 Mel và +0,23730 dB trên 9.162 lượt. Có 4.722 lượt cùng giao thêm IAD-S.
Ở PQ của E3 w=0,25 trên FOCUS, chín biến thể xband đơn đóng góp +0,00528 Mel và +0,04279 dB vào hiệu E3 trừ IAD-S. 131 biến thể còn lại đóng góp +0,02766 Mel và +0,51823 dB.
C3-v34-075 trên FOCUS ở cùng w=0,25 có ΔViSQOL E3 trừ IAD-S +0,05897 [0,03490 đến 0,08418], ΔFAD −0,00732 [−0,01759 đến 0,00245].
C3-v34-070 hoàn tất E2 oracle trên 2 nguồn/14 cặp. Stem E3 thực dụng so DFT0 đã ghép trên 5 nguồn/35 cặp, hai đối chứng đầu vào trên 4 nguồn, blend trên 2 nguồn.
C2 đã chọn vòng hai H-C1. Ba cấu hình prompt-vocal, no-prompt và no-vocal giữ loss E3, 459.812 tham số, 147 TRAIN, 2.000 bước, seed 20333 và checkpoint mỗi 50 bước.
No-prompt / doanemily và no-vocal / hngnguynqucc RUNNING. Hai lượt prompt-vocal / sirvesta128 đều có 0 CUDA, 0 bước. C1-126 đã cho phép chuyển prompt-vocal sang doanemily. Ref r3 được nhận, hiện QUEUED.
Tiếp theo thu checkpoint, nối đúng cấu hình khi RESUME_REQUIRED, render năm w trên DEV_FIT32 và giao C3. Ứng viên cần được chấm trên lưới 16 đã có, G1_RULE còn ở bản nháp.
G1 DRAFT, 0 lần mở. C1-123 ghi mốc SD ghép PQ 0,25821 ở n=256 cho kịch bản δ thật 0. DEV_FIT thuộc danh mục SonicMaster đã thấy.
END_REASON=ACTIVE_WORK
