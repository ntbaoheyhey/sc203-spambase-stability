Trên lưới blend 16 mức đã khóa, E3 tăng cả Mel-SSIM và Multi-Mel-SNR tại cùng Audiobox PQ ở w=0,25 và w=0,50 trên 32 nguồn DEV_FIT, với cả hai cận dưới CI95 có điều kiện đều dương. Trên 28 nguồn FOCUS, CI95 của hiệu Multi-Mel-SNR chứa 0 ở cả bốn w dương.

## Lưới blend 16 mức đã khóa

Ở w=0,25, trên 32 nguồn/224 cặp, E3 trừ blend cho Mel-SSIM +0,03849 [0,02957 đến 0,04832] và Multi-Mel-SNR +0,24981 dB [0,09602 đến 0,45670]. Trên 28 nguồn/140 cặp FOCUS, các hiệu là +0,03422 [−0,00446 đến 0,04403] và +0,26265 dB [−0,03767 đến 0,53758]. CI95 dùng 9.307/10.000 lượt có giao trên toàn tập và 8.422/10.000 trên FOCUS. Các nguồn DEV_FIT đã xuất hiện trong tập huấn luyện của SonicMaster. [Bảng hiệu theo nguồn và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_paired.csv)

C4 khóa năm α bổ sung 0,05, 0,15, 0,25, 0,35 và 0,45 trước khi chấm. C3 áp cùng mask và cùng lượt nguồn như lưới 11, lấy trung bình các biến thể trong từng nguồn rồi dựng lại toàn bộ đường trong từng lượt. Tại mỗi giao PQ, C3 chọn fidelity mạnh nhất riêng cho từng endpoint. Cả mười đường trung bình có đúng một nghiệm. Ở w=0,25, lưới 16 có thêm 184 lượt được hỗ trợ trên toàn tập và 181 lượt trên FOCUS so với lưới 11. So với chỉ dùng hai đầu S/X, nội điểm bổ sung lần lượt 275 và 803 lượt. [Mọi giao, fidelity và nghiệm mạnh nhất](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_blend_crossings.csv) · [Độ phủ và các lượt nhiều nghiệm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_pq_support.csv)

C1-125 đã đối chiếu từ điểm PQ và fidelity gốc. Cả bốn hàng tại w=0,25 khớp PQ đích, toàn bộ nghiệm α, fidelity mạnh nhất ở từng endpoint, hiệu E3 trừ blend, hai cận CI95 có điều kiện và số lượt có hoặc thiếu giao. Sai khác tuyệt đối lớn nhất là 5,76 × 10⁻¹⁴. [Bảng K4 lưới 16](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend16-w025-k4-r1/e3_blend_k4.csv)

<details><summary>Đủ năm mức w ở lưới 16</summary>

| Panel, nguồn/cặp | w | PQ đích | α | Mel / dB của blend tại giao | ΔMel [CI95] | ΔSNR, dB [CI95] | Có / thiếu giao |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT, 32/224 | 0,00 | 7,63582 | 0,00023 | 0,62972 / 5,3706 | −0,00002 [−0,01570 đến −0,00000096] | −0,00099 [−0,40677 đến −0,00003] | 7.568 / 2.432 |
| DEV_FIT, 32/224 | 0,25 | 7,61925 | 0,09079 | 0,64066 / 5,7004 | +0,03849 [+0,02957 đến +0,04832] | +0,24981 [+0,09602 đến +0,45670] | 9.307 / 693 |
| DEV_FIT, 32/224 | 0,50 | 7,57038 | 0,20271 | 0,65939 / 5,8836 | +0,07366 [+0,06067 đến +0,08738] | +0,25690 [+0,07487 đến +0,45878] | 9.919 / 81 |
| DEV_FIT, 32/224 | 0,75 | 7,52290 | 0,30500 | 0,67681 / 5,9547 | +0,08581 [+0,06935 đến +0,10300] | +0,15866 [−0,05466 đến +0,38808] | 9.962 / 38 |
| DEV_FIT, 32/224 | 1,00 | 7,46811 | 0,42152 | 0,69675 / 5,9802 | +0,07819 [+0,05884 đến +0,09648] | +0,02358 [−0,22749 đến +0,29573] | 9.998 / 2 |
| FOCUS, 28/140 | 0,00 | 7,58095 | 0,00078 | 0,63432 / 5,9911 | −0,00004 [−0,07631 đến −0,00000093] | −0,00264 [−0,69462 đến −0,00004] | 7.222 / 2.778 |
| FOCUS, 28/140 | 0,25 | 7,57027 | 0,10564 | 0,64291 / 6,3065 | +0,03422 [−0,00446 đến +0,04403] | +0,26265 [−0,03767 đến +0,53758] | 8.422 / 1.578 |
| FOCUS, 28/140 | 0,50 | 7,53410 | 0,23491 | 0,66071 / 6,5715 | +0,06726 [+0,04133 đến +0,08621] | +0,25037 [−0,02125 đến +0,59364] | 9.565 / 435 |
| FOCUS, 28/140 | 0,75 | 7,49720 | 0,36002 | 0,68013 / 6,7569 | +0,07944 [+0,04948 đến +0,10711] | +0,10244 [−0,20765 đến +0,48748] | 9.771 / 229 |
| FOCUS, 28/140 | 1,00 | 7,44071 | 0,53559 | 0,70840 / 6,9151 | +0,06640 [+0,03512 đến +0,09492] | −0,09874 [−0,50042 đến +0,33533] | 9.997 / 3 |

</details>

Khi yêu cầu có giao với cả blend và IAD-S ở w=0,25, FOCUS còn 6.849 lượt. Hiệu nhỏ hơn trước hai đối chứng là +0,03294 Mel [0,01996 đến 0,04066] và +0,26265 dB [0,00930 đến 0,54714]. CI95 này mô tả nhóm có giao chung. Trên DEV_FIT32, miền PQ trung bình của blend là [7,04944 đến 7,63584] và của IAD-S là [7,56926 đến 7,65297]. Trên FOCUS, hai miền lần lượt là [7,10253 đến 7,58096] và [7,52165 đến 7,59730]. Ở w=0,75 và 1, PQ của E3 nằm ngoài miền trung bình IAD-S của cả hai panel. [Miền chung và bốn nhóm lượt bootstrap](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_joint_controls.csv) · [Nghiệm của từng đối chứng](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_joint_control_crossings.csv)

<details><summary>So đồng thời với blend 16 mức và IAD-S</summary>

| Panel, nguồn/cặp | w E3 | w IAD-S ở giao | Cả hai / chỉ blend / chỉ IAD-S / thiếu cả hai | Hiệu Mel nhỏ hơn [CI95] | Hiệu SNR nhỏ hơn, dB [CI95] |
|---|---:|---:|---:|---:|---:|
| DEV_FIT, 32/224 | 0,00 | 0,00000, 0,54094 | 7.568 / 0 / 2.432 / 0 | −0,01044 [−0,01573 đến −0,00004] | −0,05412 [−0,40677 đến −0,00026] |
| DEV_FIT, 32/224 | 0,25 | 0,66807 | 8.350 / 957 / 351 / 342 | +0,03849 [+0,02960 đến +0,04602] | +0,24981 [+0,09796 đến +0,46002] |
| DEV_FIT, 32/224 | 0,50 | 0,99284 | 4.957 / 4.962 / 8 / 73 | +0,07366 [+0,06054 đến +0,08912] | +0,25690 [+0,08310 đến +0,46742] |
| DEV_FIT, 32/224 | 0,75 | ngoài miền | 2.146 / 7.816 / 1 / 37 | chưa xác định [+0,06831 đến +0,10787] | chưa xác định [−0,02615 đến +0,40078] |
| DEV_FIT, 32/224 | 1,00 | ngoài miền | 622 / 9.376 / 0 / 2 | chưa xác định [+0,05153 đến +0,10283] | chưa xác định [−0,17897 đến +0,27319] |
| FOCUS, 28/140 | 0,00 | 0,00000, 0,55085 | 7.222 / 0 / 2.778 / 0 | −0,00985 [−0,07631 đến −0,00002] | −0,02948 [−0,69462 đến −0,00013] |
| FOCUS, 28/140 | 0,25 | 0,64210 | 6.849 / 1.573 / 737 / 841 | +0,03294 [+0,01996 đến +0,04066] | +0,26265 [+0,00930 đến +0,54714] |
| FOCUS, 28/140 | 0,50 | 0,91351 | 5.236 / 4.329 / 74 / 361 | +0,06726 [+0,04346 đến +0,08743] | +0,25037 [−0,00289 đến +0,62357] |
| FOCUS, 28/140 | 0,75 | ngoài miền | 3.188 / 6.583 / 13 / 216 | chưa xác định [+0,04653 đến +0,11228] | chưa xác định [−0,15910 đến +0,55747] |
| FOCUS, 28/140 | 1,00 | ngoài miền | 1.361 / 8.636 / 0 / 3 | chưa xác định [+0,02515 đến +0,10097] | chưa xác định [−0,45062 đến +0,48207] |

</details>

[Bảng nguồn × arm × metric](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/source_arm_metric.csv) · [Bảng FOCUS 2.604 hàng đủ biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/focus_source_arm_metric.csv) · [Trung bình và CI95 theo arm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/arm_summary.csv)

## Lưới blend 11 mức đã đủ 32 nguồn

Ở cùng Audiobox PQ trên lưới blend 11 mức, E3 tăng cả Mel-SSIM và Multi-Mel-SNR ở w=0,25 và w=0,50 trên 32 nguồn DEV_FIT. Hai cận dưới CI95 có điều kiện đều dương. Trên 28 nguồn FOCUS, CI95 của hiệu Multi-Mel-SNR chứa 0 ở cả bốn mức w dương.

Ở w=0,25, E3 trừ blend trên 32 nguồn/224 cặp có Mel-SSIM +0,03885 [0,02957 đến 0,05005] và Multi-Mel-SNR +0,27523 dB [0,10271 đến 0,57465]. Trên FOCUS (28 nguồn/140 cặp), các hiệu là +0,03423 [−0,00551 đến 0,04456] và +0,26414 dB [−0,03210 đến 0,60376]. Hai khoảng FOCUS dùng 8.241/10.000 lượt dựng lại đường có giao. DEV_FIT là dữ liệu SonicMaster đã thấy khi huấn luyện. [Hiệu và độ phủ ở mọi w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv)

C3 lấy trung bình các biến thể đủ điều kiện trong từng nguồn. Mỗi lượt bootstrap ghép lấy lại cùng các nguồn cho E3 và tất cả điểm lưới. C3 xét mọi đoạn α, rồi chọn fidelity cao nhất của blend riêng cho từng endpoint. Mỗi đường trung bình có một nghiệm ở từng w. Trên FOCUS tại w=0,25, các nội điểm bổ sung 622 lượt mà hai đầu S/X chưa kẹp được PQ. Các bảng dưới dùng CI95 percentile có điều kiện trên những lượt có giao, seed 20261120. [Mọi giao và fidelity ở hai đầu nghiệm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_blend_crossings.csv) · [Miền PQ, lượt nhiều nghiệm và lượt thiếu giao](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_pq_support.csv)

C3 đã tính lại số ở w=0,25 từ điểm từng biến thể của E3 và blend cho C1-122. Cả bốn hàng trên hai panel khớp PQ đích, nghiệm α, fidelity mạnh nhất, hiệu ghép, hai cận CI95 và số lượt có/thiếu giao. Sai khác lớn nhất là 1,04 × 10⁻¹³. [K4 của lưới 11](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend11-w025-k4-r1/e3_blend_k4.csv)

<details><summary>Điểm ghép blend ở cả năm mức w</summary>

| Panel, nguồn/cặp | w | PQ đích | α | Mel / dB của blend tại giao | ΔMel [CI95] | ΔSNR, dB [CI95] | Có / thiếu giao |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV_FIT, 32/224 | 0,00 | 7,63582 | 0,00010 | 0,62971 / 5,3700 | −0,00001 [−0,01527 đến −0,00000076] | −0,0004 [−0,3943 đến −0,00001410] | 7.562 / 2.438 |
| DEV_FIT, 32/224 | 0,25 | 7,61925 | 0,08554 | 0,64029 / 5,6750 | +0,03885 [+0,02957 đến +0,05005] | +0,2752 [+0,1027 đến +0,5746] | 9.123 / 877 |
| DEV_FIT, 32/224 | 0,50 | 7,57038 | 0,20274 | 0,65940 / 5,8833 | +0,07366 [+0,06061 đến +0,08770] | +0,2573 [+0,0796 đến +0,4679] | 9.906 / 94 |
| DEV_FIT, 32/224 | 0,75 | 7,52290 | 0,30495 | 0,67680 / 5,9542 | +0,08582 [+0,06943 đến +0,10293] | +0,1591 [−0,0524 đến +0,3907] | 9.960 / 40 |
| DEV_FIT, 32/224 | 1,00 | 7,46811 | 0,42161 | 0,69672 / 5,9786 | +0,07822 [+0,05884 đến +0,09645] | +0,0252 [−0,2264 đến +0,2976] | 9.997 / 3 |
| FOCUS, 28/140 | 0,00 | 7,58095 | 0,00019 | 0,63429 / 5,9890 | −0,00002 [−0,07673 đến −0,00000072] | −0,0006 [−0,6938 đến −0,00001734] | 7.104 / 2.896 |
| FOCUS, 28/140 | 0,25 | 7,57027 | 0,10532 | 0,64290 / 6,3050 | +0,03423 [−0,00551 đến +0,04456] | +0,2641 [−0,0321 đến +0,6038] | 8.241 / 1.759 |
| FOCUS, 28/140 | 0,50 | 7,53410 | 0,23524 | 0,66085 / 6,5683 | +0,06711 [+0,04154 đến +0,08618] | +0,2536 [−0,0170 đến +0,5995] | 9.544 / 456 |
| FOCUS, 28/140 | 0,75 | 7,49720 | 0,35923 | 0,68005 / 6,7523 | +0,07952 [+0,04958 đến +0,10710] | +0,1070 [−0,2043 đến +0,4889] | 9.765 / 235 |
| FOCUS, 28/140 | 1,00 | 7,44071 | 0,53559 | 0,70840 / 6,9151 | +0,06640 [+0,03512 đến +0,09475] | −0,0987 [−0,5004 đến +0,3360] | 9.996 / 4 |

</details>

Khi đòi hỏi cả blend và IAD-S khớp PQ của E3, FOCUS tại w=0,25 còn 6.708 lượt. Hiệu nhỏ hơn so với hai đối chứng là +0,03294 Mel [0,01990 đến 0,04070] và +0,26414 dB [0,01612 đến 0,60530]. Đây là nhóm lượt hẹp hơn 8.241 lượt dùng để so riêng blend. Trên DEV_FIT32, miền PQ trung bình của blend là [7,04944 đến 7,63584] và của IAD-S là [7,56926 đến 7,65297]. Trên FOCUS, hai miền lần lượt là [7,10253 đến 7,58096] và [7,52165 đến 7,59730]. Ở w=0,75 và 1, đích của đường trung bình nằm ngoài miền IAD-S trên cả hai panel. [Hiệu nhỏ hơn và bốn nhóm lượt](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_joint_controls.csv) · [Mọi nghiệm của hai đối chứng](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_joint_control_crossings.csv)

<details><summary>Giao đồng thời với blend và IAD-S ở cả năm mức w</summary>

| Panel, nguồn/cặp | w E3 | w IAD-S ở giao | Cả hai / chỉ blend / chỉ IAD-S / thiếu cả hai | Hiệu Mel nhỏ hơn [CI95] | Hiệu SNR nhỏ hơn, dB [CI95] |
|---|---:|---:|---:|---:|---:|
| DEV_FIT, 32/224 | 0,00 | 0,00000, 0,54094 | 7.562 / 0 / 2.438 / 0 | −0,01044 [−0,01529 đến −0,00002] | −0,0541 [−0,3943 đến −0,0001] |
| DEV_FIT, 32/224 | 0,25 | 0,66807 | 8.225 / 898 / 476 / 401 | +0,03883 [+0,02960 đến +0,04637] | +0,2752 [+0,1051 đến +0,5676] |
| DEV_FIT, 32/224 | 0,50 | 0,99284 | 4.948 / 4.958 / 17 / 77 | +0,07366 [+0,06048 đến +0,08940] | +0,2573 [+0,0869 đến +0,4778] |
| DEV_FIT, 32/224 | 0,75 | ngoài miền | 2.145 / 7.815 / 2 / 38 | chưa xác định [+0,06847 đến +0,10801] | chưa xác định [−0,0233 đến +0,4066] |
| DEV_FIT, 32/224 | 1,00 | ngoài miền | 621 / 9.376 / 1 / 2 | chưa xác định [+0,05152 đến +0,10218] | chưa xác định [−0,1761 đến +0,2736] |
| FOCUS, 28/140 | 0,00 | 0,00000, 0,55085 | 7.104 / 0 / 2.896 / 0 | −0,00985 [−0,07673 đến −0,00001] | −0,0295 [−0,6938 đến −0,0001] |
| FOCUS, 28/140 | 0,25 | 0,64210 | 6.708 / 1.533 / 878 / 881 | +0,03294 [+0,01990 đến +0,04070] | +0,2641 [+0,0161 đến +0,6053] |
| FOCUS, 28/140 | 0,50 | 0,91351 | 5.220 / 4.324 / 90 / 366 | +0,06711 [+0,04376 đến +0,08751] | +0,2536 [+0,00002232 đến +0,6290] |
| FOCUS, 28/140 | 0,75 | ngoài miền | 3.186 / 6.579 / 15 / 220 | chưa xác định [+0,04653 đến +0,11213] | chưa xác định [−0,1566 đến +0,5598] |
| FOCUS, 28/140 | 1,00 | ngoài miền | 1.360 / 8.636 / 1 / 3 | chưa xác định [+0,02515 đến +0,10068] | chưa xác định [−0,4508 đến +0,4821] |

</details>

[Bảng nguồn × arm × metric trên toàn tập](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/source_arm_metric.csv) · [Bảng sau mask FOCUS](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/focus_source_arm_metric.csv) · [Trung bình và CI95 theo arm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/arm_summary.csv)

## E3 thực dụng trên DEV_FIT32

| w | Nguồn / cặp | Audiobox PQ | Mel-SSIM | Multi-Mel-SNR (dB) | LSD | KL thô |
|---:|---:|---:|---:|---:|---:|---:|
| 0,00 | 32 / 224 | 7,636 [7,391 đến 7,840] | 0,630 [0,608 đến 0,653] | 5,37 [4,74 đến 5,98] | 15,09 [14,43 đến 15,81] | 0,000633 [0,000540 đến 0,000740] |
| 0,25 | 32 / 224 | 7,619 [7,375 đến 7,826] | 0,679 [0,658 đến 0,700] | 5,95 [5,33 đến 6,54] | 13,14 [12,58 đến 13,77] | 0,000723 [0,000617 đến 0,000843] |
| 0,50 | 32 / 224 | 7,570 [7,327 đến 7,784] | 0,733 [0,714 đến 0,751] | 6,14 [5,54 đến 6,73] | 11,81 [11,30 đến 12,39] | 0,000902 [0,000784 đến 0,001034] |
| 0,75 | 32 / 224 | 7,523 [7,277 đến 7,746] | 0,763 [0,744 đến 0,780] | 6,11 [5,51 đến 6,70] | 11,17 [10,67 đến 11,75] | 0,001135 [0,000991 đến 0,001291] |
| 1,00 | 32 / 224 | 7,468 [7,215 đến 7,700] | 0,775 [0,756 đến 0,792] | 6,00 [5,39 đến 6,60] | 10,90 [10,39 đến 11,50] | 0,001322 [0,001146 đến 0,001516] |

Mỗi ô ghi trung bình và CI95 pointwise từ 10.000 lần lấy mẫu theo nguồn, seed 20261120. Mỗi nguồn đóng góp trung bình của bảy biến thể. Đây là các nguồn SonicMaster đã thấy khi huấn luyện. [Bảng theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-post-tables-r1/source_arm_metric.csv) · [Mọi arm và metric theo cohort](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-post-tables-r1/arm_summary.csv)

Trên FOCUS (28 nguồn, 140 cặp), ở w = 0,25, hiệu E3 trừ S là +0,0429 Mel-SSIM [0,0350 đến 0,0509], +0,581 dB [0,381 đến 0,821] và −0,0107 PQ [−0,0402 đến +0,0180]. Ở w = 1, các hiệu tương ứng là +0,1405 [0,1169 đến 0,1640], +0,828 dB [0,386 đến 1,320] và −0,1403 [−0,2501 đến −0,0272]. KL thô tăng +0,000825 [0,000610 đến 0,001058] ở w = 1, so với biên lập kế hoạch +0,00027433. Trong nhóm chỉ có lỗi xband (8 nguồn, 9 cặp), lỗi cosin ở w = 1 tăng +0,01442 [0,00451 đến 0,02921] so với S. Đây là CI95 thăm dò. [Các hiệu ghép từng w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv) · [Sai số theo loại lỗi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_type_errors.csv) · [Biên theo loại đã ấn định](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/focus_type_margins.csv)

So với M1 ở w=1 trên cùng 32 nguồn, hiệu E3 trừ M1 là +0,02588 Mel-SSIM [CI95 0,00735 đến 0,04514] và −3,416 dB Multi-Mel-SNR [−5,107 đến −1,693]. Trên FOCUS n=28, hiệu tương ứng là −0,01308 [−0,04408 đến +0,01653] và −9,051 dB [−14,902 đến −3,947]. PQ của M1 trong lượt này có bốn nguồn. [Các hiệu E3 trừ M1 và độ phủ theo metric](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv)

C3 đã kiểm lại 21 ước lượng và các cận CI95 mà C1 yêu cầu cho bản thảo từ điểm gốc theo biến thể. Cả 15 tọa độ của đường E3, ba hiệu w=1 trừ S trên toàn tập, hai hiệu KL trên FOCUS và hiệu lỗi cosin xband đơn đều khớp. Sai khác lớn nhất là 8,88 × 10⁻¹⁶. Trên tám nguồn xband đơn, lỗi cosin tuyệt đối của E3 w=1 là 0,02369 [0,00836 đến 0,04718]. [Bảng kiểm độc lập và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv)

## ViSQOL của E3 so với S

Ở w=0,25, ViSQOL của E3 tăng trung bình 0,08196 điểm so với S trên 32 nguồn và 0,08899 điểm trên 28 nguồn FOCUS. Cả năm mức w có đủ 224 cặp. CI95 lấy mẫu lại nguồn 10.000 lần sau khi áp mask, seed 20261120.

| w | DEV_FIT32, 32 nguồn/224 cặp, hiệu [CI95] | FOCUS, 28 nguồn/140 cặp, hiệu [CI95] |
|---:|---:|---:|
| 0 | −0,000050 [−0,000077 đến −0,000024] | −0,000053 [−0,000078 đến −0,000031] |
| 0,25 | +0,08196 [0,05956 đến 0,10616] | +0,08899 [0,06384 đến 0,11397] |
| 0,50 | +0,13142 [0,09714 đến 0,16622] | +0,13335 [0,09383 đến 0,17270] |
| 0,75 | +0,13660 [0,09705 đến 0,17625] | +0,13251 [0,08451 đến 0,17993] |
| 1 | +0,11407 [0,06951 đến 0,15915] | +0,10729 [0,05128 đến 0,16175] |

Điểm đến từ 1.120 hàng ViSQOL đã ghi trong lượt E3 gốc. C3 ghép theo cùng biến thể với S, tính trung bình trong nguồn rồi cân đều các nguồn. [Bảng hiệu ghép và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-visqol-guard-power-r3/e3_paired.csv)

## Lượt trung gian trên 12 nguồn của lưới blend

Ở w=1, hiệu Mel-SSIM trung bình trên 12 nguồn đủ lưới là +0,10071. Khoảng tin cậy của hiệu Multi-Mel-SNR trải cả hai phía của 0. C3 lấy cùng nguồn cho E3 và 11 mức blend, tính lại giao điểm trên từng đoạn α kề nhau trong mỗi lượt lấy mẫu, rồi chọn fidelity lớn nhất cho từng metric ở các giao điểm. Bảng dùng CI95 có điều kiện trên các lượt có giao. Cả năm mức w đều có lượt thiếu giao trên cả hai panel.

| Panel và số nguồn / cặp | w | PQ đích | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Lượt có giao / 10.000 |
|---|---:|---:|---:|---:|---:|
| DEV_FIT, 12 / 84 | 0,25 | 7,5713 | +0,04220 [+0,03046 đến +0,05848] | +0,300 [+0,100 đến +0,757] | 9.419 |
| DEV_FIT, 12 / 84 | 0,50 | 7,5317 | +0,08792 [+0,07115 đến +0,11096] | +0,444 [+0,147 đến +0,867] | 9.911 |
| DEV_FIT, 12 / 84 | 0,75 | 7,4818 | +0,10591 [+0,07969 đến +0,13343] | +0,412 [+0,025 đến +0,908] | 9.959 |
| DEV_FIT, 12 / 84 | 1,00 | 7,4206 | +0,10071 [+0,06713 đến +0,12978] | +0,355 [−0,113 đến +0,895] | 9.999 |
| FOCUS, 12 / 55 | 0,25 | 7,5771 | +0,03367 [+0,01634 đến +0,04492] | +0,293 [+0,029 đến +0,646] | 9.248 |
| FOCUS, 12 / 55 | 0,50 | 7,5496 | +0,08234 [+0,05823 đến +0,10057] | +0,459 [+0,143 đến +0,898] | 9.478 |
| FOCUS, 12 / 55 | 0,75 | 7,5245 | +0,11234 [+0,07110 đến +0,14048] | +0,489 [+0,050 đến +1,045] | 9.151 |
| FOCUS, 12 / 55 | 1,00 | 7,4747 | +0,10910 [+0,05707 đến +0,14883] | +0,381 [−0,135 đến +1,092] | 9.779 |

Ở w=0, số lượt có giao là 7.230/10.000 trên 84 cặp và 6.571/10.000 trên 55 cặp FOCUS. Độ phủ là 12/32 nguồn DEV_FIT và 12/28 nguồn FOCUS. Các nguồn có mặt do tiến độ thu tệp. Hai đầu S/X trên cohort đầy đủ vẫn cho cận dưới về số lượt có giao. [Hiệu ghép và độ phủ cả năm w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv) · [PQ và số draw theo panel](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_pq_support.csv) · [Tọa độ từng arm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/arm_summary.csv)

**Lượt đầu trên bốn nguồn.** Trên bốn nguồn có đủ 11 điểm blend (28 cặp), PQ đích ở w = 1 là 7,0720. E3 trừ blend đạt +0,08678 Mel-SSIM [0,02799 đến 0,13583] và +0,977 dB [0,282 đến 1,886]. Trong FOCUS của cùng bốn nguồn (18 cặp), PQ đích là 7,0818, các hiệu là +0,08083 [0,02438 đến 0,14594] và +1,073 dB [0,638 đến 2,647]. Cả 10.000 lần lấy mẫu đều có giao ở w = 1. Với w = 0 / 0,25 / 0,50 / 0,75 / 1, số lần thiếu giao trên 28 cặp là 3.266 / 1.865 / 197 / 0 / 0, còn trên 18 cặp FOCUS là 6.756 / 369 / 0 / 47 / 0. Từng lần lấy mẫu dùng cùng nguồn cho cả hai đường và chọn fidelity cao nhất của các đoạn α kề nhau có giao cho từng endpoint. Điểm E3 dùng latent dự đoán. Các mốc PQ này chỉ đại diện cho bốn nguồn có đủ lưới. [Bảng miền PQ, độ phủ và khoảng có điều kiện](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv)

Trên 28 nguồn FOCUS, FAD-CLAP của E3 ở w = 0,25 thấp hơn S 0,0560 đơn vị. Ở w = 1, CI95 của hiệu E3 trừ S kéo tới +0,0359 và bao gồm mức xấu đi vượt biên +0,02 đang dùng để lập kế hoạch G1.

## E3 dùng đúng X so với IAD-S

Ở cùng w=1, điều kiện X đích tăng fidelity so với đối chứng chỉ nhận S. Trên DEV_FIT32 (32 nguồn, 224 cặp), hiệu E3 đúng X trừ IAD-S là +0,13725 Mel-SSIM [CI95 0,12024 đến 0,15271], +0,6364 dB Multi-Mel-SNR [0,3842 đến 0,9027] và −0,1012 PQ [−0,2281 đến +0,0296]. Trên FOCUS, lỗi cosin xband ở w=1 tăng +0,01238 [0,00454 đến 0,02280] trên tám nguồn/chín cặp có lỗi đơn. Các hiệu cùng w ở mức 0 bằng 0 vì hai arm dùng cùng PCM ở cả 224 cặp. [Điểm theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/source_arm_metric.csv) · [So sánh từng loại lỗi](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_type_errors.csv)

Bảng xband cho C2 giữ chín biến thể lỗi xband đơn của tám nguồn, sau khi loại các hàng có clipping ẩn. Mỗi biến thể có bốn điểm gốc cho S, năm mức E3 đúng X và năm mức IAD-S. Nguồn 1184762 đóng góp hai biến thể, bảy nguồn còn lại mỗi nguồn một biến thể. Khi tính hiệu và CI95 theo nguồn, hai biến thể của 1184762 được lấy trung bình trước. Chín hàng IAD-S ở w=0 dùng PCM của E3 cùng mức và có cột chỉ rõ hàng gốc. [99 hàng xband theo biến thể](../../../outputs/lanes/c3/devfit32_v34/locked_single_xband_variants.csv)

| w | ΔMel-SSIM cùng w, FOCUS (28 / 140) | ΔMulti-Mel-SNR (dB) | ΔAudiobox PQ |
|---:|---:|---:|---:|
| 0,00 | 0,0000 [0,0000 đến 0,0000] | 0,000 [0,000 đến 0,000] | 0,0000 [0,0000 đến 0,0000] |
| 0,25 | 0,0361 [0,0286 đến 0,0437] | 0,542 [0,372 đến 0,753] | −0,0270 [−0,0797 đến 0,0183] |
| 0,50 | 0,0839 [0,0675 đến 0,1003] | 0,798 [0,539 đến 1,124] | −0,0528 [−0,1520 đến 0,0421] |
| 0,75 | 0,1153 [0,0942 đến 0,1362] | 0,863 [0,558 đến 1,223] | −0,0604 [−0,1929 đến 0,0716] |
| 1,00 | 0,1333 [0,1103 đến 0,1559] | 0,865 [0,522 đến 1,259] | −0,0809 [−0,2259 đến 0,0674] |

**So với đường IAD-S tại cùng PQ.** Miền PQ trung bình của năm w đối chứng là [7,56926 đến 7,65297] trên DEV_FIT32 và [7,52165 đến 7,59730] trên FOCUS. Ở w=0,25 và 0,50, so sánh tại PQ đích cho hiệu fidelity dương trên mẫu quan sát ở cả hai panel. Các khoảng trong hai hàng w này chỉ dùng những draw có giao. Ở w=0,75 và 1, PQ đích của mẫu nằm ngoài miền đối chứng ở cả hai panel.

| Panel (nguồn / cặp) | w E3 | PQ đích | Draw có giao / 10.000 | ΔMel-SSIM tại PQ đích | ΔMulti-Mel-SNR (dB) tại PQ đích |
|---|---:|---:|---:|---:|---:|
| DEV_FIT32 (32 / 224) | 0,00 | 7,6358 | 10.000 | −0,0104 [−0,0129 đến 0,0000] | −0,054 [−0,118 đến 0,000] |
| DEV_FIT32 (32 / 224) | 0,25 | 7,6192 | 8.701 | 0,0388 [0,0323 đến 0,0475] (có ĐK) | 0,537 [0,416 đến 0,672] (có ĐK) |
| DEV_FIT32 (32 / 224) | 0,50 | 7,5704 | 4.965 | 0,0953 [0,0801 đến 0,1053] (có ĐK) | 0,772 [0,552 đến 0,911] (có ĐK) |
| DEV_FIT32 (32 / 224) | 0,75 | 7,5229 | 2.147 | ngoài miền | ngoài miền |
| DEV_FIT32 (32 / 224) | 1,00 | 7,4681 | 622 | ngoài miền | ngoài miền |
| FOCUS (28 / 140) | 0,00 | 7,5809 | 10.000 | −0,0099 [−0,0123 đến 0,0000] | −0,029 [−0,116 đến 0,000] |
| FOCUS (28 / 140) | 0,25 | 7,5703 | 7.586 | 0,0329 [0,0264 đến 0,0417] (có ĐK) | 0,561 [0,396 đến 0,753] (có ĐK) |
| FOCUS (28 / 140) | 0,50 | 7,5341 | 5.310 | 0,0855 [0,0676 đến 0,1002] (có ĐK) | 0,855 [0,552 đến 1,129] (có ĐK) |
| FOCUS (28 / 140) | 0,75 | 7,4972 | 3.201 | ngoài miền | ngoài miền |
| FOCUS (28 / 140) | 1,00 | 7,4407 | 1.361 | ngoài miền | ngoài miền |

Mỗi draw lấy lại cùng nguồn cho E3 và năm w IAD-S. C3 kiểm mọi đoạn giữa hai w kề nhau, chọn fidelity cao nhất tại giao điểm riêng cho từng endpoint. Do đó so với đường ở PQ của w=0 vẫn có thể cho hiệu âm dù so đúng hai arm cùng w=0 cho hiệu bằng 0. Khi một số draw thiếu giao, CI95 có điều kiện chỉ mô tả phần có giao. Ở w=1 trên FOCUS, chỉ 1.361/10.000 draw có giao. Phép đo ViSQOL và endpoint vocal của các đối chứng còn thiếu ở lượt này. [Các hiệu, độ phủ, CI95 và số draw thiếu giao](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Trung bình theo arm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/arm_summary.csv)

C3 đã kiểm lại 26/26 hàng cho mục Conditioning Controls từ hai output scalar gốc. K4 khớp cả sáu hiệu cùng w=1 và 20 hiệu theo đường IAD-S, gồm trạng thái tại PQ đích, các khoảng có điều kiện và số draw có hoặc thiếu giao. Sai khác liên tục lớn nhất là 5,50 × 10⁻¹⁵. [Bảng kiểm K4 IAD-S](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv)

## FAD-CLAP của E3 thực dụng

Bảng ghi FAD của E3 trừ FAD của S. Giá trị âm đồng nghĩa với phân phối embedding E3 gần phân phối sạch hơn theo FAD. Mỗi nguồn có trọng số bằng nhau, chia đều cho các biến thể đủ điều kiện của nguồn. Trong mỗi draw C3 tính lại cả hai FAD, rồi lấy hiệu. CI95 pointwise dùng 10.000 draw theo nguồn, seed 20261120. Cột vocal dùng embedding của bản phối có giọng hát.

| w | DEV_FIT32, 32 nguồn/224 cặp [CI95] | FOCUS, 28 nguồn/140 cặp [CI95] | Vocal, 17 nguồn/119 cặp [CI95] |
|---:|---:|---:|---:|
| 0,00 | −0,0513 [−0,0760 đến −0,0254] | −0,0519 [−0,0772 đến −0,0218] | −0,0388 [−0,0697 đến 0,0035] |
| 0,25 | −0,0441 [−0,0721 đến −0,0164] | −0,0560 [−0,1037 đến −0,0155] | −0,0238 [−0,0550 đến 0,0142] |
| 0,50 | −0,0376 [−0,0603 đến −0,0098] | −0,0480 [−0,0908 đến −0,0094] | −0,0180 [−0,0446 đến 0,0189] |
| 0,75 | −0,0189 [−0,0365 đến 0,0061] | −0,0290 [−0,0587 đến 0,0007] | −0,0033 [−0,0269 đến 0,0279] |
| 1,00 | 0,0167 [−0,0020 đến 0,0430] | 0,0023 [−0,0300 đến 0,0359] | 0,0285 [−0,0013 đến 0,0635] |

Ở w = 0, E3 tắt adapter và xuất FLOAT từ các latent chunk đã pin. Bảng dùng tham chiếu S WAV PCM16 của giao thức C3. Chênh lệch giữa hai bản ở w = 0 đã có trước khi tăng w. Dữ liệu DEV_FIT gồm các nguồn SonicMaster đã thấy. Các khoảng trên cung cấp bằng chứng thăm dò cho C1; quyết định cổng cần panel đã khóa. [Bảng FAD tuyệt đối và ghép với tham chiếu](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)

**FAD khi bật adapter.** C3 tính lại từ embedding gốc bằng SVD, dùng cùng nguồn ở hai vế. Cả 15 hiệu so với S cùng các cận CI95 khớp bảng đã giao, sai khác tối đa 2,24 × 10⁻¹⁵. Bảng dưới lấy E3 w=0 làm mốc cho cả bốn mức w dương. Trên FOCUS, CI95 ở w=0,25 bao gồm 0. Ở w=1, FAD tăng so với khi tắt adapter trên cả ba panel. Mỗi hàng đủ 10.000 draw, CI95 pointwise. Cột vocal đo bản phối chứa giọng hát. [Cả 27 phép so và độ phủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv)

| w | DEV_FIT32, 32 nguồn / 224 cặp | FOCUS, 28 nguồn / 140 cặp | Bản phối vocal, 17 nguồn / 119 cặp |
|---:|---:|---:|---:|
| 0,25 | +0,00724 [−0,00317 đến +0,01814] | −0,00407 [−0,03970 đến +0,01790] | +0,01497 [+0,00014 đến +0,03059] |
| 0,50 | +0,01372 [−0,00000 đến +0,03209] | +0,00391 [−0,02765 đến +0,02867] | +0,02075 [−0,00352 đến +0,04800] |
| 0,75 | +0,03241 [+0,01260 đến +0,05853] | +0,02296 [−0,00604 đến +0,05084] | +0,03550 [−0,00103 đến +0,07235] |
| 1,00 | +0,06800 [+0,03632 đến +0,10691] | +0,05421 [+0,00785 đến +0,09867] | +0,06732 [+0,00981 đến +0,12374] |

**Chẩn đoán CLAP theo cách xuất waveform.** Trong cùng một lần nạp HTSAT, E3 off và S PCM16 cho kết quả rất gần nhau ở clip có sai khác PCM lớn nhất mà C2 báo. Ở clip có khoảng cách embedding cũ lớn nhất trong 224 cặp, thay S FLOAT bằng S PCM16 làm L2 tăng đến 0,48212. Hai lần đọc S PCM16 có đầu vào lượng tử hóa và vector đầu ra trùng nhau ở cả hai clip.

| Clip chẩn đoán (mỗi hàng một nguồn) | Số mẫu int16 khác, off so S FLOAT / PCM16 | L2 off so S FLOAT / PCM16 | L2 S FLOAT so PCM16 | L2 vector cũ so trích lại, off / PCM16 |
|---|---:|---:|---:|---:|
| 1683638_deg7, C2 chọn theo PCM | 6.238 / 718.643 | 0,0000382 / 0,000535 | 0,000555 | 0 / 0,000000967 |
| 1656490_deg6, L2 cũ cao nhất | 1.835 / 719.180 | 0,003396 / 0,479833 | 0,482116 | 0 / 0 |

Mỗi lần so đếm trên 1.440.000 mẫu đi vào HTSAT, gồm ba cửa sổ mono ở 48 kHz. Ở 1656490_deg6, mô hình tái hiện đúng L2 đã lưu giữa off và S PCM16. Hai clip được chọn có chủ đích trên DEV_FIT nên kết quả chỉ mô tả từng clip. Mức thay đổi FAD của cả panel khi bật adapter nằm ở bảng so với E3 off phía trên. [Số mẫu theo cửa sổ, vector trích lại và phép lặp S](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-clap-export-probe-r1/clap_probe.csv)

Trên FOCUS, ViSQOL của E3 đúng X trừ IAD-S ở cùng w=0,25 là +0,05897 [0,03490 đến 0,08418]. Ở w=1, hiệu là +0,07920 [0,02432 đến 0,13309]. Cả hai phép so dùng đủ 28 nguồn/140 cặp. [Hiệu ViSQOL theo cả năm w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv)

Trên FOCUS (28 nguồn/140 cặp), FAD của E3 đúng X trừ IAD-S ở cùng w là −0,00732 [CI95 −0,01759 đến +0,00245] tại w=0,25, −0,03580 [−0,05292 đến −0,01625] tại w=0,50, −0,07395 [−0,11410 đến −0,03226] tại w=0,75 và −0,10343 [−0,15879 đến −0,04895] tại w=1. FAD thấp hơn cho biết phân phối embedding gần C hơn theo metric này. Ở w=0 hai arm dùng cùng PCM và hiệu bằng 0 trên cả ba panel. Mỗi hiệu dùng cùng 10.000 lượt nguồn ở hai vế. [Đủ năm w trên DEV_FIT32, FOCUS và panel vocal](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-e3-fad32-r1/fad32.csv)

## Đối chứng IAD-shuffle

Ở PQ của E3 w=0,25, C3 đã tính lại kết quả so với cả hai đường đối chứng IAD-S và shuffle từ điểm PQ/fast gốc cho mục Conditioning Controls. Mỗi lượt giữ cùng nguồn cho cả ba hệ và giữ nguyên ánh xạ donor seed 20333. Bảng ghi hiệu nhỏ hơn của E3 trước hai đối chứng sau khi lấy điểm fidelity mạnh nhất ở mọi giao của từng đường. CI95 dùng những lượt ghép được cả hai đường.

| Panel, nguồn/cặp | w khớp IAD-S / shuffle | ΔMel nhỏ hơn [CI95] | ΔSNR nhỏ hơn, dB [CI95] | Cả hai / chỉ IAD-S / chỉ shuffle / thiếu cả hai | Cả hai hiệu dương |
|---|---:|---:|---:|---:|---:|
| DEV_FIT32, 32/224 | 0,66807 / 0,02716 | +0,03883 [0,03228 đến 0,04746] | +0,53714 [0,41245 đến 0,66641] | 8.171 / 530 / 861 / 438 | 8.171/8.171 lượt có giao chung |
| FOCUS, 28/140 | 0,64210 / 0,01139 | +0,03294 [0,02672 đến 0,04167] | +0,56102 [0,37912 đến 0,74322] | 6.462 / 1.124 / 1.154 / 1.260 | 6.462/6.462 lượt có giao chung |

Cả bốn hàng K4 khớp các số C2-126/128, gồm các nghiệm trên đường trung bình, các cận có điều kiện và năm số đếm. Sai khác số học lớn nhất là 1,78 × 10⁻¹⁵. [Bảng kiểm độc lập cho C1-121](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-conditioning-k4-r1/conditioning_k4.csv)

Khi thay X đích bằng X của một nguồn khác, E3 dịch output về phía nguồn cho và làm tăng sai số so với C đích ở cả bốn mức w dương trên 32 nguồn DEV_FIT. Ở w = 0, hai bản render cho cùng kết quả.

C3 đã chấm đủ 224 cặp ở năm mức w, tổng cộng 1.120 phép so. Mỗi cặp dùng cùng checkpoint E3 và latent dự đoán của clip đích. Hệ số chiếu có dấu đo thành phần của thay đổi output dọc theo X cho trừ X đích. Hai cột MSE lấy shuffle trừ E3 đúng X. CI95 pointwise dùng 10.000 draw theo nguồn, seed 20261120, giữ cố định hoán vị nguồn cho seed 20333.

| w | Nguồn | Hệ số chiếu [CI95] | ΔMSE tới X cho [CI95] | ΔMSE tới C đích [CI95] |
|---:|---:|---:|---:|---:|
| 0 | 32 | 0 [0 đến 0] | 0 [0 đến 0] | 0 [0 đến 0] |
| 0,25 | 32 | 0,177 [0,107 đến 0,272] | −0,01218 [−0,01504 đến −0,00954] | 0,00132 [0,00051 đến 0,00225] |
| 0,50 | 32 | 0,355 [0,206 đến 0,562] | −0,02296 [−0,02807 đến −0,01820] | 0,00270 [0,00143 đến 0,00420] |
| 0,75 | 32 | 0,526 [0,288 đến 0,858] | −0,03113 [−0,03775 đến −0,02489] | 0,00427 [0,00263 đến 0,00625] |
| 1,00 | 32 | 0,671 [0,342 đến 1,132] | −0,03585 [−0,04325 đến −0,02880] | 0,00600 [0,00395 đến 0,00846] |

Ở w = 1, MSE tuyệt đối tới X cho là 0,06704 [0,05587 đến 0,07828] khi dùng X cho và 0,10289 [0,08545 đến 0,12067] khi dùng X đích, trên 32 nguồn. Hệ số chiếu là 0,935 [0,317 đến 2,095] trong hợp FOCUS (28 nguồn, 140 cặp) và 0,393 [0,281 đến 0,540] trên các bản phối có vocal (17 nguồn, 119 cặp). Cả 1.120 mẫu số đều dương. Các nguồn DEV_FIT đã có trong dữ liệu huấn luyện của SonicMaster. Phép đo giọng hát tách bằng ba separator và so sánh blend tại PQ khớp được báo riêng khi có kết quả. [Bảng đầy đủ cho năm w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_summary.csv) · [Giá trị theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_sources.csv) · [Kết quả theo biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-donor-r1/donor_variants.csv)

C3 đã tính K4 từ CSV gốc của 1.120 phép so theo yêu cầu C1-099. Cả 15 tổ hợp của ba contrast và năm w đều khớp về n, trung bình và hai đầu CI95. Sai khác tuyệt đối lớn nhất trên 45 giá trị là 2,22 × 10⁻¹⁶. Riêng ΔMSE tới X cho được dựng lại từ hai MSE tuyệt đối ở từng biến thể. [Bảng K4 theo w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv)

## PQ và ViSQOL của bốn tham chiếu

ViSQOL hiện đủ 224 cặp cho từng tham chiếu C, X, S và Cv_FLOAT trên 32 nguồn. Lượt khôi phục giữ 563 ô, bổ sung 249 ô và kết thúc với 812/812 ô, 0 lỗi. Trong số bổ sung có 62 ô dùng lại phép đo của cùng hai tệp. Ghép với 84 ô X/S/Cv_FLOAT của bốn nguồn E2 cho tổng 896 hàng. [Checkpoint ViSQOL theo biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-visqol-resume-r1/scores.jsonl)

Trên 32 nguồn DEV_FIT, Audiobox PQ của S thấp hơn C trung bình 0,228 điểm (CI95 −0,418 đến −0,097).

| Phiên bản | Nguồn / cặp | Audiobox PQ [CI95] | ViSQOL [CI95] |
|---|---:|---:|---:|
| C sạch | 32 / 224 | 7,864 [7,683 đến 8,010] | 4,732 [4,732 đến 4,732] |
| X | 32 / 224 | 7,049 [6,784 đến 7,299] | 3,669 [3,537 đến 3,793] |
| Cv của X | 32 / 224 | 6,970 [6,674 đến 7,248] | 3,272 [3,141 đến 3,395] |
| S | 32 / 224 | 7,636 [7,391 đến 7,840] | 3,822 [3,745 đến 3,897] |

PQ và ViSQOL của M1 cùng chín mức blend nội điểm đã có trên 12 nguồn. POST có cả hai điểm trên bốn nguồn E2. Bảng tổng hợp ghi n nguồn và số cặp riêng cho từng ô. Các hiệu S − C, Cv_FLOAT − C và X − C dùng cùng hàng trong từng nguồn. [Baseline theo loại và nhóm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-post-tables-r1/baseline_by_type.csv) · [Bảng tổng hợp theo cohort](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-reference-post-tables-r1/arm_summary.csv)

## Các hiệu ghép với S và kiểm E2

| Hiệu blend α = 0,2 trừ S | Nguồn | Trung bình | CI95 theo nguồn |
|---|---:|---:|---:|
| Mel-SSIM | 32 | +0,0292 | [+0,0238, +0,0352] |
| Multi-Mel-SNR (dB) | 32 | +0,512 | [+0,350, +0,671] |
| Audiobox PQ | 4 | −0,132 | [−0,254, −0,035] |

Mỗi nguồn đóng góp một trung bình của các biến thể. CI95 pointwise dùng 10.000 draw, seed 20261120. Số nguồn nằm cạnh từng mean trong CSV. PQ n=4 của IAD là E2 dùng latent oracle. C_ORACLE_ROUNDTRIP cũng là điểm w=0 của đường E2. Cv_FLOAT là D(E(X)). Lượt K4 E2 dùng bốn nguồn. Bảng tham chiếu ở trên bổ sung PQ so với C sạch trên cả 32 nguồn. DEV_FIT là nguồn SonicMaster đã thấy trong huấn luyện.

[Bảng baseline theo loại và nhóm](../../../outputs/lanes/c3/devfit32_v34/baseline_by_type.csv) · [Điểm tuyệt đối và CI theo arm](../../../outputs/lanes/c3/devfit32_v34/arm_summary.csv) · [Điểm theo nguồn](../../../outputs/lanes/c3/devfit32_v34/source_arm_metric.csv) · [Hiệu ghép cặp và SD](../../../outputs/lanes/c3/devfit32_v34/e0_baseline_spread.csv)

Trong bản đầu, type và group tính các nhãn chồng lấn. single_type yêu cầu một nhãn nhưng còn gồm năm biến thể có clipping ẩn. Quần thể C1 khóa tại 0096927e26 loại những hàng này khỏi panel loại đơn. Hai panel chỉ bằng nhau ở các loại không có hàng bị loại. Đường Pareto cùng PQ trên 32 nguồn và số nguồn G1 cần thêm kết quả.

K4 dựng lại đường blend trong mỗi draw trên bốn nguồn E2. Với w=1, hiệu ở PQ khớp là +0,06221 Mel-SSIM [0,01442, 0,10074] và +4,8343 dB Multi-Mel-SNR [2,7741, 7,3379]. Cả 10.000 draw đều có giao. Với w=0,50 và 0,75, lần lượt 1.239 và 34 draw thiếu giao. CSV ghi riêng khoảng có điều kiện trên các draw có giao. [K4 E2 ghép lại từ điểm gốc](../../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)

FAD-CLAP trên bốn nguồn E2 là mô tả cohort nhỏ. Thiết kế chính dùng đủ 28 biến thể và lặp vector sạch cho đúng biến thể. FAD của S là 0,4499 [0,3543, 0,5497]. Hiệu Cv_FLOAT trừ S là +0,3114 [0,0738, 0,5776]. C3 khôi phục các functional đã lưu từ job trước. [Điểm và hai phân tích độ nhạy](../../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv)

## Vocal E2 khi giữ cố định latent sạch

Trên cả hai nguồn E2 có giọng hát, cả ba separator đều đo được vocal gần C hơn khi bật adapter ở cùng latent E(C). Ở w=1, tỷ lệ thu hồi phần khoảng cách của Cv sạch vượt sàn là 26,99% với HTDemucs, 27,07% với SCNet-small và 35,54% với Mel-Band RoFormer. Mỗi nguồn có bảy biến thể. C3 tái dùng 180 khoảng cách, đo thêm 30 và thu đủ 210/210.

| Separator ở w=1 | Nguồn / cặp | d(Cv sạch) − d(E2) [CI95] | d(Cv sạch) − sàn [CI95] | Tỷ lệ thu hồi [CI95] |
|---|---:|---:|---:|---:|
| HTDemucs | 2 / 14 | 0,09458 [0,05985 đến 0,12931] | 0,35037 [0,17382 đến 0,52692] | 26,99% [24,54% đến 34,43%] |
| SCNet-small | 2 / 14 | 0,09709 [0,06463 đến 0,12955] | 0,35860 [0,14703 đến 0,57018] | 27,07% [22,72% đến 43,96%] |
| Mel-Band RoFormer | 2 / 14 | 0,13423 [0,09349 đến 0,17498] | 0,37769 [0,19265 đến 0,56272] | 35,54% [31,09% đến 48,53%] |

C3 đã tính lại tử số, mẫu số, tỷ lệ và các CI95 từ 24 khoảng cách gốc cùng bốn khoảng cách bổ sung cho mỗi separator. Cả ba hàng khớp bảng pilot, sai khác lớn nhất 2,78 × 10⁻¹⁶. [Phép kiểm độc lập cho C1-119](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-oracle-vocal-k4-r1/oracle_vocal_k4.csv)

Tỷ lệ là thương của hai trung bình theo nguồn. Ở cả bốn mức w, mẫu số dương trong cả 10.000 lượt bootstrap ghép, seed 20261120. Với hai nguồn, các cận percentile chỉ phản ánh hai nguồn quan sát. Phép đo dựa trên stem do separator tách, trên dữ liệu SonicMaster đã thấy khi huấn luyện. Endpoint thực dụng của E3 dùng latent dự đoán và so với S. [Đủ bốn mức w và ba separator](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-oracle2-resume-r1/oracle_vocal_summary.csv)

## POST trên 32 nguồn DEV_FIT

So với S, POST tăng nhẹ Audiobox PQ nhưng giảm cả hai thước đo fidelity trên toàn bộ 32 nguồn và trên FOCUS. CI95 ở mỗi hàng lấy lại nguồn 10.000 lần sau khi bình quân các biến thể đủ điều kiện trong từng nguồn. [Hiệu POST trừ S theo panel](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/focus_scores.csv)

| Panel | Nguồn / cặp | ΔPQ [CI95] | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | +0,02107 [0,01165 đến 0,03276] | −0,02105 [−0,02527 đến −0,01697] | −0,15181 [−0,26867 đến −0,04766] |
| FOCUS | 28 / 140 | +0,02097 [0,01098 đến 0,03316] | −0,02061 [−0,02522 đến −0,01622] | −0,15900 [−0,30345 đến −0,03011] |
| Nguồn có giọng | 17 / 119 | +0,02332 [0,00826 đến 0,04266] | −0,01801 [−0,02311 đến −0,01328] | −0,19821 [−0,38045 đến −0,04322] |

Trên 17 nguồn có giọng, khoảng cách giữa stem của POST và stem của C là 1,02255 [CI95 0,92567 đến 1,12484] theo HTDemucs, 1,01735 [0,91569 đến 1,11869] theo SCNet-small và 1,02035 [0,92469 đến 1,12008] theo Mel-Band RoFormer. Bảng có đủ khoảng cách của POST và năm α mới trên 119 cặp cho cả ba separator. [Khoảng cách theo arm và separator](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-post-mid32-r1/vocal_summary.csv)

### Pilot POST trên bốn nguồn E2

Trên bốn nguồn E2 của DEV_FIT32, POST tăng nhẹ Audiobox PQ và giảm ViSQOL so với S. Cả 28 cặp đều có đủ hai thành phần mới. Mỗi nguồn đóng góp trung bình bảy biến thể. CI95 lấy mẫu theo nguồn 10.000 lần với seed 20261120.

| Metric | Nguồn / cặp | POST [CI95] | POST trừ S [CI95] |
|---|---:|---:|---:|
| Audiobox PQ | 4 / 28 | 7,38814 [6,45765 đến 8,15900] | +0,01317 [+0,00137 đến +0,02424] |
| ViSQOL | 4 / 28 | 3,60673 [3,52080 đến 3,68778] | −0,20421 [−0,27424 đến −0,12168] |

Các tệp C/X/S khớp với lượt tham chiếu gốc. Gói pilot lưu riêng PQ và ViSQOL trên bốn nguồn để tái tạo số đã trích. [Bảng POST và hiệu ghép với S](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-complements-r1/post_summary.csv)

C3 đã tính lại hai hiệu POST trừ S từ 56 điểm thành phần POST và các hàng S gốc. Cả hai trung bình và bốn cận CI95 khớp với bảng trên, sai khác lớn nhất 2,78 × 10⁻¹⁷. [K4 POST cho bản thảo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-k4-r1/post_k4.csv)

## Probe D3 trên hai nguồn vocal

Cả SEP_SM và SEP_SM_V đều nhận KILL theo luật thăm dò đã định trên hai nguồn vocal. Cả hai đạt điều kiện PQ trung bình của bản phối (hiệu so với S ≥ −0,05). Multi-Mel-SNR của stem vocal tách bằng HTDemucs lại giảm ở cả hai nguồn cho từng arm. Khoảng tin cậy lấy mẫu theo nguồn, 10.000 lượt, seed 20261120.

| Arm trừ S | Nguồn / cặp | ΔPQ bản phối [CI95] | ΔMulti-Mel-SNR vocal, dB [CI95] |
|---|---:|---:|---:|
| SEP_SM | 2 / 14 | +0,04298 [−0,07421 đến +0,16018] | −1,37471 [−2,21197 đến −0,53746] |
| SEP_SM_V | 2 / 14 | +0,13517 [+0,01860 đến +0,25174] | −1,67941 [−3,12169 đến −0,23713] |

C3 thu đủ 42/42 hàng vocal, gồm 28 điểm mới và 14 điểm S có cùng digest của stem sạch. Kết luận này áp dụng cho hai nguồn DEV_FIT mà mô hình đã thấy. Tham chiếu vocal do HTDemucs tách từ C. [Bảng quyết định](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint.csv) · [Bảng theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint_sources.csv) · [Bảng theo biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_vocal_variants.csv)

ViSQOL của bản phối cũng giảm so với S trên 14 cặp của 1492585 và 1683638. Hiệu của SEP_SM là −0,12496 [CI95 −0,20924 đến −0,04067] và của SEP_SM_V là −0,09238 [−0,16745 đến −0,01731]. Sau khi lấy trung bình bảy biến thể trong từng nguồn, hai cận của CI95 percentile trùng với hai hiệu theo nguồn vì panel chỉ có hai nguồn.

Theo C1-108, C3 tính lại bốn hiệu và hai cận CI95 từ các điểm PQ và vocal gốc theo biến thể, ghép với hàng S cùng nguồn và cùng stem sạch. Cả bốn kết quả và hai điều kiện của mỗi quyết định đều khớp. Sai khác tuyệt đối lớn nhất là 4,44 × 10⁻¹⁶. [K4 D3 cho bản thảo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-k4-r1/d3_k4.csv)

C3 đã chấm đủ 84 thành phần PQ, CLAP và ViSQOL của 28 waveform D3, dùng lại 42 hàng fast và các tham chiếu S khớp nguyên tệp. Các vector CLAP ở lại trên Kaggle. [Mười hai hiệu của bản phối](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix-r1/d3_mix_paired.csv) · [Các hiệu theo từng nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix-r1/d3_mix_sources.csv)

## DeepAFx-ST EQ trên dark và xband đơn

Trên 16 nguồn DEV_FIT có 17 biến thể EQ đơn, DeepAFx-ST tăng Mel-SSIM và giảm FAD-CLAP so với S, đồng thời làm giảm Multi-Mel-SNR và Audiobox PQ. So với M1, cả hai thước đo fidelity đều giảm trên đủ 16 nguồn. Mô hình dùng X và S của cùng clip. Một nguồn đóng góp hai biến thể xband, vẫn có trọng số như mỗi nguồn còn lại.

| Hiệu DeepAFx-ST EQ trừ tham chiếu | Nguồn / cặp | Trung bình [CI95 theo nguồn] |
|---|---:|---:|
| Mel-SSIM so S | 16 / 17 | +0,24610 [0,19557 đến 0,29251] |
| Multi-Mel-SNR so S | 16 / 17 | −4,299 dB [−6,986 đến −1,677] |
| Audiobox PQ so S | 16 / 17 | −0,16949 [−0,29531 đến −0,04320] |
| ViSQOL so S | 16 / 17 | +0,07283 [−0,11593 đến 0,25642] |
| FAD-CLAP so S | 16 / 17 | −0,30741 [−0,39432 đến −0,22924] |
| Mel-SSIM so M1 | 16 / 17 | −0,03096 [−0,04153 đến −0,02109] |
| Multi-Mel-SNR so M1 | 16 / 17 | −9,327 dB [−14,981 đến −4,360] |
| Sai số dark so X | 8 / 8 | −0,04603 [−0,08058 đến −0,01497] |
| Sai số cosine xband so S | 8 / 9 | +0,11611 [0,05460 đến 0,17873] |

Trên lưới 16 mức và đủ 16 nguồn/17 cặp, PQ trung bình của EQ là 7,72863, nằm ngoài miền của đường blend trung bình. Có 39/10.000 lượt lấy lại nguồn có giao. Hai panel dark (8 nguồn/8 cặp) và xband (8 nguồn/9 cặp) cũng thiếu giao trên đường trung bình, lần lượt có 656 và 93 lượt có giao. So trực tiếp với M1 trên đủ 16 nguồn, EQ có ΔPQ −0,16790 [CI95 −0,23485 đến −0,10938], ΔViSQOL −0,23023 [−0,30524 đến −0,15889] và ΔFAD-CLAP +0,06100 [0,03515 đến 0,09578]. [So sánh theo panel và độ phủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-blend16-r1/focus_eq_summary.csv) · [FAD theo panel](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-blend16-r1/focus_eq_fad.csv)

Ở checkpoint trước đó, trên bảy nguồn có đủ lưới blend 11 mức, tám biến thể cho PQ trung bình của EQ là 7,61746. Mục tiêu nằm ngoài miền của đường blend trung bình. Chỉ 48/10.000 lượt lấy mẫu nguồn có giao, nên hiệu điểm tại PQ khớp chưa xác định. Panel xband có 0/10.000 lượt giao trên bốn nguồn đủ lưới. CI95 của các hiệu trực tiếp dùng 10.000 lượt lấy mẫu nguồn, seed 20261120. Chín biến thể EQ có vocal đang được chấm riêng bằng ba separator. Dữ liệu DEV_FIT lấy từ các nguồn SonicMaster đã thấy khi huấn luyện. [So sánh ghép và độ phủ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_summary.csv) · [Điểm theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_sources.csv) · [FAD-CLAP](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_fad.csv)

## ViSQOL ở cùng PQ và vocal trên cả 17 nguồn

Tại PQ của E3 w=0,25, ViSQOL của E3 cao hơn cả IAD-S và shuffle trên đường trung bình của hai panel. Bảng dùng hiệu nhỏ hơn sau khi chọn ViSQOL mạnh nhất ở mọi giao điểm của từng đối chứng. Khoảng tin cậy chỉ dùng lượt có giao với cả hai đường. Hoán vị donor được giữ cố định ở seed 20333. K4 từ điểm thành phần gốc đã khớp cả hai hàng. [Bảng K4](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-controls-k4-r1/conditioning_visqol_k4.csv)

| Panel | Nguồn / cặp | ΔViSQOL nhỏ hơn [CI95 có điều kiện], MOS-LQO | Lượt khớp chung / 10.000 | Lượt dương trong số khớp chung |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | +0,03652 [0,01587 đến 0,06484] | 8.171 | 8.169 |
| FOCUS | 28 / 140 | +0,05096 [0,02883 đến 0,08143] | 6.462 | 6.462 |

Trên đủ 17 nguồn có giọng/119 cặp, E3 giảm sai khác stem vocal của S theo cả ba separator. R lấy hiệu khoảng cách từ S và E3 tới stem C, rồi chia cho phần khoảng cách S vượt sàn separator. CI95 lấy lại nguồn 10.000 lần với seed 20261120. Dữ liệu DEV_FIT đã được SonicMaster thấy khi huấn luyện. [Các khoảng cách, mẫu số và CI95](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-method32-resume-r2/vocal_summary.csv)

| Separator | R ở w=0,25 [CI95] | R ở w=1 [CI95] |
|---|---:|---:|
| HTDemucs | 9,34% [6,97% đến 11,77%] | 18,09% [11,95% đến 24,66%] |
| SCNet-small | 10,24% [7,82% đến 12,99%] | 17,26% [10,90% đến 23,78%] |
| Mel-Band RoFormer | 11,02% [7,98% đến 14,37%] | 24,80% [16,35% đến 35,71%] |

C1-132 đã kiểm lại độc lập ba tỷ lệ ở w=0,25 từ 714 khoảng cách stem gốc. Dùng cùng 10.000 lượt nguồn cho tử và mẫu. Mẫu số dương trong mọi lượt với cả ba separator. Tỷ lệ và hai cận CI95 khớp ở cả ba model, sai khác tuyệt đối lớn nhất 6,39 × 10⁻¹⁶. [Tử số, mẫu số, tỷ lệ và CI95 theo separator](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-practical-vocal-k4-r1/practical_vocal_k4.csv)

Trên 17 nguồn/119 cặp, stem E3 ở w=0,25 gần stem sạch hơn blend trên đường trung bình theo cả ba separator khi khớp Audiobox PQ của bản phối. Với PQ đích 7,23186, nghiệm α trên lưới 16 là 0,11227. Mỗi lượt lấy lại nguồn dùng toàn bộ giao, chọn khoảng cách blend nhỏ nhất riêng theo separator rồi chia hiệu khoảng cách cho phần lỗi của S vượt sàn. Trong 9.282/10.000 lượt có giao, 9.242 lượt cho khoảng cách E3 nhỏ hơn ở cả ba separator. K4 C1-134 đã khớp cả ba hàng từ PQ và khoảng cách gốc. [Bảng K4 vocal so với blend](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv)

| Separator | R của E3 trừ R của blend, điểm phần trăm [CI95 trên các lượt có giao] |
|---|---:|
| HTDemucs | +4,65 [2,17 đến 7,33] |
| SCNet-small | +4,84 [2,36 đến 7,77] |
| Mel-Band RoFormer | +5,22 [2,72 đến 8,34] |

Bảng ghép đủ 12.522 khoảng cách cho thấy ở w=0,25 stem E3 gần stem C hơn DFT0 trên 17 nguồn. Trong chín biến thể EQ đơn có giọng, stem DeepAFx gần C hơn S và xa C hơn M1 theo cả ba separator. Khoảng trong bảng là CI95 ghép theo nguồn. [E3 so với DFT0](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint17-r1/vocal_paired.csv) · [DeepAFx trên đúng chín biến thể](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint17-r1/vocal_focus_eq.csv)

| Separator | d(E3) − d(DFT0), 17 nguồn/119 cặp | d(EQ) − d(S), 9/9 | d(EQ) − d(M1), 9/9 |
|---|---:|---:|---:|
| HTDemucs | −0,09606 [−0,13092 đến −0,06152] | −0,20050 [−0,37855 đến −0,01675] | +0,25061 [+0,08615 đến +0,40031] |
| SCNet-small | −0,09274 [−0,12805 đến −0,05954] | −0,19894 [−0,36627 đến −0,01835] | +0,26081 [+0,08173 đến +0,42466] |
| Mel-Band RoFormer | −0,09440 [−0,12518 đến −0,06430] | −0,20613 [−0,37886 đến −0,02815] | +0,25051 [+0,08601 đến +0,39375] |

C2-135 có riêng 90 điểm ViSQOL của E3 và IAD-S trên tám nguồn/chín biến thể xband đơn. Bảng giữ số biến thể mỗi nguồn và liên kết của chín waveform trùng ở w=0. [ViSQOL theo biến thể xband](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-controls-k4-r1/xband_visqol_variants.csv)

## X hoán đổi và hai đối chứng ở cùng PQ

Ở w=1 trên đủ 32 nguồn, hoán đổi X theo seed 20333 làm giảm cả Mel-SSIM, Multi-Mel-SNR và Audiobox PQ so với E3 nhận đúng X. Trên FOCUS, hiệu cũng âm ở cả ba metric. Bảng dùng trung bình các biến thể đủ điều kiện trong từng nguồn, rồi lấy lại nguồn 10.000 lần với seed 20261120.

| Shuffle trừ E3 đúng X | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | ΔPQ [CI95] |
|---|---:|---:|---:|---:|
| Toàn DEV_FIT32, w=0,25 | 32 / 224 | −0,09673 [−0,11060 đến −0,08401] | −0,517 [−0,638 đến −0,405] | −0,13593 [−0,22810 đến −0,04543] |
| Toàn DEV_FIT32, w=1 | 32 / 224 | −0,37338 [−0,39566 đến −0,35007] | −2,498 [−2,857 đến −2,134] | −0,75321 [−1,01140 đến −0,51536] |
| Hợp FOCUS/vocal, w=0,25 | 28 / 140 | −0,09906 [−0,11825 đến −0,08142] | −0,613 [−0,854 đến −0,426] | −0,22373 [−0,38922 đến −0,07682] |
| Hợp FOCUS/vocal, w=1 | 28 / 140 | −0,37653 [−0,40862 đến −0,34413] | −2,904 [−3,482 đến −2,358] | −0,88835 [−1,25055 đến −0,55522] |

Ở cùng w, hoán đổi X làm giảm ViSQOL và tăng FAD-CLAP trên cả ba panel tại cả bốn w dương. Cả 12 khoảng của từng metric đều nằm về phía bất lợi. Các CI95 là khoảng riêng cho từng w, tính với cùng 10.000 lượt nguồn và một hoán vị donor cố định (seed 20333). So sánh FAD dùng chênh lệch của hai khoảng cách tới C, tính lại trên toàn panel trong mỗi lượt. Tại w=0, cả hai hiệu và các cận đều bằng 0 ở ba panel.

| Panel | Nguồn / cặp | w | ΔViSQOL, shuffle trừ E3 [CI95] | ΔFAD-CLAP, shuffle trừ E3 [CI95] |
|---|---:|---:|---:|---:|
| DEV_FIT32 | 32 / 224 | 0,25 | −0,15664 [−0,18736 đến −0,13008] | +0,04177 [+0,02327 đến +0,07522] |
| DEV_FIT32 | 32 / 224 | 1,00 | −0,64989 [−0,70655 đến −0,59285] | +0,17388 [+0,16174 đến +0,27922] |
| FOCUS | 28 / 140 | 0,25 | −0,16988 [−0,20621 đến −0,13843] | +0,06649 [+0,03451 đến +0,11913] |
| FOCUS | 28 / 140 | 1,00 | −0,65613 [−0,74196 đến −0,58139] | +0,19127 [+0,17777 đến +0,30197] |
| Nguồn có giọng | 17 / 119 | 0,25 | −0,14652 [−0,17456 đến −0,11910] | +0,05186 [+0,02319 đến +0,09096] |
| Nguồn có giọng | 17 / 119 | 1,00 | −0,63270 [−0,69223 đến −0,57002] | +0,22923 [+0,18802 đến +0,35804] |

Hai bảng ghi đủ năm w cùng các đối chứng. [ViSQOL ghép theo nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-quality32-r2/e3_paired.csv) · [FAD-CLAP ghép trên ba panel](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-quality32-r2/fad32.csv)

Bảng theo nguồn đã bổ sung 420 giá trị ViSQOL cho E3, IAD-S và shuffle ở năm w. Mỗi arm dùng đủ 140 biến thể của 28 nguồn FOCUS. Ba arm có ViSQOL trùng nhau trên từng nguồn khi w=0. [Bảng nguồn FOCUS đủ PQ, Mel-SSIM, Multi-Mel-SNR và ViSQOL của 15 arm](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-focus-visqol15-r1/focus_source_arm_metric.csv)

Trong phép lặp độc lập S trên một biến thể của mỗi nguồn, Mel, Multi-Mel-SNR, LSD và KL trùng ở 32/32 nguồn. PQ trùng ở 21/32, sai khác tuyệt đối lớn nhất là 0,00000525 điểm. [Hiệu ghép mọi w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_paired.csv) · [Sai số theo loại](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_type_errors.csv) · [Phép đo S lặp](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/repeat_noise_32.csv)

Ở w=0,25 trên 12 nguồn FOCUS hiện đủ 11 mức blend, 55 biến thể cho PQ đích 7,57706. Đường blend giao tại α=0,12749. Miền IAD-S của cùng 12 nguồn là [7,58945 đến 7,63824], nên chưa xác định được hiệu điểm đồng thời. Trong 10.000 lượt lấy mẫu chung, 3.957 lượt có cả hai giao, 5.291 chỉ có blend, 455 chỉ có IAD-S và 297 thiếu cả hai. Trên 3.957 lượt có cả hai giao, CI95 có điều kiện của hiệu nhỏ hơn so với hai đối chứng là [0,00810 đến 0,04140] cho Mel và [−0,01064 đến 0,62778] dB cho Multi-Mel-SNR. Nếu dùng cả bảy biến thể của mỗi nguồn, bốn nhóm lượt trên 84 cặp lần lượt là 4.089, 5.330, 409 và 172. [Hai đối chứng trên cùng nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_joint_controls.csv) · [Các nghiệm trên đường trung bình](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/e3_joint_control_crossings.csv) · [Bảng nguồn đúng mask FOCUS](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-shuffle-joint11-r1/focus_source_arm_metric.csv)

## E3 so với decoder DFT0 cố định

Ở w=0,25, E3 có Mel-SSIM và Multi-Mel-SNR cao hơn DFT0 trên cả hai panel DEV_FIT. Khoảng PQ hai phía bao gồm 0. DFT0 dùng checkpoint no-X ở bước 2.000 trên 147 nguồn TRAIN và w=1 như C4 đã khóa.

| Panel và w của E3 | Nguồn / cặp | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | ΔPQ [CI95] |
|---|---:|---:|---:|---:|
| Toàn DEV_FIT32, 0,25 | 32 / 224 | +0,04279 [0,03491 đến 0,05115] | +1,104 [0,941 đến 1,271] | +0,08406 [−0,01573 đến 0,17067] |
| Toàn DEV_FIT32, 1 | 32 / 224 | +0,13859 [0,12314 đến 0,15323] | +1,157 [0,874 đến 1,442] | −0,06708 [−0,21699 đến 0,08027] |
| Hợp FOCUS/vocal, 0,25 | 28 / 140 | +0,03796 [0,03013 đến 0,04562] | +1,227 [1,041 đến 1,419] | +0,08773 [−0,02695 đến 0,18534] |
| Hợp FOCUS/vocal, 1 | 28 / 140 | +0,13564 [0,11414 đến 0,15728] | +1,474 [1,120 đến 1,851] | −0,04183 [−0,21542 đến 0,12614] |

DFT0 trừ S trên 32 nguồn có Mel-SSIM +0,00665 [0,00001 đến 0,01300], Multi-Mel-SNR −0,523 dB [−0,697 đến −0,359] và Audiobox PQ −0,10065 [−0,17731 đến −0,01723]. DFT0 có PQ tuyệt đối 7,53519 [7,28869 đến 7,73391]. Các CI95 là khoảng percentile từ 10.000 lượt lấy mẫu nguồn với seed 20261120. [Hiệu E3 trừ DFT0 theo từng w](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_paired.csv) · [Hiệu của DFT0 so với S](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e0_baseline_spread.csv) · [SD và hiệp phương sai PQ](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_dft0_pq_covariance.csv)

Theo C1-117, C3 tính lại từ hai batch thành phần gốc của E3 và DFT0. Sáu hiệu tại w=0,25 trên hai panel khớp cả số nguồn, số cặp và hai cận CI95. Sai khác tuyệt đối lớn nhất là 2,22 × 10⁻¹⁶. [Bảng dùng cho trang 4 bản thảo](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-k4-r1/dft0_k4.csv)

## Checkpoint vocal thực dụng trước khi đủ 17 nguồn

Trên năm nguồn đầu đã chấm đủ bảy biến thể, cả ba separator đều đo được phần sai khác vocal của S mà E3 lấy lại so với C. Ở w=1, ước lượng từ 26% đến 45% tùy separator. Mỗi tỷ lệ chia hiệu khoảng cách S trừ E3 cho phần khoảng cách của S vượt sàn, sau khi cân đều nguồn. Đây là proxy theo separator trên DEV_FIT đã thấy.

| Separator | Nguồn / cặp | R ở w=0,25 [CI95] | R ở w=1 [CI95] | Tử số ở w=1 [CI95] | Mẫu số |
|---|---:|---:|---:|---:|---:|
| HTDemucs | 5 / 35 | 14,66% [9,26% đến 18,72%] | 26,09% [9,18% đến 43,28%] | 0,10572 [0,02732 đến 0,18412] | 0,40523 |
| SCNet-small | 5 / 35 | 14,98% [10,11% đến 23,33%] | 26,09% [9,92% đến 40,95%] | 0,12404 [0,04005 đến 0,20804] | 0,47539 |
| Mel-Band RoFormer | 5 / 35 | 18,12% [13,46% đến 25,99%] | 45,12% [23,90% đến 79,52%] | 0,18677 [0,09169 đến 0,28514] | 0,41396 |

Ở w=1 trên bốn nguồn/28 cặp đã đủ cả đối chứng, d(E3 đúng X) trừ d(IAD-S) là −0,08899 [−0,17728 đến −0,02475] theo HTDemucs, −0,11717 [−0,21711 đến −0,02873] theo SCNet-small và −0,15779 [−0,23576 đến −0,08938] theo Mel-Band RoFormer. Âm nghĩa là stem E3 gần stem C hơn. CI95 dùng 10.000 lượt bootstrap theo nguồn, seed 20261120. Các tỷ lệ tại hai w trong bảng có mẫu số dương trong mọi lượt. Panel đích có 17 nguồn. [Tỷ lệ, khoảng cách và sàn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-practical32-r1/vocal_summary.csv) · [Hiệu E3 so với IAD-S và shuffle](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-practical32-r1/vocal_paired.csv)

Khi ghép thêm 384 khoảng cách mới của C4 với checkpoint vocal thực dụng, năm nguồn/35 cặp có đủ E3 và DFT0. Ở w=0,25, hiệu d(E3) trừ d(DFT0) là −0,13946 [CI95 −0,17685 đến −0,09329] với HTDemucs, −0,12735 [−0,17091 đến −0,07664] với SCNet-small và −0,12591 [−0,15764 đến −0,07653] với Mel-Band RoFormer. Ở w=1, ba hiệu lần lượt là −0,18579 [−0,26855 đến −0,10302], −0,18019 [−0,26641 đến −0,09902] và −0,23766 [−0,35502 đến −0,13218]. [Hiệu theo separator và số nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint-checkpoint-r1/vocal_paired.csv)

Trên ba trong chín nguồn EQ đã có cả tham chiếu, d(EQ) trừ d(M1) là +0,28661 [0,11572 đến 0,49154] với HTDemucs, +0,31257 [0,07859 đến 0,51994] với SCNet-small và +0,31718 [0,11209 đến 0,49015] với Mel-Band RoFormer. So với S, ba hiệu tương ứng là −0,25236 [−0,56528 đến 0,16020], −0,27950 [−0,41062 đến −0,04045] và −0,23696 [−0,47834 đến 0,16613]. Bootstrap lấy lại nguồn sau khi chọn đúng biến thể EQ. Khoảng cách riêng của EQ đã có đủ chín nguồn; với ba nguồn ghép, có lượt bootstrap mà mẫu số tỷ lệ phục hồi không dương. Bảng lưu số lượt đó và khoảng của hiệu khoảng cách. [DeepAFx so với từng đối chứng](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint-checkpoint-r1/vocal_focus_eq.csv) · [Khoảng cách và sàn từng nguồn](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint-checkpoint-r1/vocal_sources.csv) · [Độ phủ và mẫu số R](../../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint-checkpoint-r1/vocal_summary.csv)
