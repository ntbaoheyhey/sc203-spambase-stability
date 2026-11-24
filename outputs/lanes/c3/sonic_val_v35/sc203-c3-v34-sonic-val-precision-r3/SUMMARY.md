Trên cỡ mẫu C1-186, pilot DEV_FIT dự báo nửa rộng CI95 có điều kiện là 0,00629 Mel-SSIM và 0,10275 dB Multi-Mel-SNR với 275 bài. Với 211 bài vocal, nửa rộng lần lượt là 0,00481, 0,00559 và 0,00460 cho ba bộ tách.

| Endpoint | Bài pilot / thiết kế | Nửa rộng | Có giao / thiếu trong 10.000 lượt | Pilot ngoài dùng được / 200 |
|---|---:|---:|---:|---:|
| Mel-SSIM | 28 / 275 | 0,00629 | 10000 / 0 | 198 / 200 |
| Multi-Mel-SNR (dB) | 28 / 275 | 0,10275 | 10000 / 0 | 198 / 200 |
| HTDemucs | 17 / 211 | 0,00481 | 10000 / 0 | 200 / 200 |
| SCNet-small | 17 / 211 | 0,00559 | 10000 / 0 | 200 / 200 |
| Mel-Band RoFormer | 17 / 211 | 0,00460 | 10000 / 0 | 200 / 200 |

Mỗi pilot ngoài lấy lại bài từ tập DEV_FIT, rồi thực hiện 500 lượt trong ở cỡ mẫu thiết kế. Khoảng phân vị 2,5–97,5% và khoảng nhỏ nhất đến lớn nhất được tính trên độ rộng có đủ hai lượt giao. Tỷ lệ có giao dùng cả 200 pilot. [Năm hàng cùng kiểm độc lập](primary_precision_k4.csv)

| Endpoint | Phân vị nửa rộng | Min–max nửa rộng | Phân vị tỷ lệ có giao | Min–max lượt có giao / 500 |
|---|---:|---:|---:|---:|
| Mel-SSIM | 0,00410 đến 0,03232 | 0,00358 đến 0,05448 | 0,601 đến 1,000 | 0 đến 500 |
| Multi-Mel-SNR (dB) | 0,05694 đến 0,20821 | 0,04892 đến 3,83828 | 0,601 đến 1,000 | 0 đến 500 |
| HTDemucs | 0,00311 đến 0,01328 | 0,00251 đến 0,02262 | 0,991 đến 1,000 | 162 đến 500 |
| SCNet-small | 0,00325 đến 0,01324 | 0,00277 đến 0,02204 | 0,991 đến 1,000 | 162 đến 500 |
| Mel-Band RoFormer | 0,00270 đến 0,01178 | 0,00222 đến 0,02145 | 0,991 đến 1,000 | 162 đến 500 |

Với A−B, mỗi ô dưới đây ghi nửa rộng CI95 và power hai phía ở mức 5%, giả định hiệu thật 0,05 và SD của hiệu theo bài như trên đầu cột. Các kịch bản áp riêng cho từng bộ tách.

| Panel | Bài | SD 0,05 | SD 0,10 | SD 0,15 | SD 0,25 | SD 0,40 |
|---|---:|---:|---:|---:|---:|---:|
| vocal | 211 | 0,00679 / 100,00% | 0,01357 / 100,00% | 0,02036 / 99,79% | 0,03393 / 82,43% | 0,05428 / 43,95% |
| vocal_any_focus_single | 138 | 0,00842 / 100,00% | 0,01683 / 99,99% | 0,02525 / 97,31% | 0,04208 / 64,54% | 0,06733 / 30,82% |
| vocal_dark | 35 | 0,01718 / 99,99% | 0,03435 / 81,95% | 0,05153 / 48,26% | 0,08588 / 20,99% | 0,13740 / 11,10% |
| vocal_xband | 63 | 0,01259 / 100,00% | 0,02518 / 97,42% | 0,03778 / 74,04% | 0,06296 / 34,59% | 0,10074 / 16,44% |
| vocal_comp | 44 | 0,01520 / 100,00% | 0,03040 / 90,00% | 0,04560 / 57,99% | 0,07601 / 25,43% | 0,12161 / 12,80% |
| vocal_volume | 28 | 0,01939 / 99,91% | 0,03878 / 72,27% | 0,05816 / 39,80% | 0,09694 / 17,53% | 0,15510 / 9,78% |

Đây là ước lượng thiết kế theo bài từ 28 bài FOCUS và 17 bài vocal của DEV_FIT. VAL chỉ cung cấp danh sách row_id để xác định cỡ mẫu. Seed là 20261120. Bộ kiểm độc lập đã tái tạo 60 hàng độ chính xác, 200 × 500 lượt cho mỗi panel chính và 30 kịch bản A−B. Phần power dùng tích phân chuẩn có điều kiện theo biến chi bình phương để kiểm phép tính F không trung tâm. [Mọi cỡ mẫu và endpoint](matched_precision.csv) · [Power và nửa rộng từng kịch bản](localisation_scenarios.csv) · [Nguồn r2, hai digest và sai khác lớn nhất](result.json)
