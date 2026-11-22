# G1 v35 · Giữ DEV_GATE đóng cho E3 và H-C1

C1 giữ G1 đóng cho H-C1 đã khóa ở w=0,50. Power toàn luật đạt cao nhất 22,91% [CI95 Monte Carlo 22,10% đến 23,74%] tại n=256 trong năm cỡ mẫu đã định, theo phân bố 28 bài DEV_FIT/140 cặp FOCUS. **Số lần mở DEV_GATE bằng 0.** [Kết quả E0 đủ luật](#power-đủ-mười-hai-điều-kiện-của-h-c1)

Ở w=0,25, lưới 16 mức đã qua K4 trên 32/224 và 28/140. Cả hai khoảng của hiệu E3 trừ blend trên FOCUS chứa 0 ở những lượt khớp PQ. E0 đã hoàn tất 325 kịch bản. C1 giữ cổng đóng cho E3 vì cả bốn w dương đều dưới 80% ở mọi n đã xét. Ở w=0,25, tỷ lệ GO theo kịch bản thiết kế là 12,81% tại n=128 và 48,05% tại n=256. C2 đã khóa điểm H-C1 vòng cuối trên DEV_FIT. [Power toàn luật](#power-của-toàn-luật-g1-trên-e3) [Kết quả lưới đã khóa](#kết-quả-trên-lưới-16-mức-đã-khóa) · [Quyết định thiết kế](#quyết-định-thiết-kế-trước-lần-mở-đầu)

## Quyết định trước outcome theo bàn giao v35

E0 của E3 đủ để quyết định giữ cổng đóng. C2-141 đã khóa E3 vòng một tại w=0,25 với checkpoint `6794d3ff`; C4 đã khóa blend 16 mức và DFT0 w=1. Tập cỡ mẫu khả thi của E3 rỗng theo tiêu chí power toàn luật 80% đã định. Số lần mở vẫn bằng 0. E3 ở w này làm mốc phát triển cho vòng cuối. [Quyết định E0 cho E3](#power-của-toàn-luật-g1-trên-e3)

C2-147/148 đã FREEZE ứng viên `IAD_PLABELS_VSTEM_SONIC_w0500`, checkpoint `5868c197dcaa`, ở w=0,50 theo nhánh mô tả của C2-141. Các w=0,25/0,50/0,75 thuộc biên Pareto. Cả bốn mức dương có ước lượng sai số xband ngoài biên. Trên 28 nguồn FOCUS/140 cặp, điểm đã khóa có 9.363/10.000 lượt vượt cả blend 16 khớp PQ và DFT0 w=1 ở cả hai fidelity. Có 9.768 lượt khớp và 232 lượt thiếu giao. Trước blend, ΔMel-SSIM +0,07014 [CI95 +0,03734 đến +0,08959] và ΔMulti-Mel-SNR +0,26838 dB [−0,02743 đến +0,62657]. Sai số xband trừ S đạt +0,009662 [CI95 +0,001560 đến +0,025574] trên 8 nguồn/9 cặp (biên +0,005076). KL trừ S đạt +0,000278 [CI95 +0,000184 đến +0,000382] trên 28/140 (biên +0,000274). Hai CI95 đều chứa biên tương ứng. C3-v35-012 tính lại từ điểm gốc và khớp toàn bộ số đếm, hiệu, CI95 cùng sáu chỉ số bảo vệ đã đo tại điểm đã khóa. [K4 của điểm đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv) · [K4 của sáu chỉ số bảo vệ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_guard_k4.csv) · [FREEZE của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json) · [Điểm ghép của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_points.csv) · [Các biên trên FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_guards.csv)

Trong C2-149, C2 ghép đường E3 theo w tại chính PQ của prompt-vocal w=0,50 trên FOCUS 28 nguồn/140 cặp. E3 khớp ở w=0,50198. H-C1 trừ E3 đạt +0,00278 Mel-SSIM [CI95 −0,02953 đến +0,01377] và +0,01947 dB Multi-Mel-SNR [−0,02590 đến +0,09652]. Có 9.990 lượt khớp và 6.480/10.000 lượt tăng cả hai fidelity. Cả hai khoảng đều chứa 0. Nếu dùng hai điểm đã khóa (H-C1 w=0,50 và E3 w=0,25), chênh PQ là −0,03646 [CI95 −0,07096 đến −0,00120]. C3-v35-013 đã tính lại hai hiệu từ điểm từng biến thể và xác nhận cả hai số đếm. C1-142 hoàn tất. [C3 tính lại H-C1 so với E3 tại cùng PQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-reference-k4-r1/frozen_e3_reference_k4.csv)

C3-v35-011 giao 75/75 kịch bản hiệu chuẩn kiểm định blend. Ở w=0,50 và ΔPQ quan sát so với DFT0 (+0,05127), hai bộ hiệu chuẩn và kiểm tra (mỗi bộ 10.000 lượt) có lần lượt 2 và 1 lượt thiếu giao ở n=128, cùng 0 lượt ở n=256. Khi ΔPQ=0, tỷ lệ bác bỏ ít nhất một giả thuyết blend dưới null là 1,37% [CI95 Monte Carlo 1,16% đến 1,62%] ở n=128 và 1,10% [0,91% đến 1,32%] ở n=256. [Hiệu chuẩn dưới giả thuyết không](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-matched-null16-r1/matched_null_calibration.csv) · [Hồ sơ E0](E0_INTAKE.md)

**Mọi lượt bootstrap mất giao PQ tính là không thành công.** Trên mỗi lượt C3 tính lại PQ đích, mọi giao điểm trên 16 nút theo thứ tự α và đối chứng mạnh nhất riêng cho từng fidelity. Nếu đường trung bình thiếu giao, hiệu khớp PQ bỏ trống và điều kiện GO về blend chưa đạt. Nếu một lượt thiếu giao, lượt đó đóng góp 0 vào số lượt vượt đối chứng, đồng thời vẫn nằm trong mẫu số B. Báo số có giao/B, số thiếu giao/B, số vừa có giao vừa thắng/B và CI95 hiệu trên các lượt có giao. Dùng cùng chỉ số nguồn cho cả hai fidelity, blend, DFT0 và các guard. Trong hiệu chuẩn null, mỗi lượt mất giao tính về phía bất lợi trước Holm theo cách C3 đã thử trên E0. GO vẫn cần bốn kiểm superiority và toàn bộ NI. [Hiệu chuẩn và cận p do thiếu giao](#hiệu-chuẩn-hai-phép-kiểm-blend-khi-thiếu-giao) · [Cài đặt của C3](../../src/lanes/c3/joint_power_v34.py)

Trên FOCUS 28 nguồn/140 cặp tại PQ đo được của E3 w=0,25, cả Mel-SSIM và Multi-Mel-SNR vượt blend trong 8.034/8.422 lượt có giao (95,39%). Tính 1.578 lượt thiếu giao là không thành công cho 8.034/10.000 (80,34%). Đây là tần suất thắng hai thước đo trước blend khi lấy lại các nguồn FIT đã quan sát. Power toàn G1 còn đòi bốn kiểm superiority, mọi NI và hiệu chuẩn dưới giả thuyết không trên panel giả lập cỡ n. Ở n=256, xác suất theo kịch bản thiết kế là 48,05% [CI95 Monte Carlo 47,07% đến 49,03%]. Hai con số trả lời hai câu hỏi khác nhau khi C2 xếp điểm phát triển và khi C1 chọn n. [Phân hoạch của C2](../../outputs/lanes/c2/v34_blend16_support_partition.csv) · [Mô phỏng toàn luật của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv)

### Cận trên power của H-C1 trước cổng

**C1-143 giữ DEV_GATE đóng cho C2-147.** C3-v35-017/018 mô phỏng 65 kịch bản cho đúng ứng viên prompt-vocal w=0,50. Trong kịch bản thiết kế, hiệu thật so với mỗi đối chứng là +0,03 Mel-SSIM và +0,5 dB Multi-Mel-SNR. Chênh PQ với DFT0 và các hiệu bảo vệ đều bằng 0. C3 lấy mẫu đều theo 28 nguồn FOCUS/vocal của DEV_FIT (140 cặp), dùng một bộ hiệu chuẩn và một bộ kiểm tra độc lập, mỗi bộ 10.000 lượt.

| Số nguồn giả lập | Qua bốn kiểm fidelity sau Holm / 10.000 | Qua cả mười kiểm / 10.000 | Cận trên power toàn luật, % [CI95 Monte Carlo] |
|---:|---:|---:|---:|
| 64 | 8.396 | 56 | 0,56 [0,43 đến 0,73] |
| 90 | 9.154 | 162 | 1,62 [1,39 đến 1,89] |
| 128 | 9.642 | 830 | 8,30 [7,78 đến 8,86] |
| 192 | 9.923 | 1.982 | 19,82 [19,05 đến 20,61] |
| 256 | 9.991 | 3.404 | 34,04 [33,12 đến 34,97] |

C3-v35-019 tính lại năm hàng thiết kế từ điểm gốc bằng ngưỡng hạng nguyên và khoảng Wilson. Cả hai số đếm và CI95 đều khớp ở cả năm n. [K4 độc lập của năm cỡ mẫu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-design-power-k4-r1/frozen_design_power_k4.csv)

Bốn kiểm fidelity so ứng viên với blend 16 mức tại PQ khớp và DFT0 w=1, dùng Holm ở α=0,0125. Sáu kiểm không kém hơn gồm PQ trước DFT0, raw KL và sai số dark, xband, comp, volume trước S. Mọi lượt qua toàn luật phải thuộc nhóm qua mười kiểm này và qua thêm ViSQOL cùng FAD-CLAP trên chính lượt đó. Khoảng Wilson chỉ lượng hóa sai số Monte Carlo ở phân bố FIT và bộ hiệu chuẩn đang dùng. Có 25/256 nguồn GATE thuộc các tổ hợp nhãn vắng ở FIT. [65 kịch bản E0 của H-C1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv) · [Hiệu chuẩn dưới giả thuyết không](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-matched-null16-r1/matched_null_calibration.csv)

Độ nhạy cho biết cận trên phụ thuộc vào các hiệu chất lượng giả định. Ở n=256, khi giữ hai hiệu fidelity thiết kế và ΔPQ=0, có 3.404/10.000 lượt qua cả mười kiểm nếu raw KL và bốn sai số thuộc tính đều trung tính. Thay riêng hiệu raw KL trừ S bằng +0,00027808 quan sát trên FIT còn 29/10.000 lượt, tức 0,29% [CI95 MC 0,20% đến 0,42%]. Nếu bốn sai số thuộc tính cũng lấy trung bình FIT thì có 0/10.000 lượt qua [CI95 MC 0% đến 0,0384%]. Trong kịch bản khác, giữ các hiệu bảo vệ trung tính nhưng đặt ΔPQ=−0,025 cho 859/10.000 lượt, tức 8,59% [8,06% đến 9,16%]. Các hàng dùng 28 nguồn FIT/140 cặp và cùng biên đã đăng ký. Việc thay đồng thời bốn sai số thuộc tính chỉ cho biết ảnh hưởng chung của nhóm. [Các hàng tại n=128 và 256](../v34/P1_PARETO.md#độ-nhạy-theo-pq-và-raw-kl) · [65 kịch bản E0 của H-C1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv)

C1 kết thúc việc chọn cỡ mẫu cho lần FREEZE này. Quyết định C1-143 dựa trên cận trên trước khi có ước lượng đủ luật. Chỉ một verdict KILL trên DEV_GATE mới mở D2.

### Power đủ mười hai điều kiện của H-C1

C3-v35-034 đã ghép ViSQOL và FAD-CLAP vào cùng lượt nguồn của mười phép kiểm ban đầu. Thiết kế dùng phân bố 28 bài DEV_FIT/140 cặp FOCUS, giả định tăng +0,03 Mel-SSIM và +0,5 dB trước mỗi đối chứng, ΔPQ bằng 0 và các hiệu bảo vệ bằng 0. Mỗi cỡ mẫu dùng 10.000 lượt hiệu chuẩn và 10.000 lượt thử độc lập. Cả 65 kịch bản đều khớp số lượt qua bốn và mười phép kiểm của mô phỏng cũ.

| n giả lập | Qua 4 kiểm fidelity | Qua 10 kiểm | Qua cả 12 kiểm / 10.000 | Power toàn luật, % [CI95 Monte Carlo] |
|---:|---:|---:|---:|---:|
| 64 | 8.396 | 56 | 9 | 0,09 [0,05 đến 0,17] |
| 90 | 9.154 | 162 | 47 | 0,47 [0,35 đến 0,62] |
| 128 | 9.642 | 830 | 277 | 2,77 [2,47 đến 3,11] |
| 192 | 9.923 | 1.982 | 1.055 | 10,55 [9,96 đến 11,17] |
| 256 | 9.991 | 3.404 | 2.291 | 22,91 [22,10 đến 23,74] |

Ở n=256, 1.113 lượt đã qua mười kiểm trượt ít nhất một trong hai điều kiện ViSQOL và FAD-CLAP. Cả năm n đều dưới mục tiêu 80% trong mô hình FIT. C1-143 giữ G1 đóng cho cấu hình này. C3-v35-037 đã tái lập các tử số qua 4, 10 và 12 kiểm cùng khoảng Wilson của toàn luật ở cả năm n. [Năm hàng kiểm độc lập](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv) · [65 kịch bản E0 của điểm đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv)

### Độ nhạy của PQ theo nhãn ở điểm H-C1 đã khóa

C1-148 hoàn tất ở C3-v35-027. Trên 28 bài FOCUS của DEV_FIT (140 cặp), H-C1 w=0,50 trừ DFT0 w=1 đạt +0,05127 PQ [CI95 −0,08226 đến +0,17339] khi mỗi bài có cùng trọng số. Cân lại chính các bài FIT theo 15 tổ hợp nhãn có đại diện cho hiệu +0,12736 [CI95 có điều kiện +0,00244 đến +0,25055]. Khoảng thứ hai giữ cố định số nguồn đích của từng tổ hợp và giá trị của bài FIT ở mỗi ô đơn. Bảy ô đơn đại diện cho 123 nguồn đích. Tám ô vắng ở FIT chứa 25 nguồn. Phạm vi ước lượng là 231/256 nguồn có đại diện. [Số bài và trọng số của 23 tổ hợp](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/dft0_pq_profiles.csv)

Với ΔPQ thật bằng 0, C3 ước lượng power của riêng phép kiểm PQ không kém hơn DFT0 tại biên −0,05 và α một phía 0,0125. Mô hình dùng kiểm t ghép trên nguồn độc lập và xấp xỉ phân bố hiệu bằng phân phối chuẩn cùng trung bình và phương sai. SD gộp trong các ô có nhiều bài FIT là 0,42371 với 13 bậc tự do.

| SD giả định trong bảy ô đơn | SD của hiệu PQ sau khi cân lại | Power ở n=231 | n cần cho 80% |
|---|---:|---:|---:|
| 0 | 0,41431 | 33,83% | 656 |
| 1 × SD gộp | 0,51696 | 21,79% | 1.019 |
| 2 × SD gộp | 0,74433 | 11,01% | 2.109 |

Với SD ô đơn bằng SD gộp ở n=231, power của kiểm PQ là 6,55% nếu Δ thật bằng −0,025 và 99,84% nếu gán cho Δ thật đúng tâm FIT đã cân lại (+0,12736). C3 đã kiểm lại cả 24 kịch bản từ điểm từng cặp. Tất cả điểm đo đều thuộc DEV_FIT. Với toàn bộ 256 nguồn, hiệu và phương sai ở 25 nguồn ngoài phần có đại diện còn chưa biết. Quyết định C1-143 giữ G1 đóng. [Kết quả của từng kịch bản và CI95 của hai trung bình](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/dft0_pq_power.csv)

### Cận số lượt E3 vượt cả blend và DFT0

Trước khi C3 đếm trực tiếp ở điểm E3 đã khóa (w=0,25), C1-139 suy ra hai cận cho số lượt mà cả Mel-SSIM lẫn Multi-Mel-SNR cao hơn cả blend và DFT0. Mỗi panel có 10.000 lượt nguồn. C2 và C3 sắp xếp nguồn theo ID rồi dùng cùng hàm lấy mẫu với seed 20261120. Lượt không có giao blend được tính là thất bại. [Phân hoạch của C2](../../scripts/lanes/c2/blend_support_partition.py) · [Các hiệu trực tiếp của C3](../../src/lanes/c3/e3_comparisons_v34.py)

| Panel thăm dò | Nguồn / cặp | E3 trừ DFT0, ΔMel [CI95] | E3 trừ DFT0, ΔSNR (dB) [CI95] | Thắng blend ở cả hai fidelity / tổng | Cận C1-139 / tổng | Đếm trực tiếp của C3 / tổng |
|---|---:|---:|---:|---:|---:|---:|
| FOCUS/vocal | 28 / 140 | +0,03796 [+0,03013 đến +0,04562] | +1,22691 [+1,04095 đến +1,41909] | 8.034/10.000 | 7.534–8.034 / 10.000 | 8.034 / 10.000 |
| DEV_FIT32 | 32 / 224 | +0,04279 [+0,03491 đến +0,05115] | +1,10376 [+0,94112 đến +1,27091] | 9.295/10.000 | 9.045–9.295 / 10.000 | 9.295 / 10.000 |

Phân vị 2,5% của 10.000 giá trị được nội suy giữa hạng 250 và 251 khi xếp tăng dần. Nếu phân vị này dương thì có nhiều nhất 250 lượt có hiệu bằng 0 hoặc âm. Trên FOCUS, cả hai cận dưới trước DFT0 đều dương, nên khi thêm DFT0 có thể mất tối đa 500 trong 8.034 lượt đã thắng blend. Trên DEV_FIT32, hiệu SNR trước DFT0 dương trên từng nguồn, nhỏ nhất +0,29622 dB sau khi trung bình bảy biến thể. Vì mọi trung bình lấy lại nguồn đều dương ở SNR, chỉ điều kiện Mel có thể loại lượt, tối đa 250 trong 9.295 lượt. [Điểm theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/source_arm_metric.csv) · [CI95 DFT0 đã tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-k4-r1/dft0_k4.csv) · [Số lượt thắng blend](../../outputs/lanes/c2/v34_blend16_support_partition.csv)

C3-v35-003 đếm trực tiếp trên 28 nguồn/140 cặp FOCUS. Ở w=0,25, E3 vượt DFT0 ở cả hai fidelity trong toàn bộ 10.000 lượt. Trong 1.966 lượt không thắng cả bốn phép so, 1.578 lượt thiếu giao PQ và 388 lượt có giao nhưng có ít nhất một hiệu trước blend bằng 0 hoặc âm. Hai CI95 trước blend đều chứa 0 khi tính trên 8.422 lượt có giao. [Số đếm của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_points.csv)

C3-v35-006 khép ô đếm trực tiếp ở DEV_FIT32. Trên 32 nguồn/224 cặp, 693 lượt thiếu giao và 12 lượt có giao nhưng trượt ít nhất một chỉ số trước blend. Trên bản phối của 17 nguồn có giọng/119 cặp, E3 thắng cả bốn phép so trong 8.814/10.000 lượt, với 718 lượt thiếu giao và 468 lượt có giao trượt blend. Cả hai panel đều vượt DFT0 ở hai fidelity trong 10.000 lượt. Trên panel 17 nguồn, E3 trừ blend đạt +0,03696 Mel-SSIM [CI95 +0,01562 đến +0,04672] và +0,23319 dB Multi-Mel-SNR [−0,03597 đến +0,52512], tính trên 9.282 lượt có giao. C3 tính lại PQ đích và đường blend theo từng panel. H-C1 vẫn dùng FOCUS để chọn w. [Số đếm và CI95 của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv) · [Nghiệm trên đường trung bình](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-fit-vocal-r1/operating_crossings.csv)

Ở w=0,25, cả tám ước lượng điểm của E3 ở phía cho phép của biên phát triển. Trên 28 nguồn/140 cặp, FAD-CLAP trừ S đạt −0,05600 [CI95 −0,10373 đến −0,01555] với biên trên +0,02. Trong tám chỉ số, xband là chỉ số duy nhất có CI95 vươn qua biên. Trên 8 nguồn/9 cặp xband đơn, sai số cosin trừ S đạt +0,004317 [CI95 +0,000445 đến +0,012647] với biên trên +0,005076. Khoảng này dùng 9.998/10.000 lượt lấy lại 28 nguồn FOCUS có ít nhất một nguồn xband. [Bảy chỉ số do C3 giao](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_guards.csv) · [FAD-CLAP cùng panel](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

Ở w=0,50, E3 thắng cả bốn phép so trên 9.191/10.000 lượt. Hai ước lượng điểm vượt biên bảo vệ. Trên 28 nguồn/140 cặp, KL trừ S tăng +0,000312 [CI95 +0,000217 đến +0,000413], so với biên +0,000274. Trên 8 nguồn/9 cặp xband đơn, sai số cosin trừ S tăng +0,00777 [CI95 +0,00145 đến +0,02030], so với biên +0,00508. Cả hai CI95 bao gồm biên tương ứng. C2 đã khóa E3 ở w=0,25 trước phép đếm này. Với H-C1, C2 dùng số đếm trên các lượt chung cùng các guard để chọn w, sau đó C3 mới ước lượng power toàn luật cho ứng viên. [Hiệu và biên theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_guards.csv)

## Quần thể và điểm vận hành

FOCUS đã khóa tại `0096927e2665a03bf21786d93b3a0c1c21c72ce6`. Bốn loại là dark, xband, comp, volume. Lấy hợp hàng đơn lỗi đủ điều kiện với tất cả các hàng của nguồn có nhãn vocal. Khử trùng hàng, trung bình trong nguồn rồi cân đều nguồn. Có 256 nguồn đủ điều kiện trong DEV_GATE và 522 trong CONFIRM. Đây là số có thể lấy, chưa ấn định số đem chấm. Mười lăm loại ngoài FOCUS được báo trong bảng đủ 19 loại. Chúng không có quyền đổi verdict. Panel vocal có phân tích riêng theo ba separator. [Quy tắc chọn và đếm](../v34/FOCUS_v34.md)

C4-v34-008 đã giao cho C3 các waveform của blend 16 mức, M1 và POST trên đủ 32 nguồn DEV_FIT, 224 cặp. C4-v34-007 đã giao DFT0 trên cùng các cặp. DeepAFx-ST có 17 cặp trên 16 nguồn. Cả ba yêu cầu chấm thuộc DEV_FIT. [Lưới α và POST](../../outputs/lanes/c4/requests/v34_post_full.json) · [DFT0](../../outputs/lanes/c4/requests/v34_dft0_full.json) · [EQ trên FOCUS](../../outputs/lanes/c4/requests/v34_focus_full.json)

C4 đã khóa các đối chứng ở `314f0566aa` trước khi chấm năm mức blend mới. Lưới cho G1 gồm 16 mức α, từ 0 đến 0,50 cách 0,05 rồi 0,60, 0,70, 0,80, 0,90 và 1. DFT0_SONIC dùng latent dự đoán, tắt X, cố định w=1 và checkpoint `a4ab42e15c0d`. M1 dùng 40 bước Adam với tốc độ học 0,05. POST dùng Apollo cấu hình 2 trên S. DeepAFx-ST Jamendo là đối chứng phụ cho dark/xband đơn lỗi. C2-141 đã khóa E3 vòng một. Với ứng viên vòng cuối, C2 giao riêng checkpoint, commit và w đã chọn. C3 pin harness, support, membership từng sự kiện, endpoint và phiên bản FOCUS. Các nguồn của split nội bộ thuộc danh mục huấn luyện SonicMaster. [Cấu hình C4-v34-005](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/314f0566aab60d1fef38d19a3b8d8a14ba8e7362/docs/lanes/c4/BASELINE_FREEZE_v34.md)

## So sánh chính

- **Blend tại PQ khớp.** Ở PQ của điểm IAD đã freeze, so Mel-SSIM và Multi-Mel-SNR với đường blend. Nội suy giữa hai alpha kề trong thứ tự alpha, tính lại PQ và hai phép nội suy trong từng draw theo nguồn. Khi nhiều đoạn cắt mục tiêu, muốn phát biểu vượt đường biên thì đánh bại giá trị fidelity tốt nhất của các đoạn hợp lệ cho từng endpoint. Không ngoại suy. Đoạn phẳng đúng tại PQ mục tiêu thì dùng đầu mút mạnh hơn cho từng endpoint. Thiếu giao hoặc bootstrap mất support phải báo đầy đủ, chưa được tuyên bố superiority. C3 hiệu chuẩn functional và cách xử lý draw không xác định trên E0 trước LOCKED. [Kế hoạch thống kê](STATS_PLAN.md)
- **DFT0.** Trên cùng nguồn, latent, support và ngân sách huấn luyện, yêu cầu IAD hơn DFT0 trên cả hai endpoint fidelity và giữ PQ trong biên NI đã khóa. DFT0 là điểm vận hành đo thực. Tách nhãn E2 oracle khỏi E3 thực dụng. Báo riêng khác biệt số tham số học.
- **So với S.** Bỏ hai ngưỡng +0,03 Mel-SSIM và +0,5 dB so với S khỏi GO. Blend alpha 0,2 đã vượt cả hai ngưỡng trên E0 thăm dò bốn nguồn. Vẫn báo các hiệu IAD − S để giải thích độ lớn thực tế. [Số và CI95 của E0](E0_REVIEW.md)
- **Quy lợi ích cho thông tin trong X.** GO là quyết định thực dụng. Chỉ viết rằng thông tin riêng trong X mang lại lợi ích khi IAD hơn đối chứng IAD-S cùng kiến trúc và recipe trên hai endpoint ở PQ khớp. S được tạo từ X, nên contrast IAD-S kiểm phần dữ liệu waveform có thêm ngoài thông tin đã truyền qua S. C2/C4 freeze w hoặc lưới và support trên DEV_FIT; C3 ước lượng với cùng các source draw. Nếu thiếu support hoặc contrast, bài chỉ được nói về lợi ích của cấu hình IAD. IAD-shuffle kiểm tra thông tin gắn đúng với từng nguồn, bổ sung bằng chứng cho diễn giải này. DFT0 có số tham số khác nên không thay IAD-S cho claim cơ chế.

### Câu chữ về giọng hát và tầng VAE

R của C3 so với S đo mức giảm sai khác giọng của toàn pipeline trên phần vượt sàn F. Với câu hỏi riêng về VAE, đối chứng phù hợp là cùng latent sạch: ở E2, giữ E(C) cố định rồi so d(Cv sạch) với d(IAD oracle) đến giọng của C trong cùng separator. Một tỷ lệ mô tả có thể dùng tử số mean[d(Cv sạch) − d(IAD oracle)] và mẫu số mean[d(Cv sạch) − F], giữ các nguồn và draw chung. Báo hiệu tuyệt đối, từng model, mẫu số và trường hợp không xác định. Đây là contrast bổ trợ khi C3 đã pin trước score tương ứng; bất kỳ phân tích nào có outcome đã thấy phải ghi thăm dò. Không diễn giải R so với S của hệ thực dụng thành tỷ lệ lỗi do riêng VAE gây ra.

C2-121 xét fidelity của cả bản phối trên 17 nguồn có giọng (119 cặp DEV_FIT). Ở w=0,25, PQ đích 7,23186 có giao với cả hai đường trung bình. E3 trừ IAD-S đạt +0,04066 Mel-SSIM [CI95 +0,03282 đến +0,04658] và +0,59327 dB [+0,42194 đến +0,74366], có điều kiện trên 5.225/10.000 lượt. Cận số lượt cùng khớp blend và IAD-S là 4.459–5.225. Riêng sáu nguồn đủ 11 mức blend (42 cặp), chỉ 13/46.656 dãy lấy nguồn có cả hai giao. Endpoint phục hồi giọng dùng khoảng cách của stem và sàn của từng separator theo định nghĩa trên. [Đối chứng IAD-S trên bản phối có giọng](../../outputs/lanes/c2/v34_vocal_mix_controls/iads_matched.csv) · [Cận trên 17 nguồn](../../outputs/lanes/c2/v34_vocal_mix_controls/support_bounds.csv) · [Phân bố trên sáu nguồn](../../outputs/lanes/c2/v34_vocal_mix_controls/exact_support.csv)

C1-090 đã hoàn tất ở C3-v34-070. Trên hai nguồn E2 có giọng, 14 cặp, giữ nguyên E(C) và dùng Cv sạch làm tham chiếu. Tại w=1, R là 26,99% [CI95 24,54% đến 34,43%] với HTDemucs, 27,07% [22,72% đến 43,96%] với SCNet-small và 35,54% [31,09% đến 48,53%] với Mel-Band RoFormer. Mỗi tỷ lệ mô tả phần khoảng cách giọng vượt sàn của vòng codec sạch được lấy lại trên hai nguồn. Câu chữ về hệ thực dụng tiếp tục dựa trên phép đo với latent dự đoán, S và hai đối chứng điều kiện. [Tử, mẫu và khoảng theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-oracle2-resume-r1/oracle_vocal_summary.csv)

C3-v35-028 hoàn tất phép đo tương ứng cho H-C1 w=0,50 trên cùng 17 bài DEV_FIT/119 cặp. Tại PQ bản phối 7,16587, cả ba CI95 của phần phục hồi thêm trước blend đều dương. Cả 9.950 lượt có giao đều có khoảng cách stem nhỏ hơn blend theo ba bộ tách. Có 8.880/10.000 lượt đồng thời đạt tiêu chí bản phối và giọng. Các con số này mô tả endpoint giọng theo bộ tách ở điểm đã khóa. G1 có 0 lần mở. [CI95 theo bộ tách](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_vocal_paired.csv) · [Số lượt theo hai tiêu chí](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_mix_vocal_joint.csv)

## Suy luận và bảo vệ chất lượng

Trước lần mở đầu, C3 lập panel event từ các source ID đủ điều kiện theo FOCUS_SHA. Dùng nhãn vocal và vector bốn cờ thuộc loại để cân bằng nguồn giữa các event; một nguồn xuất hiện trong một panel. Ghi seed/hash thứ tự trước outcome. Phương án dùng hết 256 nguồn cho hai panel 128 có thể cân bằng đồng thời các nhãn đã khóa. Power cho một metric toàn hợp chưa bảo đảm NI bên trong từng loại hoặc chừa đủ panel cho G2. Chỉ xác lập số event, n và nhu cầu nguồn dự phòng sau khi tính đồng thời các điều kiện bằng E0, trước lần mở đầu. [Độ phủ theo từng panel](#khả-năng-chia-hai-panel-128-nguồn)

Đối với bài toán lập kế hoạch, C1 chọn phương án làm việc có hiệu thật +0,03 Mel-SSIM và +0,5 dB Multi-Mel-SNR so với cả blend ở PQ khớp lẫn DFT0, chênh PQ với DFT0 bằng 0, các sai số thuộc tính và quality guard bằng nhau giữa hai hệ. Đây là vector hiệu để ước tính power, không là bốn ngưỡng mean để xử GO. C3 báo thêm kịch bản giảm một nửa hai hiệu fidelity và kịch bản PQ −0,025. Dùng cùng source draw và covariance giữa arms, tái tính FAD và phép ghép trong draw; phần nào chỉ dùng proxy phải ghi tên proxy. C1 sẽ chọn trước n nhỏ nhất khả thi đạt mục tiêu 80% cho cả luật ở kịch bản làm việc, báo sai số Monte Carlo và độ nhạy. Nếu không có n khả thi, xử lý thiết kế khi cổng còn đóng; không tăng n theo outcome.

C3 resample nguồn ghép cặp, cùng draw cho mọi arm và điểm lưới, 10.000 draw, seed 20261120. Báo CI95 mô tả và cận dùng để quyết định riêng. Bốn contrast superiority là hai fidelity × hai comparator. Dùng Holm ở mức alpha cho event theo STATS_PLAN, tối đa 0,0125/event trong ngân sách bốn lần mở của dự án. Cận NI phải cùng hướng “giá trị dương có lợi”, hoặc ghi tường minh cận trên khi metric thấp tốt hơn. Với bốn loại FOCUS, giữ metric đúng loại của SonicMaster (dark, xband, comp, volume), ViSQOL, raw KL, FAD-CLAP toàn functional và PQ. Báo LSD cùng endpoint vocal. Các biên vận hành của v34 được ghi ở hai bảng dưới. Không lấy CI thăm dò từ bốn nguồn làm biên có ý nghĩa cảm nhận.

E0 cần cung cấp độ phân tán và covariance ghép theo nguồn trên DEV_FIT32, support chất lượng, độ ổn định metric, xử lý thiếu và joint-GO power. Các biên NI đã có số. Bản LOCKED còn cần n, danh sách nguồn hoặc quy tắc chia panel cho từng event và hiệu chuẩn suy luận của phép ghép PQ trên DEV_FIT thực dụng. Nếu n cần lớn hơn 256, chỉ xét nguồn dự phòng mù theo quy tắc đã chốt trước cổng. Không mở outcome để chọn n hoặc biên. Tách quyết định dừng vì độ chính xác không đủ khỏi kết luận khoa học về phương pháp.

### Biên chất lượng trước khi mở gate

C1 giữ ba mốc vận hành đã đề xuất ở v33 cho PQ, ViSQOL và FAD, đồng thời hiệu chỉnh raw KL theo đơn vị thực đo ở E0. Chúng dùng cho quyết định phát triển hệ thống, chưa phải ngưỡng khác biệt cảm nhận của người nghe.

| Đại lượng ghép trên hợp FOCUS/vocal | Biên và chiều của cận một phía |
|---|---|
| Audiobox PQ, IAD − DFT0 | Cận dưới > −0,05 điểm PQ. |
| ViSQOL, IAD − S | Cận dưới > −0,02 điểm MOS-LQO theo cùng recipe. |
| FAD-CLAP, IAD − S | Cận trên < +0,02 đơn vị FAD, thiết kế paired_variants, tính lại toàn functional trong từng source draw. |
| Raw KL, IAD − S | Cận trên < +0.0002743315 theo thang **raw**. Nếu bảng biểu diễn KL × 1.000, phải nhân cả hiệu lẫn biên với 1.000. |

Ở 28 nguồn hợp FOCUS, KL của X có cận thấp CI95 là 0.00352236 và KL của S có cận cao 0.00077904. C1 lấy 10% khoảng dương giữa hai mốc này làm biên vận hành cho KL. Đây là thước chia theo mức hiệu chỉnh baseline; CI của hiệu tại gate vẫn lấy từ source draw ghép. Mốc cũ +0,05 raw lớn hơn cả sai số KL trung bình của X. Với FAD, độ lặp anchor nhỏ hơn nhiều so với 0,02, trong khi các contrast hệ thống ở n=4 còn dao động lớn. Cần power của full functional, kể cả độ nhạy của estimator, trước khi quyết n. [E0 theo đúng mask](../../outputs/lanes/c3/devfit32_v34/focus_scores.csv) · [FAD theo nguồn](../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv)

Với FAD trên hợp FOCUS/vocal, số biến thể đủ điều kiện mᵢ thay đổi theo nguồn: nguồn có giọng góp bảy biến thể, nguồn khác có thể chỉ góp một. Mỗi lần rút nguồn i trong một draw n nguồn nhận tổng trọng số 1/n, chia đều thành 1/(n·mᵢ) cho từng embedding của lần rút đó; C lặp đúng cùng hàng và trọng số với candidate. Tính mean và covariance theo các trọng số này cho toàn functional. Nếu recipe dùng covariance mẫu, hệ số chuẩn hóa là 1 − Σw² trên các lần xuất hiện của từng hàng trong draw, kể cả lần rút lặp nguồn. Khi mọi mᵢ bằng nhau công thức trở về covariance mẫu của paired_variants. Tính FAD riêng cho cả bảy hàng của mọi nguồn là một estimand phụ khác.

### Biên theo loại được định nghĩa trước kết quả G1

Với mỗi lỗi đơn FOCUS, dùng sai số thuộc tính thấp tốt hơn của scorer SonicMaster: `attr.dark.abs_error_after`, `attr.xband.cosine_abs_error_after`, `attr.comp.abs_error_after`, `attr.volume.abs_error_after`. Trên các nguồn DEV_FIT đủ điều kiện của đúng loại và cùng support, ký hiệu B là sai số của X trừ sai số của S. Biên đề xuất trước kết quả gate là **10% của phần cải thiện có bằng chứng**: M = 0,10 × max(0, cận dưới CI95 ghép của B). Đây là lựa chọn vận hành của C1, nhằm giữ tối thiểu 90% phần hiệu chỉnh có căn cứ khi cho decoder nhìn X. Không coi biên này là ngưỡng nghe. Khi cận dưới của B không dương thì M=0, ghi rõ biên nghiêm ngặt và kiểm tính khả thi trong E0. C3-v34-012 đã điền bốn biên theo đúng công thức và đúng mask. Dùng giá trị đầy đủ trong CSV khi chấm.

| Loại FOCUS | n nguồn / cặp | B = sai số X − S [CI95] | Biên M cho sai số IAD − S |
|---|---:|---:|---:|
| dark | 8 / 8 | 0.0508401 [0.0175921, 0.0895101] | 0.0017592120777408127 |
| xband | 8 / 9 | 0.1173108 [0.0507621, 0.1896255] | 0.005076212119311095 |
| comp | 5 / 7 | 0.0503555 [0.0260702, 0.0748349] | 0.0026070193946361544 |
| volume | 17 / 18 | 0.1434775 [0.0928376, 0.2009897] | 0.009283760968212257 |

CI95 theo nguồn, 10.000 draw, seed 20261120. Các giá trị này theo đơn vị riêng của thuộc tính. [Bảng E0 theo loại của C3](../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv)

Với hiệu IAD − S thật bằng 0, xấp xỉ chuẩn cho riêng một phép NI cho thấy SD ghép phải không quá M × √n / (z₀,₉₈₇₅ + z₀,₈₀) mới có power xấp xỉ 80%. Ngay cả khi dùng hết nguồn DEV_GATE của từng loại, các trần SD lần lượt là dark 0.00361 (n≤40), xband 0.01509 (n≤84), comp 0.00780 (n≤85), volume 0.02213 (n≤54). Panel tách cho vòng hai làm các trần thấp hơn. Những số này là điều kiện lập kế hoạch từ biên và độ phủ, chưa phải SD quan sát của IAD hoặc joint power.

Ở G1, cận trên một phía của sai số IAD trừ sai số S phải nhỏ hơn M trên từng loại. Chỉ đưa bốn loại đã khóa vào luật AND. PQ và ViSQOL có thang riêng, FAD cần toàn bộ embedding theo nguồn; không dùng cùng công thức phần trăm để gộp chúng. [Scorer SonicMaster dùng trong C3](../../src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py)

### Quyết định thiết kế trước lần mở đầu

Ở phiên bản E3 hiện tại, C1 loại phương án mở G1 ở cả năm cỡ mẫu 64/90/128/192/256 theo kịch bản thiết kế dựa trên cơ cấu FIT. Bảy điều kiện NI đã đặt trần dưới 80% tại mọi w dương; phép t riêng PQ ở w=0,25 cần 328 nguồn khi dùng SD điểm FOCUS 0,29220. Đây là quyết định về khả năng của thiết kế trước khi có outcome GATE. H-C1 của C2 là vòng phát triển trên TRAIN/DEV_FIT, với số lần mở gate bằng 0. [Trần bảy NI](#khả-năng-đạt-đồng-thời-bảy-điều-kiện-không-kém-hơn)

Khi C2 giao ứng viên vòng hai, dùng lại quần thể, estimand, biên và kịch bản làm việc đã định để tính E0 cho chính ứng viên. Với hai panel nguồn độc lập, cỡ mẫu đã chọn cho hai lần mở phải cộng lại không quá 256, và mỗi phép NI theo loại phải có đủ nguồn trong từng panel. Trong kịch bản PQ trung tính, σ ghép cần ở mức 0,18166 hoặc thấp hơn để phép PQ riêng đạt 80% ở n=128. Một ứng viên còn phải qua kiểm tra chung bốn fidelity, PQ và toàn bộ safeguard trong thiết kế có thể thực hiện. C2/C4 giữ quyền chọn hệ số và FREEZE. [Kế hoạch H-C1](STATS_PLAN.md#hai-phép-so-đã-định-cho-h-c1-trên-dev_fit)

## Hành động sau mỗi kết cục

| Kết cục | Điều kiện áp dụng sau khi luật đã khóa | Hành động |
|---|---|---|
| GO | Cả bốn superiority đồng thời đạt sau Holm, match PQ xác định và các điều kiện NI chất lượng/loại FOCUS đều đạt. | Sang G2 để đánh giá Pareto theo loại FOCUS và panel vocal, cùng các ablation đã định, sau đó CONFIRM một lần. Chỉ dùng câu chữ quy X khi qua IAD-S. |
| ITERATE, tối đa một lần | Vòng đầu chưa GO, tất cả điểm ước lượng quality/thuộc tính còn trong biên NI và không có harm đã xác nhận. Nếu blend có giao: cả hai mean fidelity so với blend dương, ít nhất một đạt +0,015 Mel-SSIM hoặc +0,25 dB và ít nhất một mean so với DFT0 dương. Nếu không xác định được hiệu tại PQ khớp: cả hai mean so với DFT0 dương, ít nhất một đạt cùng mức nửa hiệu thiết kế. Trường hợp CI NI còn rộng được ghi là chưa đủ chính xác. | C2/C4 sửa trên DEV_FIT, freeze lại. C3 dùng panel độc lập đã pin trước. Không chọn w hoặc alpha từ DEV_GATE. |
| KILL → D2 | Đủ điều kiện áp luật mà không thuộc GO/ITERATE, có harm vượt biên theo luật, hoặc vòng sửa vẫn chưa GO. | C1 soạn D2_PLAN với ít nhất hai mô hình khác. Sự cố hạ tầng trước outcome được khắc phục riêng, số đã lộ vẫn tính là một lần mở. |

### E0 đã giao lần đầu

C3 đã giao fidelity baseline đủ 32 nguồn. Với blend α=0,2 trừ S, chênh lệch Mel-SSIM là +0,0292 [CI95 +0,0238, +0,0352] và chênh lệch Multi-Mel-SNR là +0,512 dB [+0,350, +0,671]. Ở lần giao đầu, PQ đo trên bốn nguồn, hiệu −0,132 [−0,254, −0,035]. R1 còn năm hàng đơn theo nhãn có hidden clipping nên không dùng bảng single_type đó thay cho mask FOCUS đã khóa. Số nguồn đủ 32 của fidelity chưa xác định được biến thiên PQ, giao đường blend hoặc power toàn luật trên quần thể đích. C1 sẽ khóa luật ngay khi E0 đủ để ấn định n và biên; FREEZE từng hệ thống là điều kiện mở sự kiện sau đó. [Bảng độ phân tán của C3](../../outputs/lanes/c3/devfit32_v34/e0_baseline_spread.csv)

C3-v34-020 đã bổ sung PQ cho C, X, Cv_FLOAT và S trên toàn bộ 32 nguồn (224 cặp) và cho 28 nguồn trong hợp FOCUS/vocal. Trên đúng hợp này, S − C là −0,2394 [CI95 −0,4462, −0,0977], X − C là −0,7179 [−0,9246, −0,5187] và Cv_FLOAT − C là −0,8129 [−1,0706, −0,5694]. Tại mốc C3-v34-020, các nội điểm blend và các điểm oracle có PQ trên bốn nguồn. Tại C2-104, C3 đã có đủ waveform E3. C3-v34-061 sau đó đã đo hiệu PQ ghép E3–DFT0 trên cả hai panel. [Điểm đúng mask khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/focus_scores.csv)

### E0 trên hợp FOCUS và panel vocal

Theo C3-v34-006, trên 28 nguồn đủ điều kiện của DEV_FIT32, SD cho hiệu blend 0,2 trừ S là 0,01495 Mel-SSIM và 0,47861 dB Multi-Mel-SNR. Với PQ có bốn nguồn, SD bằng 0,15102. Trong phép t ghép một phía của riêng PQ, biên ứng viên −0,05, alpha 0,0125 và power 80% cho n=90 nếu hiệu thật bằng 0, **n=350 nếu hiệu thật −0,025**, n=42 nếu hiệu thật +0,025. Phương sai là proxy của baseline. Mức 350 lớn hơn cả 256 nguồn DEV_GATE đủ điều kiện. 56/56 lặp PQ cùng waveform khớp chỉ kiểm độ lặp scorer.

Trên mask khóa, với ba w có giao ở các trung bình, thử cố định đoạn blend lân cận đã làm 5.919–7.677 trên 10.000 draw mất support. Không loại các draw này để báo CI. C3 tiếp tục xét lại tất cả đoạn theo thứ tự alpha trong từng draw và hiệu chuẩn sai số ở quần thể đúng. C1 giữ n và joint power thực dụng còn mở. Con số 90 là kịch bản của riêng PQ với phương sai baseline. [Bảng lập kế hoạch](../../outputs/lanes/c3/devfit32_v34/focus_planning.csv) · [Hỗ trợ PQ trên FOCUS](../../outputs/lanes/c3/devfit32_v34/matched_pq.csv)

K4 trên toàn bộ bốn nguồn E2 (28 cặp) đã dựng lại tất cả các đoạn blend ở từng draw. Ở w=0,50/0,75/1,00 có lần lượt 1.239/34/0 draw mất giao. Chỉ w=1 có CI đầy đủ cho cả hai hiệu. Kết quả này thuộc oracle và quần thể bốn nguồn; E0 trên mask FOCUS ở mục trên dùng quần thể hàng khác. [K4 của C3](../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)

FAD-CLAP đã có phép tính tham chiếu `paired_variants` trên bốn nguồn. Cv_FLOAT trừ S bằng +0,3114 [CI95 +0,0738, +0,5776], X trừ S bằng +0,0356 [−0,1311, +0,2352]. Đây là biến thiên giữa các hệ ở cohort nhỏ. Không dùng các giá trị đó như sai số số học hoặc coi chúng là biên NI của IAD. [Kết quả FAD toàn functional](../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv)

### E3 với latent dự đoán trên DEV_FIT32

C3-v34-031 giao đủ năm mức w trên 32 nguồn, 224 cặp. Ở w=1, hiệu E3 trừ S là +0,14525 Mel-SSIM [CI95 +0,12772 đến +0,16138], +0,6341 dB Multi-Mel-SNR [+0,3018 đến +0,9785] và −0,16773 Audiobox PQ [−0,26043 đến −0,06742]. Lần giao đầu của C3-v34-031 đã ghép E3 trừ blend trên bốn nguồn, với 28 cặp toàn panel và 18 cặp trong hợp FOCUS. Lần giao này chỉ có hiệu so với blend trên bốn nguồn. C3-v34-061 đã bổ sung hiệu so với DFT0 thực dụng. [Hiệu ghép theo nguồn của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv)

Trên 28 nguồn FOCUS/vocal, cận dưới CI95 pointwise của KL thô trừ S đã vượt biên lập kế hoạch +0,0002743315 ở w=0,75 (+0,000433) và w=1 (+0,000610). Với xband đơn lỗi, hiệu ở w=1 là +0,01442 [+0,00451 đến +0,02921] trên 8 nguồn. Biên xband +0,005076 nằm trong CI95. Các số DEV_FIT này cung cấp bằng chứng cho lựa chọn của C2/C4 trước freeze. G1 còn đóng. [Sai số theo loại đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv)

### Miền PQ của hai đối chứng trên DEV_FIT

Ở w=0,25, PQ của E3 nằm giữa hai đầu S và X trong 9.032/10.000 lượt trên 32 nguồn (224 cặp) và 7.619/10.000 lượt trên 28 nguồn FOCUS/vocal (140 cặp). Ở w=1, số lượt tương ứng là 9.992 và 9.915. Đây là số lượt tối thiểu có giao trên toàn lưới. C3-v34-052 đã có 11 mức blend trên 12/32 nguồn (84 cặp), gồm 12/28 nguồn của hợp FOCUS/vocal (55 cặp). Các lượt chỉ có giao tại nội điểm, số lượt thực sự mất giao và fidelity tốt nhất tại cùng PQ trên toàn quần thể đều còn thiếu. C3 đã giao ma trận hiệp phương sai của E3 trừ S trên cùng 28 nguồn cho Mel-SSIM, Multi-Mel-SNR, PQ và KL thô tại từng w. C4-v34-007 đã giao đủ 224 waveform DFT0 trên 32 nguồn. C3-v34-061 đã giao cả hai hiệu fidelity, ΔPQ và SD ghép trên đủ 32 nguồn cùng 28 nguồn FOCUS/vocal. [Số đếm hai đầu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv) · [Hiệp phương sai FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_focus_covariance.csv)

C3-v34-056 đếm các nghiệm trên 11 mức α cách nhau 0,1. Với 84 cặp của 12 nguồn, mọi lượt có giao ở cả năm w đều có đúng một α và được hai đầu S/X kẹp PQ. Trên 55 cặp FOCUS/vocal của cùng 12 nguồn, tại w=0,25 có 9.223 lượt được kẹp và 25 lượt chỉ có giao nhờ nội điểm. Trong 9.248 lượt có giao, 39 lượt có ít nhất hai α. Có 752 lượt thiếu giao trên tổng 10.000. Như vậy, ngay trong nhóm được S/X kẹp PQ cũng có ít nhất 14 lượt có nhiều α (39 trừ tối đa 25 lượt chỉ giao ở nội điểm). G1 sẽ dùng kết quả của lưới 16 mức đã khóa trên đúng quần thể. C3 chuẩn bị 588 latent của 84 nguồn DEV_GATE, số điểm GATE bằng 0 tại C3-v34-057. [Số đếm từng panel và mức w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_pq_support.csv)

Ở w=0,25, E3 trừ blend tại cùng PQ trên 12 nguồn/55 cặp FOCUS có +0,03367 Mel-SSIM [CI95 +0,01634 đến +0,04492] và +0,29292 dB [+0,02897 đến +0,64602], có điều kiện trên 9.248/10.000 lượt có giao. Ở w=1, hiệu Multi-Mel-SNR trên cùng mask là +0,38120 dB [−0,13526 đến +1,09247], có điều kiện trên 9.779 lượt. Mọi w vẫn thiếu ít nhất một lượt trên cả hai panel 12 nguồn. Mức độ giao trong tập con này và số đếm hai đầu ở đủ 28 nguồn FOCUS mô tả hai phạm vi khác nhau. G1 vẫn cần hiệu fidelity của toàn panel tại PQ khớp. C3-v34-068 đã chuẩn bị đủ dữ liệu đầu vào của 2.100 biến thể trên 300 nguồn DEV_GATE. Số lần mở và số điểm GATE đều bằng 0. [Tóm tắt blend đã ghép](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv)

C2-117 dùng các đường fidelity trên toàn panel để xác định miền α mà E3 w=0,25 dương trên cả hai hiệu. Miền trên DEV_FIT32 là 0 ≤ α < 0,29631 (32 nguồn, 224 cặp, CI95 của biên [0,16069 đến 0,34238]). Miền trên FOCUS/vocal là 0 ≤ α < 0,23575 (28 nguồn, 140 cặp, CI95 của biên [0,15167 đến 0,35371] theo C2-122). Với luật lấy fidelity tốt nhất cho từng metric trong mọi giao điểm, hai hiệu điểm chỉ có thể cùng dương khi có giao và mọi α có giao đều nằm trong miền của chính panel đó. Ước lượng α ghép trên tám nguồn bổ sung chỉ áp dụng cho cohort của phép ghép. Các miền α theo fidelity không thay đổi điểm vận hành, biên NI hay luật G1. [Miền α](../../outputs/lanes/c2/v34_blend_fidelity_intervals/alpha_intervals.csv) · [Phép ghép trên tám nguồn bổ sung](../../outputs/lanes/c2/v34_blend_fidelity_intervals/extension_matched_pq.csv)

Đối chứng IAD-S kiểm phần thông tin X còn thêm được sau phục hồi qua S. Ở PQ của E3 w=0,25 trên FOCUS, hiệu E3 trừ IAD-S là +0,03294 Mel-SSIM [CI95 +0,02645 đến +0,04165] và +0,56102 dB [+0,39634 đến +0,75309]. Hai khoảng có điều kiện trên 7.586/10.000 lượt ghép được. Ở w=0,75 và 1, PQ trung bình nằm ngoài miền đối chứng trên cả hai quần thể. Mọi w dương đều có lượt thiếu giao. Điều kiện quy lợi ích cho X vẫn chưa đạt. Tại thời điểm đối chiếu IAD-S, C2 ưu tiên xét w=0,25 trên DEV_FIT. Sau đó C2-141 đã khóa E3 tại điểm này. [Đối chứng được C3 tính lại từ output gốc](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv)

C2-118 đánh giá liệu ưu thế trước blend có thể quy cho X bằng cách tính lại cả đường blend 11 mức và đường IAD-S trên cùng 12 nguồn, 84 cặp của DEV_FIT. Ở w=0,25, PQ E3 là 7,57133, blend khớp tại α≈0,09802 và miền IAD-S là [7,58426 đến 7,63570]. Mọi w dương đều thiếu hiệu điểm chung. Trong 10.000 lượt ở w=0,25, 4.089 lượt khớp cả hai đường và 4.088 trong số đó có bốn hiệu fidelity dương. Hai đối chứng cùng khớp ở ít lượt hơn số lượt khớp riêng với blend (9.419). Việc ghép IAD-S riêng trên đủ 32 nguồn dùng một PQ đích khác. C1-114 yêu cầu C3 tính cùng nguồn và cùng hàng cho phép quy lợi ích trên toàn DEV_FIT32 và FOCUS/vocal. Bốn phép kiểm GO thực dụng vẫn so với blend và DFT0. [Miền PQ và CI95 có điều kiện](../../outputs/lanes/c2/v34_blend_iads_common_pq.csv)

C2-120 đã xét riêng hai panel đầy đủ. Ở w=0,25, PQ E3 nằm trong miền IAD-S và giữa S và X trên cả 32 nguồn/224 cặp lẫn 28 nguồn FOCUS/vocal/140 cặp. Tính liên tục theo α bảo đảm có ít nhất một giao điểm trên đường blend trung bình của mỗi panel cho cả hai lưới. Trên 32 nguồn, 8.175 lượt được S/X kẹp và cùng có giao với IAD-S. Trong 8.701 lượt có giao với IAD-S, nội điểm blend còn có thể thêm tối đa 526 lượt. Trên FOCUS, có 7.619 lượt được S/X kẹp và 7.586 lượt có giao IAD-S. Từ hai số biên, cận bao hàm–loại trừ ban đầu là 5.205. C2-122 đã ghép đúng các lượt sau khi áp mask FOCUS và đếm trực tiếp 6.466 lượt vừa được S/X kẹp vừa có giao IAD-S. Khoảng hiện tại là 6.466–7.586 trên 10.000 lượt. [Cận FOCUS theo từng lượt](../../outputs/lanes/c2/v34_focus_source_curves/pq_support_bounds.csv) Ít nhất 1.299 lượt toàn DEV_FIT32 và 2.414 lượt FOCUS thiếu giao chung. Ngay khi có đầy đủ nội điểm blend, CI95 có điều kiện vẫn phải ghi số lượt dùng. C1-114 còn thiếu hiệu fidelity tốt nhất của đối chứng tại các nghiệm và bốn số đếm thực trên từng lưới. [Cận theo từng w](../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv)

Trên đúng 12 nguồn/55 cặp FOCUS đủ 11 mức, C3-v34-060 đo PQ E3 7,57706 tại w=0,25, blend khớp tại α=0,12749 và miền IAD-S bắt đầu ở 7,58945. Hiệu điểm trước cả hai đối chứng chưa xác định. Bốn nhóm trong 10.000 lượt gồm 3.957 có cả hai giao, 5.291 chỉ blend, 455 chỉ IAD-S và 297 thiếu cả hai. Trên 3.957 lượt có giao chung, CI95 của hiệu nhỏ hơn là [+0,00810 đến +0,04140] Mel và [−0,01064 đến +0,62778] dB. Việc giữ đúng các biến thể FOCUS ảnh hưởng đến cả hai độ phủ và khoảng của Multi-Mel-SNR. [Phép ghép nguồn của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_joint_controls.csv)

C2-126 đã ghép đồng thời **IAD-S và shuffle** ở PQ 7,61925 của E3 w=0,25 trên 32 nguồn/224 cặp. Hiệu nhỏ hơn so với hai đối chứng là +0,03883 Mel [CI95 có điều kiện +0,03228 đến +0,04746] và +0,53714 dB [+0,41245 đến +0,66641]. Cả 8.171 lượt có hai giao đều dương trên cả hai fidelity. Trong tổng 10.000 lượt, còn 530 lượt chỉ giao IAD-S, 861 chỉ giao shuffle và 438 thiếu cả hai. Trong 8.171 lượt có hai giao, 8.170 còn được S/X kẹp PQ. Cận đếm khi đòi thêm giao blend là 8.170–8.171 cho cả hai lưới. Kết quả này thu hẹp phần bất định về sự tồn tại giao điểm. Biên độ hiệu E3 trừ blend trên đủ nguồn vẫn cần fidelity tại các nghiệm. [Đối chứng cùng nguồn và cận ba đường](../../outputs/lanes/c2/v34_conditioning_joint_pq.csv)

Trên hợp FOCUS/vocal ở w=0,25, C2-128 có 6.462/10.000 lượt nguồn khớp được IAD-S và shuffle tại PQ 7,57027 của E3 (28 nguồn, 140 cặp). Có 1.124 lượt chỉ khớp IAD-S, 1.154 chỉ khớp shuffle và 1.260 thiếu cả hai. Hiệu nhỏ hơn so với hai đối chứng là +0,03294 Mel-SSIM [CI95 có điều kiện +0,02672 đến +0,04167] và +0,56102 dB Multi-Mel-SNR [+0,37912 đến +0,74322]. Cả 6.462 lượt đều có hai hiệu dương. S và X kẹp PQ ở tất cả 6.462 lượt đó, nên cả lưới blend 11 mức và lưới 16 mức có đúng 6.462 lượt cùng khớp cả ba đối chứng. Fidelity của blend mạnh nhất tại mỗi PQ vẫn cần các nội điểm. [Hiệu FOCUS và phân hoạch lượt nguồn](../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv)

### Giọng hát trên 17 nguồn DEV_FIT

Ở PQ 7,23186 của E3 w=0,25 trên 17 nguồn có giọng/119 cặp, blend 16 khớp ở α=0,11227. Mức phục hồi R của E3 cao hơn blend lần lượt +4,65 [CI95 +2,17 đến +7,33], +4,84 [+2,36 đến +7,77] và +5,22 [+2,72 đến +8,34] điểm phần trăm theo HTDemucs, SCNet-small và Mel-Band RoFormer. Các khoảng lấy 9.282/10.000 lượt có giao. Ở 4.825 lượt cùng khớp IAD-S, có 4.800 lượt cả ba bộ tách cho stem E3 gần stem sạch hơn cả hai đối chứng. C3-v34-100 đã tái lập cả ba hiệu và các số đếm cho trang 3. Đây là kết quả thăm dò về stem trên panel vocal. [K4 C1-134](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv) Phép so chính của G1 vẫn dùng Mel-SSIM và Multi-Mel-SNR trên hợp FOCUS/vocal. [Ước lượng theo từng bộ tách](../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv)

C1-141 hoàn tất ở C3-v35-008. Trên 17 nguồn/119 cặp, E3 w=0,25 đạt đồng thời bốn phép so fidelity bản phối trước blend và DFT0 cùng điều kiện stem gần bản sạch hơn blend ở cả ba bộ tách trong **8.812/10.000** lượt. Hai lượt chỉ đạt điều kiện bản phối, 430 lượt chỉ đạt điều kiện stem, 756 lượt trượt cả hai. Có 9.282 lượt cùng tìm được giao PQ và 718 lượt thiếu giao ở cả hai phép tính. Vì vậy trong 756 lượt trượt cả hai có 38 lượt tìm được giao. Hai tổng biên là 8.814 và 9.242. Cận C1 suy trước đó là 8.056–8.814, nay có số đếm trực tiếp. C3 kiểm độc lập từ điểm gốc bằng hai cách nội suy và tính trung bình trên cùng các lượt nguồn, seed 20261120. [Kiểm chứng đồng thời của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv)

### ViSQOL tại PQ của E3 trước hai đối chứng đầu vào

C2-134 dùng 420 giá trị ViSQOL theo nguồn của C3-v34-090 cho FOCUS để ghép IAD-S và shuffle tại Audiobox PQ của E3 w=0,25. Tại cùng PQ, E3 hơn riêng IAD-S +0,05096 điểm ViSQOL MOS-LQO [CI95 có điều kiện +0,02823 đến +0,08136] trên 7.586/10.000 lượt, và hơn riêng shuffle +0,09273 [+0,07164 đến +0,12032] trên 7.616/10.000 lượt. Bảng dùng hiệu nhỏ hơn trước hai đường trên chính những lượt cả hai cùng đạt PQ đích. Hoán vị donor cố định ở seed 20333.

| Panel | Nguồn / cặp | PQ đích | ΔViSQOL nhỏ hơn [CI95 có điều kiện] | Lượt có cả hai giao | Lượt dương ở cả Mel-SSIM, Multi-Mel-SNR và ViSQOL |
|---|---:|---:|---|---:|---:|
| DEV_FIT32 | 32 / 224 | 7,61925 | +0,03652 [+0,01587 đến +0,06484] | 8.171/10.000 | 8.169/8.171 |
| FOCUS/vocal | 28 / 140 | 7,57027 | +0,05096 [+0,02883 đến +0,08143] | 6.462/10.000 | 6.462/6.462 |
| Bản phối có giọng | 17 / 119 | 7,23186 | +0,04492 [+0,01867 đến +0,06448] | 4.667/10.000 | 4.666/4.667 |

Cột cuối suy trực tiếp từ hai kết quả dùng cùng cách lấy mẫu nguồn, seed và điều kiện khớp PQ. Mọi lượt có hai giao đều dương ở cả Mel-SSIM và Multi-Mel-SNR trên từng panel. Vì thế số lượt dương đồng thời trên ba metric bằng số lượt còn dương ở ViSQOL. Trên FOCUS, 1.124 lượt chỉ khớp IAD-S, 1.154 lượt chỉ khớp shuffle và 1.260 lượt thiếu cả hai. Việc đòi thêm blend đưa ra một so sánh khác. Trong 6.462 lượt FOCUS, có 6.334 lượt còn dương trên cả hai fidelity chính trước cả ba đối chứng ở lưới 16. C3-v34-092 đã tính lại từ thành phần gốc hai hàng DEV_FIT32 và FOCUS cho trang 5 của bài. [K4 ViSQOL](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-controls-k4-r1/conditioning_visqol_k4.csv) [ViSQOL tại PQ khớp](../../outputs/lanes/c2/v34_visqol_matched_controls.csv) · [Hai fidelity trên 32/224 và 17/119](../../outputs/lanes/c2/v34_conditioning_joint_pq.csv) · [K4 trên DEV_FIT32 và FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-conditioning-k4-r1/conditioning_k4.csv)

### Ghép E3 với blend trên đủ nguồn

C3-v34-074 hoàn tất lưới thăm dò 11 mức α. Tại w=0,25, hai đường trung bình cho đúng một nghiệm trên mỗi panel. Bảng báo E3 trừ blend, tối đa hóa fidelity của blend theo từng metric nếu một lượt có nhiều nghiệm. CI95 có điều kiện trên những lượt lấy lại nguồn có ít nhất một giao. Các panel chồng lấn, với các biến thể được chọn khác nhau theo mask.

| Panel | Nguồn / cặp | PQ đích | α | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Có giao / 10.000 | Chỉ có giao nhờ nội điểm |
|---|---:|---:|---:|---|---|---:|---:|
| Toàn DEV_FIT32 | 32 / 224 | 7,61925 | 0,08554 | +0,03885 [+0,02957 đến +0,05005] | +0,27523 [+0,10271 đến +0,57465] | 9.123 | 91 |
| FOCUS/vocal | 28 / 140 | 7,57027 | 0,10532 | +0,03423 [−0,00551 đến +0,04456] | +0,26414 [−0,03210 đến +0,60376] | 8.241 | 622 |

Hai CI95 theo lượt có giao đều dương trên toàn DEV_FIT32. Trên FOCUS, CI95 của cả hai hiệu ở w=0,25 và của Multi-Mel-SNR ở mọi w dương đều chứa 0. Khi còn đòi IAD-S cũng đạt PQ đích trên FOCUS, chỉ 6.708/10.000 lượt đáp ứng. Hiệu nhỏ hơn trước blend và IAD-S khi đó là +0,03294 Mel [CI95 có điều kiện +0,01990 đến +0,04070] và +0,26414 dB [+0,01612 đến +0,60530]. Có 1.533 lượt chỉ khớp blend, 878 chỉ IAD-S, 881 thiếu cả hai. Việc giới hạn vào 6.708 lượt làm đổi phân bố dùng để ước lượng CI95. Đối với phép so chính E3 với blend, C1 dùng đủ 8.241 lượt có giao và báo thêm 1.759 lượt thiếu. Lưới G1 đã khóa có 16 mức. C3-v34-078 hoàn tất C1-122 cho cả bốn hiệu, mọi nghiệm, số lượt ghép và CI95 theo nguồn. Trang 4 của bài dùng đúng lưới 11. [Hiệu và CI95 theo panel](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv) · [Nghiệm blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_blend_crossings.csv) · [Phân hoạch khi thêm IAD-S](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_joint_controls.csv)

**Khi nào IAD-S còn ghép được trong các lượt blend có giao?** Ở w=0,25, lấy số lượt cùng ghép blend và IAD-S của C3 trừ số lượt mà hai đầu S/X đã kẹp PQ và IAD-S có giao của C2. Hai bảng dùng cùng quần thể, mask và 10.000 lượt nguồn (seed 20261120). Phần chênh đếm chính xác các lượt có giao với IAD-S mà blend chỉ đạt PQ nhờ nội điểm. Đây là số đếm trên các lượt mô phỏng đã giao.

| Panel | Nguồn / cặp | Có giao IAD-S trong các lượt hai đầu blend kẹp PQ | Có giao IAD-S trong các lượt chỉ nội điểm blend đạt PQ | Cận trước khi có nội điểm của lưới 16 |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 8.175/9.032 (90,51%) | (8.225 − 8.175)/91 = 50/91 (54,95%) | 8.225–8.701 trên 10.000 |
| FOCUS/vocal | 28 / 140 | 6.466/7.619 (84,87%) | (6.708 − 6.466)/622 = 242/622 (38,91%) | 6.708–7.586 trên 10.000 |

Đòi IAD-S cũng khớp làm mất 380/622 lượt FOCUS chỉ giao blend nhờ nội điểm. Điều này mô tả sự thay đổi thành phần lượt nguồn. Dữ liệu tổng hợp chưa tách riêng đóng góp của từng nhóm vào độ rộng CI95. Cột cuối áp dụng khi dùng cùng điểm tại 11 nút cũ, cùng lượt nguồn và nội suy tuyến tính từng đoạn. Chèn thêm nút giữa hai đầu kẹp PQ vẫn để lại ít nhất một nghiệm, còn số lượt IAD-S có nghiệm đặt cận trên. Vị trí nghiệm và fidelity tốt nhất có thể thay đổi. [Lượt hai đầu trên 32 nguồn](../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv) · [Lượt hai đầu trên FOCUS](../../outputs/lanes/c2/v34_focus_source_curves/pq_support_bounds.csv) · [Giao blend và IAD-S](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_joint_controls.csv) · [Nghiệm nhờ nội điểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_pq_support.csv)

### Kết quả trên lưới 16 mức đã khóa

C3-v34-081 đã ghép đủ 16 mức ở đúng năm w trên 32 nguồn (224 cặp) và FOCUS 28 nguồn (140 cặp). Ở w=0,25, các hiệu điểm trên FOCUS đều dương và cả hai CI95 đều chứa 0. Bảng lấy E3 trừ fidelity cao nhất của blend trên các nghiệm đạt PQ đích cho từng metric. Các khoảng dùng số lượt có giao ghi ở cột cuối.

| Panel | PQ đích / α | Δ Mel-SSIM [CI95] | Δ Multi-Mel-SNR, dB [CI95] | Có giao / thiếu (10.000 lượt) |
|---|---|---|---|---:|
| DEV_FIT32, 32 / 224 | 7,61925 / 0,09079 | +0,03849 [+0,02957 đến +0,04832] | +0,24981 [+0,09602 đến +0,45670] | 9.307 / 693 |
| FOCUS/vocal, 28 / 140 | 7,57027 / 0,10564 | +0,03422 [−0,00446 đến +0,04403] | +0,26265 [−0,03767 đến +0,53758] | 8.422 / 1.578 |

Mỗi đường blend trung bình có một nghiệm ở từng w trên cả hai panel. Khi thêm năm α, số lượt có giao tăng 184 trên DEV_FIT32, trong đó 125 lượt cũng khớp IAD-S. Trên FOCUS, hai số tăng là 181 và 141. Phép ghép chung với IAD-S hiện dùng 8.350 lượt trên 32/224 và 6.849 lượt trên 28/140. Tại FOCUS, hiệu nhỏ hơn trước hai đối chứng là +0,03294 Mel [CI95 +0,01996 đến +0,04066] và +0,26265 dB [+0,00930 đến +0,54714]. Trên toàn lưới 16, CI95 của hiệu Multi-Mel-SNR so với riêng blend vẫn chứa 0 ở cả bốn w dương trên FOCUS. [C3, hiệu tại PQ khớp](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_paired.csv) · [Nghiệm theo α](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_blend_crossings.csv) · [Có thêm IAD-S](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_joint_controls.csv)

Tại cùng PQ trung bình của E3 w=0,25, có thể so cả ba đối chứng bằng cách lấy giá trị nhỏ nhất của các hiệu điểm đã giao. Trên 32/224, blend đặt mức so cao nhất ở cả Mel lẫn Multi-Mel-SNR, cho hiệu +0,03849 và +0,24981 dB. Trên FOCUS 28/140, IAD-S đặt mức so cao nhất ở Mel (+0,03294) và blend ở Multi-Mel-SNR (+0,26265 dB). Đây là hiệu điểm trên đường trung bình. Phân bố của hiệu nhỏ nhất trong các lượt có đủ ba giao nằm ở mục tiếp theo. [IAD-S và shuffle trên DEV_FIT32](../../outputs/lanes/c2/v34_conditioning_joint_pq.csv) · [Cùng phép so trên FOCUS](../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv)

C1-125 hoàn tất ở C3-v34-083. C3 tính lại từ PQ/fast gốc và khớp cả bốn hàng trên lưới 16, mọi nghiệm, hai hiệu fidelity, hai cận CI95 và các lượt có/thiếu giao. Bảng 2 trang 4 báo cả hai lưới đã qua K4. [Kiểm tra lưới 11](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend11-w025-k4-r1/e3_blend_k4.csv) · [Kiểm tra lưới 16](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend16-w025-k4-r1/e3_blend_k4.csv)

### Ghép ba đối chứng và các lượt có hiệu không dương

C2-132 đã giao phân bố của hiệu nhỏ nhất trước blend, IAD-S và shuffle. Ở w=0,25, trên 28 nguồn FOCUS/140 cặp, 6.462/10.000 lượt có đủ ba giao ở cả hai lưới. Với lưới 16, hai hiệu nhỏ nhất là +0,03294 Mel-SSIM [CI95 có điều kiện +0,02151 đến +0,04069] và +0,26265 dB Multi-Mel-SNR [+0,01456 đến +0,55145]. Có 6.334 lượt dương trên cả hai metric. Trên lưới 11, cùng 6.462 lượt cho hai hiệu +0,03294 [+0,02157 đến +0,04076] và +0,26414 dB [+0,02026 đến +0,60741], với 6.354 lượt dương đồng thời. Trên 32/224 số lượt khớp cả ba là 8.170 ở lưới 11 và 8.171 ở lưới 16. [Lưới 16](../../outputs/lanes/c2/v34_blend16_support_partition.csv) · [Lưới 11](../../outputs/lanes/c2/v34_blend11_support_partition.csv)

Trên lưới 16 của FOCUS, E3 vượt cả hai đối chứng điều kiện trên cả hai metric ở tất cả 6.462 lượt có đủ ba giao (C1-121). Vì vậy 128 lượt có ít nhất một trong ba đối chứng đạt fidelity ngang hoặc cao hơn E3 trong nhóm này đều liên quan đến blend. Từ kết quả C2, có thể đếm trực tiếp các lượt theo tiêu chí E3 trừ **blend** trên cả hai metric.

| Nhóm lượt nguồn, thăm dò trên 28/140 | Lượt | Cả hai hiệu dương | Ít nhất một hiệu ≤ 0 | Tỷ lệ có ít nhất một hiệu ≤ 0 |
|---|---:|---:|---:|---:|
| Tất cả lượt khớp blend | 8.422 | 8.034 | 388 | 4,61% |
| Khớp thêm cả IAD-S và shuffle | 6.462 | 6.334 | 128 | 1,98% |
| Khớp blend, thiếu ít nhất một đối chứng điều kiện | 1.960 | 1.700 | 260 | 13,27% |

Trong 803 lượt chỉ có giao blend nhờ nội điểm, có 210/230 hiệu Mel không dương và 173/308 hiệu Multi-Mel-SNR không dương của cả panel. Trong số đó, 420 lượt thiếu cả giao IAD-S có 187 hiệu Mel và 148 hiệu Multi-Mel-SNR không dương. Do đó việc thêm điều kiện khớp loại 1.960 lượt, gồm 260/388 lượt bất lợi ở ít nhất một metric. C1 giữ nguyên quần thể lượt của phép so chính. Các tỷ lệ mô tả lần lấy mẫu lại 28 nguồn, với donor cố định. [Phân hoạch FOCUS](../../outputs/lanes/c2/v34_blend16_support_partition.csv) · [K4 của hai đối chứng đầu vào](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-conditioning-k4-r1/conditioning_k4.csv)

### Cỡ mẫu cho từng điều kiện NI theo loại lỗi

Trong kịch bản sai số trung bình thật của E3 bằng S, số nguồn xband đặt giới hạn chặt nhất trong bốn phép NI theo loại tại w=0,25. C1 dùng SD của hiệu sai số ghép theo nguồn do C3 giao cho từng w, chỉ lấy hàng `locked_single`, tham chiếu S và đúng metric trong bảng biên M. Với xband, metric đã khóa là sai số cosin. Cỡ mẫu bên dưới đếm **nguồn có đúng loại lỗi**, khác với số nguồn trong toàn bộ hợp FOCUS/vocal. [Hiệu và SD thực dụng trên DEV_FIT](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv) · [Biên NI](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/focus_type_margins.csv) · [Số nguồn từng loại](../v34/FOCUS_v34.md)

| Loại | DEV_FIT nguồn / cặp | SD tại w=0,25 [CI95 theo mô hình] | Nguồn có sẵn ở DEV_GATE | n cho 80% tại w=0,25 | w=0,50 | w=0,75 | w=1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| dark | 8 / 8 | 0,001935 [0,001279–0,003938] | 40 | 15 | **82** | **94** | 14 |
| xband | 8 / 9 | 0,010113 [0,006686–0,020582] | 84 | 41 | **88** | **113** | **156** |
| comp | 5 / 7 | 0,001715 [0,001028–0,004929] | 85 | 7 | 27 | 75 | **137** |
| volume | 17 / 18 | 0,002377 [0,001770–0,003617] | 54 | 4 | 7 | 13 | 27 |

Cỡ mẫu là số nguyên nhỏ nhất để phép t ghép một phía có power 80% tại α = 0,0125. Trong mô hình lập kế hoạch, hiệu sai số của các nguồn độc lập có phân phối chuẩn với trung bình δ và SD σ. Dùng phân phối t không tâm với n−1 bậc tự do, tham số không tâm √n (M−δ)/σ. Bảng dùng δ=0 và thay σ bằng SD quan sát. CI95 của σ dùng phân phối χ² với số nguồn DEV_FIT trừ một bậc tự do. Các giá trị in đậm vượt toàn bộ số nguồn hiện có của loại tương ứng. [Hàm tính cỡ mẫu của E0](../../src/lanes/c3/e0_focus_v34.py) · [Khoảng tin cậy của SD theo mô hình chuẩn](https://www.itl.nist.gov/div898/handbook/prc/section2/prc231.htm)

Trong cùng mô hình, xác suất qua cả bốn điều kiện không thể vượt xác suất qua điều kiện khó nhất. Nếu dùng tất cả nguồn sẵn có của từng loại, ở w=0,50 cận này là 45,6% do dark, ở w=0,75 là 39,7% do dark và ở w=1 là 50,3% do xband. Các cận giả định δ=0 và SD điểm từ DEV_FIT. Phép mô phỏng G1 của C3 còn phải áp đúng cách lấy mẫu nguồn, ghép PQ, so DFT0 và các biên chất lượng.

Ở w=0,25, ước lượng SD của xband chỉ dùng tám nguồn. Thay hai cận CI95 của SD vào cùng công thức cho n từ 20 đến 159 nguồn xband. Nguồn có thể đóng góp cho nhiều loại. Không cộng các n trong bảng để ấn định cỡ mẫu G1.

Kết quả cũng nhạy với khoảng cách từ hiệu thật đến biên. Ở w=0,25, C3 đo sai số cosin E3 trừ S là +0,004317 [CI95 bootstrap theo nguồn +0,000466 đến +0,011533] trên tám nguồn xband, chín cặp. Biên NI là +0,005076. Nếu giữ SD điểm và đặt δ đúng bằng mean DEV_FIT, power của riêng xband trên cả 84 nguồn là 5,9%. Đặt δ=0 như kịch bản thiết kế cho 98,9% trên cùng 84 nguồn. Hai giá trị là phân tích độ nhạy theo giả định. Các mức w=0,50, 0,75 và 1 đều cần nhiều hơn 84 nguồn xband ngay trong kịch bản δ=0 với SD điểm. C1 giữ G1 ở DRAFT cho tới khi có số ghép blend, DFT0 và mô phỏng toàn bộ luật. [Hiệu xband và CI95 của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

Tại PQ 8,00146 của E3 w=0,25 trên tám nguồn/chín biến thể xband, E3 có sai số cosin lớn hơn cả nghiệm IAD-S có sai số cao nhất. Hiệu +0,003336 [CI95 có điều kiện +0,000351 đến +0,007620] dùng 8.756/10.000 lượt tìm được nghiệm. Có 8.695 lượt vừa tăng Mel-SSIM và Multi-Mel-SNR vừa tăng sai số cosin. Phép ghép này giải thích đánh đổi với IAD-S. Biên NI xband được định nghĩa trên hiệu E3 trừ S ghi ở trên. [So sánh với IAD-S tại cùng PQ](../../outputs/lanes/c2/v34_xband_source_sensitivity/cosine_at_matched_pq.csv)

Phân tích độ nhạy C2-116 cho biết vì sao SD của xband ở w=0,25 còn bất định. Cả tám nguồn đều có sai số cosin E3 trừ S dương, và nguồn 1514378 đóng góp 84,9% tổng các hiệu. Bỏ riêng nguồn này cho mean +0,000746 và SD 0,000578 trên bảy nguồn còn lại. Ở w=1, cùng phép bỏ này vẫn cho mean +0,007492, trên biên +0,005076. Nguồn đó là trường hợp EQ 12 dải duy nhất trong chín biến thể. Ước lượng chính và bảng cỡ mẫu giữ đủ tám nguồn, đúng mask đã khóa. Các phép bỏ từng nguồn mô tả độ nhạy của ước lượng. [Hiệu theo từng nguồn và các tập còn lại](../../outputs/lanes/c2/v34_xband_source_sensitivity/leave_one_source_out.csv)

### Khả năng chia hai panel 128 nguồn

Manifest tại commit khóa FOCUS có 256 nguồn DEV_GATE đủ điều kiện trên tổng số 300. Có thể chia chúng thành hai panel 128 nguồn rời nhau theo ID, đồng thời cân bằng bốn loại lỗi, nhãn vocal và phần giao giữa FOCUS với vocal. Bảng là một phương án về **số lượng**. C3 sẽ pin danh tính nguồn và seed trước khi mở event, sau khi C1 chốt cỡ mẫu theo E0. [Tiêu chí FOCUS đã khóa](../v34/FOCUS_v34.md) · [Manifest nhãn DEV_GATE](../../outputs/lanes/c3/splits_v33/DEV_GATE_rows.jsonl)

| Panel minh họa | Hợp FOCUS/vocal | dark | xband | comp | volume | Có ít nhất một lỗi FOCUS | Có giọng | Vừa FOCUS vừa có giọng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Panel 1 | 128 | 20 | 42 | 42 | 27 | 104 | 77 | 53 |
| Panel 2 | 128 | 20 | 42 | 43 | 27 | 103 | 78 | 53 |
| Tổng nguồn | 256 | 40 | 84 | 85 | 54 | 207 | 155 | 106 |

Mỗi nguồn mang năm cờ. Bốn cờ lỗi ghi nguồn có ít nhất một biến thể đơn lỗi đúng mask, cờ thứ năm dùng nhãn vocal. Trên 23 tổ hợp có nguồn, 12 tổ hợp chứa số nguồn lẻ. Chia phần chẵn của từng tổ hợp cho hai bên cho 122 nguồn mỗi bên. Phân sáu trong 12 nguồn dư cho panel 1 và sáu nguồn còn lại cho panel 2 có 924 cách tính theo tổ hợp nhãn. Có 18 cách làm cho mọi tổng trong bảng chênh nhau tối đa một nguồn giữa hai panel, đồng thời từng tổ hợp cũng chênh tối đa một nguồn. Số 18 đếm các cách phân số dư khi phân biệt panel 1 và 2. Một nguồn có thể xuất hiện ở nhiều cột trong cùng hàng.

Ở w=0,25, dùng mô hình t ghép, α một phía 0,0125, hiệu sai số thật bằng 0 và SD điểm từ DEV_FIT (dark/xband/comp/volume lần lượt 8/8/5/17 nguồn). Trong mỗi panel minh họa, power riêng của dark là 93,9%, xband 81,9%, comp và volume đều trên 99,9%. Gọi pᵢ là bốn xác suất riêng. Xác suất đạt đồng thời bốn phép NI nằm giữa max(0, 1 − Σ(1 − pᵢ)) và min(pᵢ), tức **75,8–81,9% mỗi panel** theo mô hình này. Hai cận cho phép các phép kiểm phụ thuộc nhau. Mục tiêu 80% nằm giữa hai cận. Các phép so fidelity, ghép PQ và điều kiện chất lượng bổ sung có thể làm giảm xác suất qua toàn luật. [SD ghép và CI95 quan sát trên DEV_FIT](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

Nếu hai event dùng ít nhất 41 nguồn xband riêng mỗi event như kịch bản SD điểm, tối đa hai trong 84 nguồn xband còn lại cho lần đánh giá độc lập sau đó. Phương án 128/128 trong bảng dùng trọn 256 nguồn đủ điều kiện. Việc giữ nguồn dự phòng cho G2, chốt số event và chọn n vẫn phụ thuộc power toàn luật và độ bất định của SD.

### Cỡ mẫu cho PQ khi đã có DFT0 thực dụng

Ở w=0,25 trên 28 nguồn FOCUS/vocal (140 cặp), E3 trừ DFT0 w=1 đạt +0,03796 Mel-SSIM [CI95 +0,03013 đến +0,04562], +1,22691 dB Multi-Mel-SNR [+1,04095 đến +1,41909] và +0,08773 PQ [−0,02695 đến +0,18534]. C3 đo trực tiếp SD giữa các nguồn của hiệu PQ ghép là 0,29220 và hiệp phương sai giữa hai điểm PQ là 0,42903. Trên toàn DEV_FIT32 (32 nguồn, 224 cặp), ba hiệu lần lượt là +0,04279 [+0,03491 đến +0,05115], +1,10376 dB [+0,94112 đến +1,27091] và +0,08406 [−0,01573 đến +0,17067]. SD PQ là 0,27517 trên panel đó. [Hiệu theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_paired.csv) · [Độ phân tán của hiệu PQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_dft0_pq_covariance.csv)

C1 dùng cùng mô hình t ghép một phía đã mô tả cho các biên NI. Với δ là hiệu PQ thật (E3 trừ DFT0), σ là SD ghép và biên −0,05, tham số không tâm là √n·(δ+0,05)/σ. Bảng dùng α sự kiện 0,0125, δ=0 theo kịch bản thiết kế và SD điểm đo trên 28 nguồn FOCUS/vocal. Hai cột xác suất chỉ xét điều kiện PQ. Cỡ mẫu là số nguyên nhỏ nhất đạt 80% theo mô hình này.

| w E3 | ΔPQ [CI95], 28 nguồn/140 cặp | SD ghép | n cho 80% | Power tại n=128 | Power tại n=256 |
|---:|---:|---:|---:|---:|---:|
| 0,25 | +0,08773 [−0,02695 đến +0,18534] | 0,29220 | 328 | 37,3% | 68,5% |
| 0,50 | +0,05156 [−0,08621 đến +0,17874] | 0,36835 | 519 | 23,6% | 46,8% |
| 0,75 | +0,01466 [−0,14874 đến +0,16913] | 0,43985 | 739 | 16,7% | 33,3% |
| 1 | −0,04183 [−0,21542 đến +0,12614] | 0,47078 | 846 | 14,6% | 29,1% |

Cả bốn w dương đều cần hơn 256 nguồn đủ điều kiện theo ước lượng SD điểm và giả định δ=0. Ở w=0,25, phương án 328 nguồn vượt toàn bộ hợp GATE hiện có 72 nguồn. Theo split đã khóa, POWER_RESERVE dành cho mở rộng CONFIRM trước khi xem kết quả IAD trên DEV_GATE. C1 giữ nguyên tập GATE cho phép tính này. [Phạm vi POWER_RESERVE](../lanes/c3/SPLIT_RULE_v33.md) Ở w=0,25, CI95 theo mô hình chuẩn của σ là [0,23102 đến 0,39773]. Thay hai đầu vào cho n từ 206 đến 604. Với σ=0,29220, muốn riêng PQ đạt 80% thì δ phải đạt ít nhất +0,03042 ở 128 nguồn hoặc +0,00658 ở 256 nguồn. CI95 của hiệu quan sát còn bao gồm 0. C1 giữ G1 ở DRAFT, chưa chọn n. Hiệu PQ quan sát là một kịch bản độ nhạy khi C3 mô phỏng đủ luật với lưới đã khóa.

**Pilot thực dụng của C3-v34-063.** Trên 12 nguồn FOCUS/55 cặp đủ blend 11 mức và DFT0, C3 đặt hai hiệu fidelity thật là +0,03 Mel và +0,5 dB so với mỗi đối chứng. Ở w=0,25 với δPQ=0, xác suất qua bốn phép fidelity, có giao và qua PQ NI tại n=128/256 là 31,28%/53,07% (SE Monte Carlo 0,46/0,50 điểm phần trăm). Với δPQ=−0,025, hai tỷ lệ còn 9,32%/14,05%. Ở bốn kịch bản này, cả 10.000 lượt đều có giao và qua bốn phép fidelity. Đây là mô phỏng theo phân bố 12 nguồn và mới áp một phần luật. Phép t ở bảng trên dùng SD của 28 nguồn. FAD, ViSQOL, KL và bốn điều kiện theo loại còn phải đưa vào mô phỏng đủ G1. [Kết quả theo n và giả định](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/matched_power.csv)

Để hướng dẫn một ứng viên mới trong cùng thiết kế (δPQ=0 và biên −0,05), có thể đảo phép tính trên theo độ lệch chuẩn ghép. Điều kiện riêng PQ đạt power 80% khi σ không vượt 0,18166 ở n=128 hoặc 0,25821 ở n=256. Hai giá trị là nghiệm của công thức t không tâm ở trên khi đặt power bằng 0,8, tương ứng thấp hơn SD điểm 0,29220 của E3 w=0,25 khoảng 37,8% và 11,6%. Đây là điều kiện cần theo mô hình cho thiết kế, còn GO phải đạt đồng thời các endpoint.

### Độ nhạy của điều kiện KL với cỡ mẫu

Trên hợp FOCUS/vocal, E3 ở w=0,50 có hiệu KL thô so với S gần biên không kém hơn. C1 dùng mô hình t ghép một phía đã áp cho các sai số theo loại để xác định mức tăng KL thật lớn nhất mà riêng phép kiểm này còn đạt power 80%. Dữ liệu đầu vào gồm SD và CI95 thăm dò của C3 trên 28 nguồn, 140 cặp. Trong mô hình, các hiệu theo nguồn độc lập, phân phối chuẩn và có cùng SD như ở DEV_FIT.

Gọi M = 0,0002743315 là biên KL thô đã ghi cho G1, δ là hiệu KL thật của E3 trừ S. Với α một phía 0,0125 và n nguồn, giải λ sao cho xác suất phân phối t không tâm (n−1 bậc tự do, tham số λ) vượt phân vị 0,9875 của t trung tâm bằng 0,80. Khi đó δ lớn nhất là M − λ·SD/√n. Giá trị λ là 3,11390 với n=128 và 3,09831 với n=256. Hai cỡ mẫu biểu thị một panel cân bằng và toàn bộ hợp đủ điều kiện theo nhãn. Mọi giá trị KL trong bảng đã nhân 1.000, kể cả biên M × 1.000 = 0,2743315.

| w | Hiệu KL × 1.000 [CI95 theo nguồn], DEV_FIT 28/140 | SD × 1.000 | δ × 1.000 lớn nhất cho 80%, n=128 | δ × 1.000 lớn nhất cho 80%, n=256 |
|---:|---:|---:|---:|---:|
| 0,25 | +0,07760 [+0,03826 đến +0,11990] | 0,11510 | +0,24265 | +0,25204 |
| 0,50 | +0,31154 [+0,21743 đến +0,41316] | 0,26626 | +0,20105 | +0,22277 |
| 0,75 | +0,59481 [+0,43298 đến +0,77468] | 0,46361 | +0,14673 | +0,18456 |
| 1 | +0,82499 [+0,61019 đến +1,05829] | 0,61135 | +0,10607 | +0,15595 |

Ở w=0,50, nếu đặt δ đúng bằng cận dưới CI95 DEV_FIT (+0,00021743) và giữ SD điểm, xác suất qua riêng KL là 56,1% với 128 nguồn và 87,7% với 256 nguồn. Nếu đặt δ bằng trung bình DEV_FIT (+0,00031154), hiệu thật vượt biên bất lợi. Xác suất kết luận không kém hơn khi đó là 0,0070% và 0,00040% tương ứng. Tăng n giúp phân biệt hai phía của biên rõ hơn. Ở w=0,25, cả CI95 quan sát nằm dưới mức δ cho 80% ở n=128 trong cùng mô hình. Những xác suất này phụ thuộc vào δ và SD giả định. Theo C1-115, C3-v34-059 đã chuẩn bị ba kịch bản cho các điều kiện chất lượng và thuộc tính trong mô phỏng toàn luật. Kịch bản thứ nhất đặt các hiệu bằng 0, kịch bản thứ hai dùng riêng hiệu KL đo trên FIT, kịch bản thứ ba dùng toàn bộ các hiệu FIT. Mỗi ước tính power phải ghi rõ kịch bản và quần thể dùng. C3 còn phải hiệu chuẩn phép kiểm bằng bootstrap nguồn cùng các điều kiện fidelity, PQ, FAD, ViSQOL và lỗi thuộc tính trước khi C1 chốt n. [Hiệu, CI95 và SD của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv) · [Phương sai trên đúng hợp FOCUS/vocal](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_focus_covariance.csv)

### Độ phủ DEV_FIT khi ước lượng power cho DEV_GATE

C3-v34-050 đối chiếu 28 nguồn FOCUS/vocal ở DEV_FIT với 256 nguồn đủ điều kiện ở DEV_GATE theo 23 tổ hợp của năm cờ đã khóa. Trong 256 nguồn đích, 148 (57,8%) thuộc tổ hợp có nhiều nhất một nguồn DEV_FIT. Bảng đếm các nguồn độc lập. Các cờ lỗi của một nguồn có thể đến từ những biến thể đơn lỗi khác nhau của cùng bài. [Số nguồn theo từng tổ hợp](../../outputs/lanes/c3/devfit32_v34/e0_label_profile_support.csv)

| Số đại diện DEV_FIT trong mỗi tổ hợp | Tổ hợp | Nguồn DEV_FIT | Nguồn DEV_GATE | Nguồn mỗi panel 128 trong 18 cách chia cân bằng |
|---|---:|---:|---:|---:|
| 0 | 8 | 0 | 25 | 11–14 |
| 1 | 7 | 7 | 123 | 60–63 |
| Từ 2 trở lên | 8 | 21 | 108 | 53–55 |

Cộng cận từng ô riêng lẻ cho 10–15 nguồn mỗi panel thuộc tổ hợp vắng ở FIT. Khi áp đồng thời các ràng buộc cân bằng ở mục trên, phạm vi thực sự đạt được là 11–14. Đếm gộp hai hàng đầu trong từng cách chia cho **73–75 trong 128 nguồn mỗi panel**. Lấy mẫu lại trong ô có một đại diện chỉ lặp lại đúng nguồn đó. Riêng cặp cờ dark và xband cùng có mặt ở bảy nguồn GATE, còn xband và comp cùng có mặt ở 15 nguồn. DEV_FIT có 0 nguồn đồng thời mang từng cặp cờ này, nên dữ liệu không ước lượng trực tiếp được hiệp phương sai giữa hai sai số theo loại ở cùng nguồn cho các cặp đó.

Trên 15 tổ hợp có đại diện, 28 nguồn FIT có thể được đổi trọng số theo 231 nguồn GATE có cùng tổ hợp. Với tổ hợp h, mỗi nguồn FIT trong đó nhận trọng số aᵢ = n_Gate,h / (231 × n_Fit,h). Chỉ số tập trung trọng số 1/Σaᵢ² bằng 12,16. Một nguồn duy nhất đại diện cho 30/231 trọng số ở tổ hợp chỉ có comp và vocal. Chỉ số này mô tả trọng số của một trung bình tuyến tính trên phần có đại diện. FAD, giao tại PQ khớp và quyết định toàn luật cần được dựng lại trong từng lượt mô phỏng. [Bảng nhãn của C3](../../outputs/lanes/c3/devfit32_v34/e0_label_profile_support.csv)

C3 báo rõ quần thể của từng kịch bản. Resample đều 28 nguồn ghép, giữ mọi arm và endpoint của một nguồn cùng nhau, cho power theo cơ cấu DEV_FIT. Với cơ cấu GATE, kết quả trên phần có đại diện ghi rõ mẫu đích 231/256 và việc dùng chung phân tán khi ô chỉ có một nguồn. Ước tính đủ 256 nguồn cần nêu mô hình cho hiệu, độ phân tán và phụ thuộc ở các ô thiếu, kèm độ nhạy với giả định đó. Nếu mới có phân phối thực nghiệm FIT, power theo toàn cơ cấu GATE còn chưa xác định. C1 giữ quần thể G1 theo FOCUS đã khóa. Giờ đã có hiệu E3–DFT0 trên 28 nguồn. Kết quả lưới 16 mức, độ phủ chất lượng và giả định chuyển từ FIT sang GATE còn quyết định cỡ mẫu.

C3-v34-065 đã tính độ nhạy của riêng PQ tại w=0,25 cho 231/256 nguồn GATE có tổ hợp nhãn được đại diện trên FIT. Bảy tổ hợp chỉ có một nguồn FIT đại diện chiếm 123/231 nguồn đích. Tâm tổ hợp lấy từ FIT. Trong các tổ hợp có lặp, SD gộp của ΔPQ là 0,36730 với 13 bậc tự do. Bảng dưới thay đổi SD gán cho các tổ hợp đơn, giữ ΔPQ thật bằng 0, biên −0,05 và α một phía 0,0125.

| SD trong tổ hợp đơn, theo bội số SD gộp | SD của hiệu PQ sau tái trọng số | Power riêng PQ, n=128 | Power riêng PQ, n=231 | n cần cho 80% |
|---:|---:|---:|---:|---:|
| 0 | 0,29098 | 37,6% | 63,9% | 325 |
| 1 | 0,39561 | 20,5% | 37,0% | 598 |
| 2 | 0,60993 | 9,3% | 15,8% | 1.417 |

Với SD tổ hợp đơn bằng SD gộp và n=128, giả định ΔPQ thật −0,025 cho power 6,3%. Lấy tâm hiệu đã tái trọng số +0,12273 cho 99,6%. Mô hình xấp xỉ phân bố chuẩn khớp hai mômen, lấy các nguồn độc lập và bỏ qua hiệu chỉnh tổng thể hữu hạn. Mức tập trung trọng số tương ứng 12,16 nguồn hiệu dụng trên 28 nguồn FIT quan sát. Cả ba cỡ mẫu đều vượt 231 trong kịch bản δ=0. Hai mươi lăm nguồn thuộc tổ hợp vắng ở FIT vẫn nằm ngoài phạm vi tính này. Power cho toàn cơ cấu GATE và cho toàn luật còn mở. [Phép tính PQ theo kịch bản và quần thể](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-pq-profile-power-r1/dft0_pq_power.csv)

### Độ nhạy theo nhãn có giọng của điều kiện PQ

Kiểm tra này dùng những nguồn đã đo PQ trong DEV_FIT. Ở w=0,25, ΔPQ E3 trừ DFT0 trên 5 nguồn có đủ stem (35 cặp) là −0,20115 [CI95 −0,62114 đến +0,07233]. Trên đủ 17 nguồn có giọng (119 cặp), hiệu là +0,02827 [−0,14975 đến +0,18140]. Mỗi nguồn có cùng trọng số. Vì thế hiệu điểm của 12 nguồn còn lại (84 cặp) bằng (17 × 0,02826571 − 5 × (−0,20115476))/12 = +0,12386. Hai CI95 đã giao dùng các cohort chồng lấn. Khoảng cho riêng 12 nguồn chưa có trong những bảng này. PQ của cả 17 nguồn đã đo, còn độ phủ của R phải tính theo các nguồn có đủ stem. [Hiệu PQ của C3 trên 17 và 28 nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_paired.csv) · [Năm nguồn có đủ stem trong phép so của C2](../../outputs/lanes/c2/v34_vocal_operating_points.csv)

Trên hợp FOCUS/vocal có thêm 11 nguồn nhạc không giọng, 21 biến thể đủ điều kiện. Từ trung bình của toàn bộ 28 nguồn (+0,08773) và 17 nguồn có giọng, hiệu điểm của 11 nguồn này là +0,17962. SD ghép của ΔPQ là 0,35765 trên nhóm có giọng và 0,10283 trên nhóm không giọng. Để tính SD thứ hai, lấy tổng bình phương lệch của toàn bộ 28 nguồn (27 × SD²) trừ tổng bình phương trong nhóm có giọng và trừ tổng bình phương giữa hai nhóm, sau đó chia cho 10 rồi lấy căn. Sự khác biệt quan sát còn gắn với mask: nguồn có giọng dùng bảy biến thể, nguồn không giọng chỉ dùng các biến thể đơn lỗi FOCUS. [Mask và cách cân nguồn](../v34/FOCUS_v34.md)

**Kịch bản chỉ phân tầng theo nhãn vocal.** Giả sử trong mỗi nhóm có giọng và không giọng, SD của hiệu PQ ở GATE bằng SD tương ứng trên FIT. Các nguồn độc lập và phân phối chuẩn trong nhóm. Giữ cố định số nguồn của mỗi nhóm theo phương án hai panel đã nêu. Khi lấy trung bình đều nguồn, SE² = (nᵥ·SDᵥ² + nᵢ·SDᵢ²)/n². Bảng dùng các SD điểm như đã biết. Với δPQ thật bằng 0, power của kiểm chuẩn một phía là Φ(0,05/SE − z₀,₉₈₇₅). Phép tính bỏ qua hiệu chỉnh tổng thể hữu hạn.

| Có giọng / không giọng | Tổng n | SE của ΔPQ | Xác suất qua riêng PQ khi δ=0 | δ tối thiểu cho 80% |
|---|---:|---:|---:|---:|
| 77 / 51 | 128 | 0,02518 | 39,9% | +0,02763 |
| 78 / 50 | 128 | 0,02532 | 39,5% | +0,02807 |
| 155 / 101 | 256 | 0,01786 | 71,2% | +0,00505 |

Tỷ lệ có giọng chỉ đổi từ 17/28 (60,7%) ở FIT sang 155/256 (60,5%) ở GATE. Giữ các trung bình nhóm của FIT cho tâm tái trọng số +0,08798. Nhóm có giọng đóng góp 94,9% của phương sai trung bình theo mô hình ở n=256. Ngay với số nguồn từng nhóm cố định và SD coi như đã biết, kịch bản δ=0 vẫn dưới 80%. Việc gộp theo vocal giả định các tổ hợp bốn lỗi bên trong nhóm có thể dùng chung độ phân tán FIT. Các kết quả của C3 trên 231 nguồn có đại diện tiếp tục mô tả độ nhạy khi giữ đủ năm cờ. Power toàn luật còn phụ thuộc các endpoint khác và lưới blend 16 mức.

### Khả năng đạt đồng thời bảy điều kiện không kém hơn

Theo mô phỏng C3-v34-073, cả bốn mức w dương đều có xác suất qua bảy điều kiện dưới mục tiêu 80% ở hai cỡ mẫu được xét. C3 lấy mẫu đều từ 28 nguồn FOCUS/vocal của DEV_FIT (140 cặp), dùng chung lượt nguồn cho PQ so với DFT0 w=1 và cho ViSQOL, KL cùng bốn sai số thuộc tính so với S. Bảng đặt cả bảy hiệu thật bằng 0, với α một phía 0,0125 cho từng phép kiểm. Mỗi ô ghi tỷ lệ qua đủ bảy điều kiện trên 10.000 lượt và CI95 Monte Carlo.

| w E3 | n giả lập 128 | n giả lập 256 |
|---:|---:|---:|
| 0,25 | 33,31% [32,39% đến 34,24%] | 72,52% [71,64% đến 73,39%] |
| 0,50 | 1,04% [0,86% đến 1,26%] | 23,57% [22,75% đến 24,41%] |
| 0,75 | 0,12% [0,07% đến 0,21%] | 6,05% [5,60% đến 6,53%] |
| 1 | 0,44% [0,33% đến 0,59%] | 4,11% [3,74% đến 4,52%] |

Tại w=0,25, nếu giữ ΔPQ thật bằng 0 nhưng đặt sáu hiệu còn lại bằng trung bình FIT, xác suất qua cả bảy giảm xuống 2,43% [CI95 MC 2,15% đến 2,75%] ở n=128 và 5,60% [5,17% đến 6,07%] ở n=256. Riêng xband qua 7,06% và 8,47%. Tại w=0,50, nếu chỉ KL lấy hiệu FIT và các hiệu khác bằng 0, cả hai cỡ mẫu đều có 0/10.000 lượt qua bảy điều kiện (cận trên CI95 MC khoảng 0,0384%).

**Quyết định trước cổng.** Trong cùng mô hình, mọi lượt GO phải qua cả bảy điều kiện. Thêm giao blend, bốn phép so fidelity và FAD chỉ có thể hạ xác suất. Ở w=0,25, ngay cận trên MC tại n=256 trong kịch bản trung tính cũng chỉ là 73,39%. C1 giữ G1 ở DRAFT và chưa chọn một trong hai cỡ mẫu. Các khoảng MC mô tả sai số mô phỏng khi coi phân bố FIT là cố định. Việc chuyển sang cơ cấu nhãn GATE, nhất là 25 nguồn ở ô vắng tại FIT, còn phụ thuộc giả định riêng. [Bảng xác suất và CI95 Monte Carlo của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-guard-power-r3/e0_scalar_guard_power.csv) · [Cơ cấu FOCUS đã khóa](../v34/FOCUS_v34.md)

### Mục tiêu PQ trong mô phỏng power

Trên đường trung bình của 28 nguồn FOCUS (140 cặp), E3 w=0,25 có PQ 7,57027 và DFT0 w=1 có PQ 7,48254. Trong mô phỏng của C3, giả định một ΔPQ thật so với DFT0 sẽ dịch tọa độ chất lượng của E3 trước khi tìm lại nghiệm blend trong từng lượt. C1 nội suy các trung bình đã giao ở 16 nút để chỉ rõ các kịch bản đang xét.

| ΔPQ E3 trừ DFT0 | PQ đích trên đường trung bình | α khớp trên đường trung bình |
|---|---:|---:|
| +0,08773, theo FIT | 7,57027 | 0,10564 |
| 0, kịch bản thiết kế | 7,48254 | 0,40722 |
| −0,025, độ nhạy | 7,45754 | 0,48594 |

Ba α là nghiệm nội suy tại các tọa độ giả định, dùng các trung bình theo nguồn đã giao. Mô phỏng đặt hiệu fidelity thật theo từng kịch bản rồi tái lập phép khớp trong mỗi lượt. Tỷ lệ 8.422/10.000 lượt có giao đo ở PQ quan sát của E3 trên DEV_FIT. Power ở n=128 hoặc 256 dùng cỡ mẫu và tọa độ PQ tương ứng. [Các điểm trung bình ở FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/focus_scores.csv) · [Phép dịch PQ trong mô phỏng](../../src/lanes/c3/joint_power_v34.py)

Trong kịch bản ΔPQ=0, hai trung bình blend tại α=0,40722 là 0,68769 Mel-SSIM và 6,81173 dB. Tọa độ DFT0 đo trên cùng panel là 0,63916 và 5,34224 dB. Nếu diễn giải +0,03 Mel và +0,5 dB là mức lợi tối thiểu trước cả hai đối chứng tại PQ đó, một điểm IAD cần đạt 0,71769 Mel và 7,31173 dB trên đường trung bình. Khi ấy hiệu so với DFT0 là +0,07853 và +1,96949 dB. Mô phỏng đã định đặt từng hiệu trong bốn phép kiểm đúng bằng +0,03 hoặc +0,5. Đây là kịch bản về độ nhạy của bốn phép kiểm. Nó khác với việc đặt một điểm IAD vật lý trên hai đường đối chứng đã đo. Các biên NI và trần do bảy điều kiện NI vẫn áp dụng trong cùng mô hình. [Trung bình theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/focus_scores.csv) · [Vector hiệu được mô phỏng](../../src/lanes/c3/joint_power_v34.py)

### Hiệu chuẩn hai phép kiểm blend khi thiếu giao

C3-v34-086 dùng hai bộ độc lập, mỗi bộ 10.000 lượt lấy nguồn theo phân bố FIT của 28 nguồn/140 cặp FOCUS. Hai hiệu so với blend được đặt ở giả thuyết không, còn hai hiệu trực tiếp so với DFT0 được giả định rất mạnh. C3 dùng cùng lượt cho hai metric. Nếu bộ hiệu chuẩn có m lượt thiếu giao, p nhỏ nhất mà mỗi kiểm blend đạt được là (1+m)/10.001. Lượt kiểm tra thiếu giao được tính vào mẫu số và không bác bỏ.

Khi hai phép DFT0 đi trước trong Holm bốn phép, kiểm blend đầu tiên cần p ≤ 0,0125/2 = 0,00625. Do m là số nguyên, **tối đa 61 lượt thiếu giao trong bộ hiệu chuẩn** mới còn khả năng bác bỏ cả hai giả thuyết blend. Ở ΔPQ theo trung bình FIT (+0,08773), kết quả theo cỡ mẫu giả lập như sau.

| n | Thiếu giao trong bộ hiệu chuẩn / bộ kiểm tra | p nhỏ nhất | Có thể đạt cả hai kiểm blend theo cận p |
|---:|---:|---:|---|
| 64 | 888 / 851 | 0,088891 | Không |
| 90 | 593 / 557 | 0,059394 | Không |
| 128 | 299 / 280 | 0,029997 | Không |
| 192 | 123 / 116 | 0,012399 | Không |
| 256 | 49 / 37 | 0,005000 | Có điều kiện |

Ở n=256, cận p còn cao hơn ngưỡng Holm của cả hạng 1 (0,003125) lẫn hạng 2 (0,004167). Do đó, muốn cả bốn phép cùng qua trong lần hiệu chuẩn này, hai kiểm DFT0 phải chiếm cả hai hạng đầu. Cận p chỉ phản ánh khả năng do độ phủ tại mục tiêu PQ đang xét.

Ở kịch bản ΔPQ=0, hai bộ có giao trong mọi lượt ở cả năm n. Tỷ lệ bác bỏ nhầm ít nhất một giả thuyết blend là 153/10.000 = 1,53% [CI95 Monte Carlo 1,31% đến 1,79%] ở n=128 và 118/10.000 = 1,18% [0,99% đến 1,41%] ở n=256. Các khoảng giữ cố định bộ hiệu chuẩn. Khi bộ hiệu chuẩn và một lượt kiểm tra trao đổi được dưới cùng giả thuyết không, hạng cộng một cho xác suất biên p ≤ 0,00625 tối đa 62/10.001 cho từng metric (hạng trùng dùng phía bảo thủ). Cận hợp cho ít nhất một trong hai là 124/10.001 ≈ 1,24% khi lấy trung bình cả biến thiên của bộ hiệu chuẩn. Điều này giải thích tại sao tỷ lệ có điều kiện ở một bộ hiệu chuẩn có thể vượt mức danh định. Khả năng chuyển sang quần thể GATE vẫn phụ thuộc cơ cấu nguồn và mô hình. [Hiệu chuẩn theo từng n, PQ và w của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-matched-null16-r1/matched_null_calibration.csv)

Khi dùng toàn bộ hiệu FIT ở w=0,25, bảy điều kiện NI cùng qua 702/10.000 lượt ở n=128 và 847/10.000 ở n=256. Kết hợp với cận p ở trên, xác suất GO của mô phỏng hiện hành bị chặn ở 0 với n=64, 90, 128, 192 do thiếu giao trong bộ hiệu chuẩn. Tại n=256, trần đặt bởi bảy NI là 8,47% [CI95 MC 7,94% đến 9,03%]. Ở n này, 847 lượt đã bằng số lượt riêng xband đạt điều kiện. Đây là các điều kiện cần trên cùng mô hình; xác suất GO thực tế trong mô phỏng có thể còn thấp hơn do bốn kiểm fidelity và FAD. [Bảy điều kiện cùng lượt nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-guard-power-r3/e0_scalar_guard_power.csv) · [Hiệu chuẩn null](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-matched-null16-r1/matched_null_calibration.csv)

### Power của toàn luật G1 trên E3

C3-v34-087 hoàn tất 325/325 kịch bản trên lưới 16 mức đã khóa, dùng E3 thực dụng, DFT0 w=1 và toàn bộ 28 nguồn/140 cặp FOCUS của DEV_FIT. Mỗi kịch bản có một bộ hiệu chuẩn và một bộ kiểm tra độc lập, mỗi bộ 10.000 lượt nguồn (seed 20261120). Trong kịch bản thiết kế, mỗi đối chứng có hiệu giả định +0,03 Mel và +0,5 dB, còn ΔPQ E3 trừ DFT0 và mọi hiệu bảo vệ chất lượng/thuộc tính đều bằng 0. Mỗi ô là xác suất qua toàn luật, đơn vị %, kèm CI95 Monte Carlo giữ cố định FIT và bộ hiệu chuẩn. Các tiêu chí gồm bốn phép fidelity theo Holm, khả năng khớp PQ, PQ so với DFT0, ViSQOL, KL, FAD-CLAP và bốn lỗi đơn.

| w E3 | n giả lập 64 | n=90 | n=128 | n=192 | n=256 |
|---:|---:|---:|---:|---:|---:|
| 0,25 | 1,56 [1,34 đến 1,82] | 4,08 [3,71 đến 4,49] | 12,81 [12,17 đến 13,48] | 29,48 [28,59 đến 30,38] | 48,05 [47,07 đến 49,03] |
| 0,5 | 0,02 [0,01 đến 0,07] | 0,09 [0,05 đến 0,17] | 0,73 [0,58 đến 0,92] | 6,08 [5,63 đến 6,57] | 19,70 [18,93 đến 20,49] |
| 0,75 | 0,00 [0,00 đến 0,04] | 0,01 [0,00 đến 0,06] | 0,11 [0,06 đến 0,20] | 1,32 [1,11 đến 1,56] | 6,02 [5,57 đến 6,50] |
| 1 | 0,02 [0,01 đến 0,07] | 0,12 [0,07 đến 0,21] | 0,36 [0,26 đến 0,50] | 1,27 [1,07 đến 1,51] | 4,01 [3,64 đến 4,41] |

Tại w=0,25, cả hai cỡ mẫu 128/256 đều có giao ở mọi lượt trong kịch bản thiết kế. Trong số 3.331 và 7.252 lượt đạt bảy NI, lần lượt 1.281 và 4.805 lượt đạt toàn luật. Thêm bốn phép fidelity, khả năng có giao và FAD làm giảm xác suất từ 33,31% xuống 12,81% và từ 72,52% xuống 48,05%. Các bảng hiện tại không phân bổ riêng phần giảm cho FAD hay từng endpoint fidelity.

Nếu ΔPQ=0, giữ fidelity thiết kế và đưa sáu hiệu so với S về trung bình FIT, tỷ lệ GO ở n=128/256 là 2,05% [CI95 MC 1,79% đến 2,35%] và 5,52% [5,09% đến 5,98%]. Nếu cả PQ, fidelity và safeguard đều theo FIT, kết quả là 0/10.000 [0% đến 0,0384%] và 842/10.000 = 8,42% [7,89% đến 8,98%]. Tại n=256, có 847 lượt qua riêng xband và cũng 847 lượt qua bảy NI, trong đó 842 lượt đạt toàn luật. Đổi giả định đổi điều kiện giới hạn xác suất GO.

**Quyết định C1-128 trước cổng.** Không có n đạt 80% cho bốn mức w dương của E3 trong năm cỡ mẫu đã xét. Phương án w=0 đạt 81,17% [80,39% đến 81,92%] ở n=256 khi gán cho adapter tắt các hiệu fidelity của kịch bản thiết kế. C1 kết thúc E0 của E3 và giữ DEV_GATE đóng cho thiết kế này, 0 lần mở. C2 tiếp tục H-C1 trên TRAIN/DEV_FIT trước mọi event. DRAFT_E0_REQUIRED áp dụng cho việc chọn n và khóa luật cho một ứng viên khả thi. Bảng dùng cơ cấu cân đều nguồn FIT. Có 25/256 nguồn GATE nằm ở tổ hợp vắng tại FIT. Power trên toàn cơ cấu GATE chưa được xác định. [Đủ 325 kịch bản của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv) · [Bảy điều kiện NI](#khả-năng-đạt-đồng-thời-bảy-điều-kiện-không-kém-hơn) · [Hiệu chuẩn dưới giả thuyết không](#hiệu-chuẩn-hai-phép-kiểm-blend-khi-thiếu-giao)

### FAD của E3 trên DEV_FIT trước cổng

Trên hợp FOCUS/vocal (28 nguồn, 140 cặp), CI95 pointwise của FAD-CLAP E3 trừ S ở w=1 là [−0,03004 đến +0,03590], với hiệu +0,00227. Cận trên vượt biên lập kế hoạch +0,02. Khi adapter tắt (w=0), hiệu đã là −0,05193 [−0,07717 đến −0,02179] giữa E3 FLOAT và S PCM16. Với mỗi lượt bootstrap, C3 lấy cùng nguồn để tính lại cả hai FAD, chia đều trọng số của nguồn cho những biến thể đủ điều kiện. Đây là số thăm dò của DEV_FIT. Quyết định G1 dùng cận một phía và toàn bộ luật trên panel gate sau freeze. C3-v34-033 đã tái lập đủ 15 hiệu so với S. Trong cùng lượt tính độc lập, hiệu w=1 trừ w=0 của E3 là +0,05421 [CI95 +0,00785 đến +0,09867] trên hợp FOCUS. Mốc này đo thay đổi khi bật adapter. Biên G1 vẫn áp cho E3 trừ S. [Hai hệ tham chiếu FAD](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv) [FAD theo năm mức w và ba quần thể](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

### Power mô phỏng trên pilot oracle

C3-v34-017 đã dựng lại đường blend và áp Holm trong 10.000 thí nghiệm mô phỏng từ bốn nguồn E2 theo mask FOCUS. Trong kịch bản làm việc +0,03 Mel-SSIM, +0,5 dB cho cả hai comparator và chênh PQ thật bằng 0, kết quả ở n=256 như sau. Số nguồn dùng để ước lượng phân phối vẫn là bốn.

| w thăm dò | Qua cả bốn kiểm fidelity và có giao | Qua thêm PQ NI so với DFT0 | Khoảng 95% Monte Carlo xấp xỉ cho cột trước |
|---:|---:|---:|---:|
| 0,50 | 100,00% | 29,35% | [28,46%, 30,24%] |
| 0,75 | 100,00% | 22,32% | [21,50%, 23,14%] |
| 1,00 | 99,05% | 17,89% | [17,14%, 18,64%] |

Ở w=1, tăng từ n=90 lên 128 rồi 256 cho xác suất qua bốn fidelity cùng PQ lần lượt là 0,62%, 5,40% và 17,89%. Chưa đưa ViSQOL, KL, FAD hoặc bốn guard thuộc tính vào luật mô phỏng. Thêm điều kiện AND chỉ có thể giảm xác suất qua trong cùng kịch bản. Khoảng Monte Carlo dùng xác suất ± 1,96 lần sai số chuẩn do C3 báo. Nó không bao gồm độ bất định do chỉ có bốn nguồn pilot. Không chọn w từ mô phỏng này. Bốn biên theo loại áp dụng cho thiết kế G1. C3-v34-061 đã giao phương sai thực dụng. Mô phỏng đủ luật trên lưới 16 mức còn mở. [Kết quả C3](../../outputs/lanes/c3/devfit32_v34/matched_power.csv)

Ở nhánh KILL vì thiếu bằng chứng, báo nguyên CI và lý do dừng phát triển D1; chỉ gọi là harm khi cả cận phù hợp vượt biên theo hướng bất lợi. Kết cục thiếu support không tự sinh thêm lần thử hoặc điều chỉnh sau khi nhìn số.

FOCUS_SHA=`0096927e2665a03bf21786d93b3a0c1c21c72ce6`. SPLIT_SHA=`6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571`. Bốn biên NI theo loại đã có số. Các biên chất lượng đã có số. E0 E3 đã chốt tập n khả thi rỗng theo C1-128. N cho ứng viên vòng cuối phụ thuộc E0 riêng và hiệu chuẩn trên chính ứng viên. Các freeze hệ thống thuộc bước mở event. [Nhật ký cổng](GATE_LOG.md)
