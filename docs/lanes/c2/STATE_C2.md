# C2 theo v34 và HANDOFF_v35
UTC 2026-11-21T19:44:10Z
C1 đã tích hợp FREEZE C2-147 tại 7be2765ac0. E3, IAD-S và shuffle có 1.120 waveform mỗi hệ trên 32 nguồn/224 biến thể. E3 vòng một đã khóa ở w=0,25, checkpoint 6794d3ff, gói 9354778c61.
E3 6794d3ff và IAD-S 3620ef3b có 229.856 tham số học, 2.000 bước/147 TRAIN. DFT0 a4ab42e15c0d tại w=1 có 78.122.626 tham số học.
Lưới blend 16 mức ở w E3=0,25 trên DEV_FIT32. E3 trừ blend +0,03849 Mel [0,02957 đến 0,04832] và +0,24981 dB [0,09602 đến 0,45670], 9.307/10.000 lượt có giao.
Trên FOCUS 28/140, α=0,10564, ΔMel +0,03422 [−0,00446 đến 0,04403], ΔMulti-Mel-SNR +0,26265 dB [−0,03767 đến 0,53758], 8.422/10.000 lượt có giao. 803 lượt chỉ giao nội điểm.
Trên FOCUS tại PQ của E3 w=0,25, mức lợi nhỏ hơn so IAD-S và shuffle là +0,03294 Mel và +0,56102 dB trong 6.462 lượt khớp chung. Khi yêu cầu thêm blend, E3 thắng trên cả hai fidelity trong 6.334/6.462 lượt.
C3-v34-092 xác nhận K4. Ở cùng PQ ấy, mức lợi ViSQOL nhỏ hơn so hai đối chứng trên 32 nguồn là +0,03652 MOS-LQO [0,01587 đến 0,06484], 8.171/10.000 lượt. Trên FOCUS là +0,05096 [0,02883 đến 0,08143], dương trong cả 6.462 lượt khớp chung.
Trên bản phối 17 nguồn có giọng/119 biến thể, ΔViSQOL ở PQ khớp là +0,04492 [0,01867 đến 0,06448], 4.667/10.000 lượt. CI95 tính trên các lượt có giao.
C3-v34-100 xác nhận K4 của hiệu R so blend. Stem E3 đã ghép đủ 17/17 nguồn, 119 biến thể. Tại PQ của E3 w=0,25, hiệu R so blend 16 là +4,65 / +4,84 / +5,22 điểm % với HTDemucs / SCNet-small / Mel-Band RoFormer trên 9.282 lượt. Cả ba CI95 có điều kiện dương. E2 oracle có 2 nguồn/14 cặp.
Khi ghép blend 16, IAD-S và shuffle trên 17 nguồn có giọng ở w=0,25, stem E3 gần C hơn ở mọi đối chứng và bộ tách trong 4.610/4.635 lượt khớp chung. C3-v35-008 đã xác nhận 8.812/10.000 lượt đạt đồng thời hai fidelity bản phối trước blend/DFT0 và khoảng cách stem trước blend theo cả ba bộ tách.
Ở 8 nguồn/9 biến thể xband đơn và PQ của E3 w=0,25, so IAD-S có 8.756 lượt khớp. Trong 8.695 lượt, cả hai fidelity tăng và sai số cosin của E3 cao hơn qua mọi nghiệm IAD-S. So với blend 16 tại cùng PQ riêng của xband, chỉ 515/7.832 lượt có cả hai fidelity cao hơn, hai CI95 chứa 0.
Trên xband đơn 8 nguồn/9 cặp tại PQ của prompt-vocal w=0,50, so blend 16 cho ΔMel −0,09583 [−0,12755 đến +0,13838], ΔSNR +2,87561 dB [+0,09465 đến +3,84357], cả hai cao hơn trong 837/10.000 lượt, 7.395 lượt có giao. Cùng PQ này ngoài miền đường E3 trung bình, 4.024/10.000 lượt khớp.
Vòng hai có một ứng viên và hai ablation cùng 459.812 tham số, seed 20333. Trên tám cửa sổ TRAIN, loss full trừ no-prompt −0,00154 [−0,00862 đến +0,00393], full trừ no-vocal −0,00967 [−0,02362 đến +0,00247].
Ba arm H-C1 đã đủ 2.000 bước trên 147 nguồn TRAIN. Checkpoint prompt-vocal 5868c197dcaa, no-vocal 738b5e3d9b33 và no-prompt 51bcbdcc9b7a. Hai bản render đang chạy. C2 có thể phân tích riêng từng ablation cho cả bản phối và stem ba separator khi C3 giao điểm.
C2 khóa prompt-vocal tại w=0,50 theo nhánh mô tả của C2-141. Trên 28 nguồn/140 cặp FOCUS, điểm này thắng 9.363/10.000 lượt trước blend và DFT0, với 232 lượt thiếu giao. Cả bốn w vượt biên xband. Ở w=0,50 raw KL cũng vượt biên.
C3-v35-016 khớp C2-149 trên FOCUS. Ở cùng PQ với E3, toàn panel ΔMel +0,00278 [−0,02953 đến +0,01377], ΔSNR +0,01947 dB [−0,02590 đến +0,09652], 9.990 lượt giao. C2-152/153 giao kết quả phân rã ở ea3f501d63. Chín biến thể xband góp +0,00027 Mel và +0,00877 dB, 131 biến thể còn lại góp +0,00251 và +0,01070 dB, các CI95 thành phần đều chứa 0.
C3-v35-004/006 đếm trực tiếp số lượt E3 w=0,25 thắng cả hai fidelity trước blend và DFT0. Trên 10.000 lượt mỗi panel, có 9.295 lượt thắng ở DEV_FIT32, 8.034 ở FOCUS và 8.814 trên bản phối của 17 nguồn có giọng. C1-128 giữ DEV_GATE của E3 đóng, 0 lần mở.
C1-143 giữ G1 đóng cho C2-147 ở năm cỡ mẫu 64–256, 0 lần mở. C3 đã tính lại cả năm cận trên power ở 6dcada0539. Tại n=256 là 34,04% [CI95 Monte Carlo 33,12 đến 34,97]. C3 tiếp tục ViSQOL, FAD, vocal và E0 toàn luật.
END_REASON=ACTIVE_WORK
