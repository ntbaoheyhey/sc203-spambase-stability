Trên FOCUS, ước lượng sai số xband của **cả bốn mức w dương** của prompt-vocal đều vượt biên đã khóa. Ở w=0,50, cả Mel-SSIM và Multi-Mel-SNR cùng vượt cả blend khớp PQ và DFT0 trong **9.363/10.000** lượt. Đây là số đếm cao nhất trong bốn mức. ViSQOL và FAD-CLAP còn đang chấm. C2 giữ quyền chọn w theo C2-141. [Bảng điểm](operating_points.csv) · [Các điều kiện chất lượng](operating_guards.csv)

FOCUS gồm 28 nguồn/140 cặp DEV_FIT mà SonicMaster từng thấy khi huấn luyện. Mỗi lượt lấy lại nguồn dùng chung mẫu cho bốn phép so, seed 20261120. PQ trung bình của S là 7,58096. Tất cả mức w dương có giao ở đường PQ trung bình. Mỗi lượt thiếu giao đóng góp 0 vào số thắng trên mẫu số 10.000.

| w | PQ ứng viên | α của blend ở PQ trung bình | Có giao | Thiếu giao | Thắng cả bốn | Điều kiện đo được có điểm vượt biên |
|---:|---:|---:|---:|---:|---:|---|
| 0,25 | 7,57044 | 0,10500 | 8.955 | 1.045 | 8.447 | xband |
| 0,50 | 7,53381 | 0,23590 | 9.768 | 232 | 9.363 | KL, xband |
| 0,75 | 7,48563 | 0,39742 | 9.942 | 58 | 6.646 | KL, xband |
| 1,00 | 7,41664 | 0,60418 | 10.000 | 0 | 2.908 | PQ, KL, xband |

| w | Đối chứng | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] |
|---:|---|---:|---:|
| 0,25 | Blend cùng PQ | +0,03398 [−0,01196 đến +0,04370] | +0,27405 [−0,07235 đến +0,56606] |
| 0,25 | DFT0, w=1 | +0,03764 [+0,02994 đến +0,04521] | +1,23684 [+1,04943 đến +1,42642] |
| 0,50 | Blend cùng PQ | +0,07014 [+0,03734 đến +0,08959] | +0,26838 [−0,02743 đến +0,62657] |
| 0,50 | DFT0, w=1 | +0,09183 [+0,07604 đến +0,10758] | +1,49943 [+1,23288 đến +1,79311] |
| 0,75 | Blend cùng PQ | +0,07766 [+0,04328 đến +0,10500] | +0,05809 [−0,26403 đến +0,43513] |
| 0,75 | DFT0, w=1 | +0,12461 [+0,10471 đến +0,14472] | +1,51718 [+1,18718 đến +1,86904] |
| 1,00 | Blend cùng PQ | +0,05866 [+0,02889 đến +0,08628] | −0,16973 [−0,61187 đến +0,40236] |
| 1,00 | DFT0, w=1 | +0,13877 [+0,11759 đến +0,16023] | +1,43593 [+1,05191 đến +1,84325] |

CI95 so blend có điều kiện trên các lượt có giao. CI95 so DFT0 trong bảng dùng đủ 10.000 lượt. CSV cũng giữ CI95 so DFT0 trên cùng những lượt khớp blend. [Mọi nghiệm PQ](operating_crossings.csv)

Ở w=0,50, sai số cosin xband so với S tăng +0,00966209 [CI95 +0,00155975 đến +0,02557389] trên tám nguồn/chín cặp, biên trên +0,00507621. Raw KL so với S tăng +0,00027808 [CI95 +0,00018413 đến +0,00038193] trên 28 nguồn/140 cặp, biên trên +0,00027433. C2-141 xếp điều kiện phát triển theo điểm ước lượng.

Hai panel bổ sung là toàn DEV_FIT32 (32/224) và bản phối của 17 nguồn có giọng (17/119). Bảng theo nguồn ghi độ phủ theo metric. Bảng chín biến thể xband giữ alias PCM của w=0. [Điểm theo nguồn](round_two_source_arm_metric.csv) · [Số đo từng biến thể xband](round_two_xband_variants.csv)
