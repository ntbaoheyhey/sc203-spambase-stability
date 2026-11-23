# SonicMaster VAL · Giọng của bốn phiên bản và H-C1 tại cùng PQ

Trên 115 bài vocal đã đo, cả ba bộ tách đều cho khoảng cách trung bình từ S tới Cv lớn hơn khoảng cách trung bình từ Cv tới C. Trong 72 bài có biến thể chỉ mang một lỗi FOCUS đã đo, chiều của hiệu trung bình đảo lại. Trên 275 bài FOCUS hoặc vocal, H-C1 gốc cao hơn blend tại cùng PQ bản phối về Mel-SSIM và Multi-Mel-SNR. Hai câu hỏi dùng hai mẫu ghép khác nhau.

C1-233 đã chọn SCNet-small làm bộ tách đầu vào của biến thể selector trên 24 bài riêng. Phương pháp chính dưới đây dùng đầu vào HTDemucs, checkpoint H-C1 `5868c197dcaa…`, w = 0,50. HTDemucs, SCNet-small và Mel-Band RoFormer KJ cũng được dùng như ba dụng cụ đo, mỗi bộ trên cùng các waveform. [Quyết định C1-233](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/be6151a813be0c5c879908c6deb6d12f1a72021e/docs/v35/sonic_val/selector_decision.json)

## Giọng của X, C, Cv và S

X là bản phối bị suy giảm, C là bản sạch, Cv là bản sạch đi qua bộ mã hóa và giải mã VAE, S là bản SonicMaster phục hồi từ X. Với bộ tách z, các dòng X, C, Cv, S đo khoảng cách stereo v29 tới giọng z(C) của chính bộ đó. A là d(z(Cv), z(C)), B là d(z(S), z(Cv)). S−X là hiệu hai khoảng cách tới z(C). Sàn của mỗi bộ lấy giá trị lớn nhất giữa mức hiệu chuẩn TRAIN và các khoảng cách tới hai bộ còn lại trên cùng bản sạch. Đây là các phép đo bằng bộ tách.

Các bảng ghi ước lượng và CI95 phân vị. Cân bài lấy trung bình các biến thể ghép được trong từng bài rồi cân đều bài. Cân nghệ sĩ lấy trung bình các bài có tên ghi công trong mỗi nghệ sĩ rồi cân đều các tên. CSV cũng có kết quả cân bài trên riêng tập có ghi công. Mỗi bootstrap dùng 10.000 lượt, seed 20261120, giữ các phiên bản đi cùng đơn vị được lấy mẫu.

### Cân bài trên mẫu vocal

Mẫu ghép gồm 115 bài/802 biến thể trong 211 bài/1.477 biến thể đăng ký.

| Phiên bản hoặc hiệu | HTDemucs | SCNet-small | Mel-Band RoFormer KJ |
| --- | --- | --- | --- |
| X | 1,0313 [1,0058 đến 1,0559] | 1,0273 [1,0015 đến 1,0521] | 1,0173 [0,9912 đến 1,0428] |
| C | 0 [0 đến 0] | 0 [0 đến 0] | 0 [0 đến 0] |
| Cv và A | 0,7354 [0,6906 đến 0,7818] | 0,7332 [0,6936 đến 0,7740] | 0,7470 [0,7039 đến 0,7926] |
| S | 1,0171 [0,9861 đến 1,0487] | 1,0103 [0,9828 đến 1,0378] | 1,0208 [0,9913 đến 1,0499] |
| B | 0,8565 [0,8228 đến 0,8912] | 0,8405 [0,8120 đến 0,8686] | 0,8591 [0,8264 đến 0,8930] |
| Sàn | 0,3844 [0,3297 đến 0,4453] | 0,3760 [0,3208 đến 0,4369] | 0,3803 [0,3269 đến 0,4397] |
| A−B | −0,1211 [−0,1631 đến −0,0795] | −0,1072 [−0,1447 đến −0,0689] | −0,1121 [−0,1478 đến −0,0764] |
| S−X | −0,0142 [−0,0441 đến 0,0154] | −0,0171 [−0,0447 đến 0,0112] | 0,0035 [−0,0270 đến 0,0344] |

### Cân nghệ sĩ trên mẫu vocal

Mẫu ghép gồm 113 bài/788 biến thể/111 nghệ sĩ trong nhóm có ghi công.

| Phiên bản hoặc hiệu | HTDemucs | SCNet-small | Mel-Band RoFormer KJ |
| --- | --- | --- | --- |
| X | 1,0311 [1,0065 đến 1,0560] | 1,0271 [1,0024 đến 1,0519] | 1,0172 [0,9915 đến 1,0431] |
| C | 0 [0 đến 0] | 0 [0 đến 0] | 0 [0 đến 0] |
| Cv và A | 0,7394 [0,6923 đến 0,7864] | 0,7360 [0,6950 đến 0,7774] | 0,7501 [0,7052 đến 0,7959] |
| S | 1,0197 [0,9880 đến 1,0516] | 1,0117 [0,9834 đến 1,0399] | 1,0239 [0,9936 đến 1,0534] |
| B | 0,8591 [0,8254 đến 0,8942] | 0,8421 [0,8134 đến 0,8706] | 0,8626 [0,8290 đến 0,8966] |
| Sàn | 0,3878 [0,3310 đến 0,4477] | 0,3794 [0,3218 đến 0,4400] | 0,3837 [0,3285 đến 0,4419] |
| A−B | −0,1197 [−0,1625 đến −0,0787] | −0,1061 [−0,1441 đến −0,0685] | −0,1125 [−0,1491 đến −0,0765] |
| S−X | −0,0114 [−0,0412 đến 0,0175] | −0,0154 [−0,0432 đến 0,0115] | 0,0066 [−0,0243 đến 0,0366] |

Trên toàn bộ mẫu đã đo, CI95 của S−X chứa 0 ở cả ba dụng cụ. Trên nhóm có một lỗi FOCUS, cả ba cho S xa z(C) hơn X với dark EQ và gần hơn X với nén hoặc âm lượng. CI95 của S−X với EQ đa dải chứa 0 ở cả ba bộ tách. Độ phủ còn thiếu 675 biến thể vocal, trong đó có 90 biến thể chỉ mang một lỗi FOCUS.

### Cân bài trên các lỗi đơn FOCUS

| Panel | Bài/biến thể | Hiệu | HTDemucs | SCNet-small | Mel-Band RoFormer KJ |
| --- | --- | --- | --- | --- | --- |
| Có một lỗi FOCUS | 72/98 | A−B | 0,1305 [0,0596 đến 0,1951] | 0,1486 [0,0947 đến 0,2002] | 0,1681 [0,1132 đến 0,2227] |
| Có một lỗi FOCUS | 72/98 | S−X | −0,1039 [−0,1825 đến −0,0205] | −0,1376 [−0,2015 đến −0,0709] | −0,1040 [−0,1765 đến −0,0293] |
| Dark EQ | 23/26 | A−B | 0,3864 [0,3016 đến 0,4639] | 0,3765 [0,2951 đến 0,4510] | 0,4092 [0,3362 đến 0,4845] |
| Dark EQ | 23/26 | S−X | 0,1935 [0,0544 đến 0,3523] | 0,1130 [0,0117 đến 0,2222] | 0,1712 [0,0619 đến 0,2919] |
| EQ đa dải | 25/30 | A−B | −0,0490 [−0,1209 đến 0,0173] | −0,0275 [−0,1010 đến 0,0417] | −0,0356 [−0,1085 đến 0,0316] |
| EQ đa dải | 25/30 | S−X | 0,0059 [−0,0735 đến 0,0809] | 0,0102 [−0,0693 đến 0,0847] | 0,0255 [−0,0550 đến 0,1018] |
| Nén dải động | 25/26 | A−B | 0,1892 [0,1173 đến 0,2644] | 0,1907 [0,1222 đến 0,2553] | 0,2102 [0,1352 đến 0,2882] |
| Nén dải động | 25/26 | S−X | −0,3021 [−0,4039 đến −0,1899] | −0,3055 [−0,3971 đến −0,2019] | −0,2846 [−0,3923 đến −0,1625] |
| Âm lượng | 15/16 | A−B | −0,0163 [−0,2337 đến 0,1174] | 0,0654 [−0,000024 đến 0,1329] | 0,1101 [0,0584 đến 0,1665] |
| Âm lượng | 15/16 | S−X | −0,4302 [−0,5481 đến −0,2928] | −0,4628 [−0,5474 đến −0,3740] | −0,4338 [−0,5420 đến −0,3090] |

### Cân nghệ sĩ trên các lỗi đơn FOCUS

| Panel | Bài/biến thể/nghệ sĩ | Hiệu | HTDemucs | SCNet-small | Mel-Band RoFormer KJ |
| --- | --- | --- | --- | --- | --- |
| Có một lỗi FOCUS | 71/97/70 | A−B | 0,1322 [0,0612 đến 0,1987] | 0,1504 [0,0964 đến 0,2032] | 0,1667 [0,1102 đến 0,2230] |
| Có một lỗi FOCUS | 71/97/70 | S−X | −0,1041 [−0,1850 đến −0,0185] | −0,1385 [−0,2059 đến −0,0697] | −0,1041 [−0,1795 đến −0,0264] |
| Dark EQ | 22/25/22 | A−B | 0,4100 [0,3369 đến 0,4782] | 0,3986 [0,3246 đến 0,4659] | 0,4204 [0,3433 đến 0,4942] |
| Dark EQ | 22/25/22 | S−X | 0,2068 [0,0662 đến 0,3685] | 0,1217 [0,0140 đến 0,2360] | 0,1846 [0,0725 đến 0,3082] |
| EQ đa dải | 25/30/25 | A−B | −0,0490 [−0,1218 đến 0,0184] | −0,0275 [−0,1026 đến 0,0435] | −0,0356 [−0,1097 đến 0,0327] |
| EQ đa dải | 25/30/25 | S−X | 0,0059 [−0,0736 đến 0,0802] | 0,0102 [−0,0689 đến 0,0839] | 0,0255 [−0,0553 đến 0,1006] |
| Nén dải động | 25/26/25 | A−B | 0,1892 [0,1142 đến 0,2651] | 0,1907 [0,1206 đến 0,2549] | 0,2102 [0,1342 đến 0,2867] |
| Nén dải động | 25/26/25 | S−X | −0,3021 [−0,4038 đến −0,1873] | −0,3055 [−0,3991 đến −0,2007] | −0,2846 [−0,3932 đến −0,1633] |
| Âm lượng | 15/16/15 | A−B | −0,0163 [−0,2285 đến 0,1179] | 0,0654 [0,000023 đến 0,1321] | 0,1101 [0,0600 đến 0,1651] |
| Âm lượng | 15/16/15 | S−X | −0,4302 [−0,5478 đến −0,2931] | −0,4628 [−0,5471 đến −0,3738] | −0,4338 [−0,5411 đến −0,3086] |

Bảng đầy đủ có 432 dòng khoảng cách và hiệu đã đăng ký cùng 54 dòng sàn trên sáu panel. Mỗi dòng ghi cả cỡ mẫu đăng ký, cỡ mẫu hữu hạn và cỡ mẫu sau khi xử lý ghi công. [X/C/Cv/S và các hiệu](localisation.csv) · [Sàn theo bộ tách](floors.csv) · [Độ phủ theo lô và loại lỗi](../quartet_focus_coverage_by_shard.csv)

## Bản phối H-C1 so với 16 mức blend

R11 có đủ PQ, Mel-SSIM và Multi-Mel-SNR trên 17 phương án của cả 275 bài/1.562 biến thể trước khi khớp PQ. Khi cân đều bài, tại PQ bản phối H-C1 là 7,5512, lưới blend có nghiệm α = 0,2372. Mel-SSIM của H-C1 và blend lần lượt là 0,7300 và 0,6393. Multi-Mel-SNR lần lượt là 5,4968 và 5,2510 dB. Cả 10.000 lượt bootstrap có giao và cho hiệu dương ở cả hai endpoint. Khi cân đều nghệ sĩ, 271 bài/1.534 biến thể có 258 tên ghi công.

Mỗi panel dựng đường trung bình trên các bài và biến thể có đủ phép đo cho cả 17 phương án. Mỗi hiệu là giá trị của H-C1 trừ giá trị tốt nhất của blend tại cùng PQ cho riêng endpoint đó. Trong mỗi lượt bootstrap, tính lại PQ đích và mọi giao điểm trên 16 mức blend, kể cả hai đầu đoạn phẳng ở đúng đích. Dấu — chỉ hiệu điểm chưa xác định trên đường trung bình. Hai cận trong ngoặc dùng những lượt có giao. Cột cuối đếm số lượt có hiệu dương trên tổng số 10.000 cho Mel-SSIM rồi Multi-Mel-SNR.

### Cân bài cho bản phối

| Panel | Bài/biến thể | PQ H-C1 | α giao tại điểm | Lượt có giao | ΔMel-SSIM | ΔMulti-Mel-SNR (dB) | Lượt dương Mel / SNR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FOCUS hoặc vocal | 275/1.562 | 7,5512 | 0,2372 | 10.000/10.000 | 0,0907 [0,0843 đến 0,0975] | 0,2458 [0,1607 đến 0,3312] | 10.000 / 10.000 |
| Dark EQ | 50/55 | 7,8291 | 0,4621 | 10.000/10.000 | 0,0262 [0,0012 đến 0,0551] | −2,2658 [−3,1968 đến −1,3330] | 9.816 / 0 |
| EQ đa dải | 102/114 | 7,7565 | 0,0049 và 0,3037 | 6.765/10.000 | 0,1055 [0,0592 đến 0,1275] | 0,1530 [−0,1233 đến 0,3753] | 6.765 / 5.324 |
| Nén dải động | 59/64 | 7,8448 | — | 117/10.000 | — [−0,1092 đến 0,0106] | — [0,4540 đến 4,2163] | 7 / 117 |
| Âm lượng | 37/40 | 7,6857 | 0,0141 và 0,8767 | 9.944/10.000 | 0,0062 [−0,1232 đến 0,0232] | −0,3086 [−22,8917 đến 0,4537] | 5.684 / 3.050 |

### Cân nghệ sĩ cho bản phối

| Panel | Bài/biến thể/nghệ sĩ | PQ H-C1 | α giao tại điểm | Lượt có giao | ΔMel-SSIM | ΔMulti-Mel-SNR (dB) | Lượt dương Mel / SNR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FOCUS hoặc vocal | 271/1.534/258 | 7,5494 | 0,2374 | 10.000/10.000 | 0,0897 [0,0831 đến 0,0965] | 0,2353 [0,1504 đến 0,3237] | 10.000 / 10.000 |
| Dark EQ | 48/53/48 | 7,8158 | 0,4650 | 10.000/10.000 | 0,0246 [−0,0001 đến 0,0536] | −2,3423 [−3,2765 đến −1,3984] | 9.746 / 0 |
| EQ đa dải | 101/113/99 | 7,7451 | 0,0111 và 0,2970 | 6.633/10.000 | 0,1073 [0,0576 đến 0,1278] | 0,1569 [−0,1209 đến 0,3657] | 6.633 / 5.339 |
| Nén dải động | 59/64/59 | 7,8448 | — | 101/10.000 | — [−0,1083 đến 0,0076] | — [0,4128 đến 4,0557] | 5 / 101 |
| Âm lượng | 37/40/37 | 7,6857 | 0,0141 và 0,8767 | 9.937/10.000 | 0,0062 [−0,1191 đến 0,0232] | −0,3086 [−22,1834 đến 0,4638] | 5.678 / 3.025 |

Với dark EQ, H-C1 có Mel-SSIM cao hơn trên mẫu cân bài và Multi-Mel-SNR thấp hơn 2,2658 dB. Với nén, đường PQ trung bình không có nghiệm ở cả hai cách cân. Các CI95 cho nén chỉ dùng 117/10.000 lượt theo bài và 101/10.000 lượt theo nghệ sĩ. Bảng CSV ghi từng nghiệm, số lượt thiếu giao, số lượt dương và tỷ lệ dương trên toàn bộ lượt. [Kết quả bản phối R11](mixture_matched_r11.csv)

## Giọng của H-C1 tại cùng PQ bản phối

E001 có đủ phép đo ở cả ba bộ tách cho 126 trong 133 biến thể của 19 bài. Phép so toàn VAL có 211 bài/1.477 biến thể vocal đăng ký. Hiệu dương nghĩa là giọng của H-C1 gần z(C) hơn giọng của blend tại PQ bản phối H-C1. Trên E001, PQ đích gộp là 7,3808 và nghiệm điểm α = 0,1834.

| Cách cân | Bộ tách | Bài/biến thể (nghệ sĩ khi cân tên) | d H-C1 | d blend | d blend − d H-C1 | Lượt có giao | Lượt dương |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cân bài | HTDemucs | 19/126 | 0,8734 | 0,9189 | 0,0456 [0,0177 đến 0,0763] | 9.973/10.000 | 9.968/10.000 |
| Cân bài | SCNet-small | 19/126 | 0,8679 | 0,9057 | 0,0378 [0,0103 đến 0,0697] | 9.973/10.000 | 9.949/10.000 |
| Cân bài | Mel-Band RoFormer KJ | 19/126 | 0,8656 | 0,9145 | 0,0489 [0,0196 đến 0,0813] | 9.973/10.000 | 9.970/10.000 |
| Cân nghệ sĩ | HTDemucs | 19/126/19 | 0,8734 | 0,9189 | 0,0456 [0,0179 đến 0,0762] | 9.975/10.000 | 9.967/10.000 |
| Cân nghệ sĩ | SCNet-small | 19/126/19 | 0,8679 | 0,9057 | 0,0378 [0,0108 đến 0,0696] | 9.975/10.000 | 9.944/10.000 |
| Cân nghệ sĩ | Mel-Band RoFormer KJ | 19/126/19 | 0,8656 | 0,9145 | 0,0489 [0,0205 đến 0,0813] | 9.975/10.000 | 9.973/10.000 |

### Các lỗi đơn ở E001

| Cách cân | Panel | Bài/biến thể (nghệ sĩ khi cân tên) | α giao tại điểm | Lượt có giao | HTDemucs | SCNet-small | Mel-Band RoFormer KJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cân bài | Có một lỗi FOCUS | 7/9 | — | 142/10.000 | — [0,1237 đến 0,5074] | — [0,1052 đến 0,4764] | — [0,1361 đến 0,5012] |
| Cân bài | Dark EQ | 1/1 | 0,5874 | 10.000/10.000 | −0,0905 [−0,0905 đến −0,0905] | −0,0864 [−0,0864 đến −0,0864] | −0,0853 [−0,0853 đến −0,0853] |
| Cân bài | EQ đa dải | 2/2 | — | 2.472/10.000 | — [−0,1638 đến −0,1638] | — [−0,1690 đến −0,1690] | — [−0,1608 đến −0,1608] |
| Cân bài | Nén dải động | 3/3 | — | 754/10.000 | — [0,0635 đến 0,4279] | — [−0,0241 đến 0,4142] | — [0,1169 đến 0,4252] |
| Cân bài | Âm lượng | 3/3 | — | 2.626/10.000 | — [0,1330 đến 0,3295] | — [0,1398 đến 0,3328] | — [0,1498 đến 0,3397] |
| Cân nghệ sĩ | Có một lỗi FOCUS | 7/9/7 | — | 130/10.000 | — [0,0936 đến 0,5319] | — [0,0226 đến 0,4936] | — [0,1184 đến 0,5230] |
| Cân nghệ sĩ | Dark EQ | 1/1/1 | 0,5874 | 10.000/10.000 | −0,0905 [−0,0905 đến −0,0905] | −0,0864 [−0,0864 đến −0,0864] | −0,0853 [−0,0853 đến −0,0853] |
| Cân nghệ sĩ | EQ đa dải | 2/2/2 | — | 2.472/10.000 | — [−0,1638 đến −0,1638] | — [−0,1690 đến −0,1690] | — [−0,1608 đến −0,1608] |
| Cân nghệ sĩ | Nén dải động | 3/3/3 | — | 754/10.000 | — [0,0635 đến 0,4279] | — [−0,0241 đến 0,4142] | — [0,1169 đến 0,4252] |
| Cân nghệ sĩ | Âm lượng | 3/3/3 | — | 2.573/10.000 | — [0,1330 đến 0,3295] | — [0,1398 đến 0,3328] | — [0,1498 đến 0,3397] |

Trong E001, chín biến thể có đúng một lỗi FOCUS thuộc bảy bài của bảy nghệ sĩ. Dark có một bài/một biến thể, EQ đa dải hai/hai, nén ba/ba và âm lượng ba/ba. Hai cận bootstrap của dark trùng nhau vì chỉ có một bài. Chỉ panel dark có giao tại điểm trung bình trong bốn lỗi riêng. Khi gộp chín biến thể lỗi đơn, hiệu điểm chưa xác định. CI95 của nhóm này dùng 142 lượt có giao theo bài và 130 lượt theo nghệ sĩ trên tổng số 10.000. [Giọng phương pháp E001 theo panel và cách cân](method_vocal_matched_e001.csv)

## Quần thể và nguồn gốc

C1-186 lọc theo mã biến thể trước khi ghép waveform, tính trung bình hoặc lấy mẫu. Khoảng cách giọng và PQ khớp nhau theo SHA-256 của cả waveform ứng viên và bản sạch. H-C1 và ba dụng cụ đo dùng phần hỗ trợ [0, 1.320.960) ở 44,1 kHz. Việc checkpoint SonicMaster upstream từng thấy từng bản thu VAL vẫn chưa xác định. Các CI95 mô tả từng endpoint và từng panel. [Thiết kế và danh sách C1-186](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/541cd94dc9a4ac648ef8da477e4a5c164ccd1180/docs/v35/SONIC_VAL_DESIGN.md)

Nguồn quartet, sàn và giọng E001 là `cementtttt/sc203-c3-v34-val-tables-vocal-e001-e008-r1` private v1, kernel 146799827, chín luồng gốc. Nguồn bản phối là `cementtttt/sc203-c3-v34-val-tables-mix-e001-e012-r11` private v1, kernel 146891935, 56 luồng ở v057/v084. Hai lần xuất dùng danh sách phân tích SHA-256 `34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d`. [Độ phủ nguồn giọng](../sc203-c3-v34-val-tables-vocal-e001-e008-r1/coverage.csv) · [Độ phủ R11](../sc203-c3-v34-val-tables-mix-e001-e012-r11/coverage.csv)

## Kiểm số từ đầu ra gốc

Sau quyết định C1-233, hai lượt CPU private v1 đã đọc lại đầu ra gốc và khớp các bảng số đã phát hành. Lượt giọng `cementtttt/sc203-c3-v34-val-c1-233-vocal-k4-r1` (kernel 146959314) chạy lại chín luồng và kiểm 10.193 thành phần phương pháp. C3 tính độc lập từng giá trị trung bình cùng hai cận CI95 từ 2.406 bản ghi quartet của ba bộ tách. Cả 1.458 giá trị của 486 hàng khớp, sai khác tuyệt đối lớn nhất 9,99 × 10⁻¹⁶. Các bộ tách có cùng mã biến thể cho từng panel và cách cân ở quartet, sàn và giọng phương pháp. Phần xuất giọng E001 giữ 54 hàng `d_to_C` trong 84 hàng của bảng matched gốc. [Kết quả K4 giọng](../sc203-c3-v34-val-c1-233-vocal-k4-r1/check.json)

Lượt bản phối `cementtttt/sc203-c3-v34-val-c1-233-r11-k4-r1` (kernel 146960315) kiểm 49.984 thành phần đủ điều kiện trên 50.560 thành phần đã thực thi. Cả 30 hàng matched và 15 hàng độ phủ R11 khớp nguyên byte khi tính lại. Trong mỗi lượt bootstrap, cách tính trên các đoạn lưới được đối chiếu với phép tìm riêng từng nghiệm. Hai lượt K4 cũng so khớp 55.536 hàng membership của nguồn giọng và 5.505 hàng của R11 ngay trên Kaggle. [Kết quả K4 bản phối](../sc203-c3-v34-val-c1-233-r11-k4-r1/check.json)

| CSV phát hành | Số hàng | SHA-256 |
| --- | ---: | --- |
| localisation.csv | 432 | `f88854624b29fe6a69b17811b114190751e2c799f0aed2a0c79c0a882b6c2a7a` |
| floors.csv | 54 | `01769c04f3c373dba1090ed11f52aca0ca4020dae53fd26714122738526b6ff2` |
| method_vocal_matched_e001.csv | 54 | `9d7548f93f94df8ceb56e2ec038c1195fb676d7557247382992264103e639f0a` |
| mixture_matched_r11.csv | 30 | `4667940ef08814b558071e81763000438fcdcbf3a0015f8cf5c29497007b6e07` |

Bản Kaggle v1 dùng mã K4 có SHA-256 `052e531af2be501095eb7370dd970bedf8f4697d68dcd7a5c41908b8c5455e56` cho giọng và `eb92605aed13ce90018cf44cba4306b4ca8280bf695c9c6b2c4380defd2d9bd5` cho R11. Bộ dựng trong Git dùng thư mục gốc của môi trường để kiểm đường dẫn làm việc. C3 đã so với cả hai chương trình Kaggle đã chạy. Duy nhất dòng kiểm thư mục có cách viết khác và cho cùng đường dẫn. Mã tính số cùng payload của mỗi lượt khớp nguyên byte. Lệnh `collect` và `release` kiểm ID, phiên bản và SHA mã của chính lượt đã phát hành.
