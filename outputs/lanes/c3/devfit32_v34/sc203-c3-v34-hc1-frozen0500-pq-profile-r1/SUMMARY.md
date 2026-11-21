Trên 28 nguồn FOCUS của DEV_FIT, PQ của prompt-vocal w=0,50 cao hơn DFT0 w=1 trung bình +0,05127 điểm. Khi cân lại các nguồn FIT theo cơ cấu nhãn của 231/256 nguồn GATE có đại diện, hiệu ước lượng tăng lên +0,12736. Với giả định thiết kế ΔPQ thật bằng 0, power của riêng phép NI chỉ đạt 21,79% ở n=231 khi dùng SD gộp cho ô đơn.

## Độ nhạy theo nhãn cho C1-148

Hai arm có điểm ghép ở 140/140 cặp FOCUS. C3 lấy trung bình các biến thể trong mỗi nguồn trước khi so. Khi cân đều 28 nguồn, SD ghép là 0,35539 và CI95 của trung bình là [−0,08226 đến +0,17339]. Khi dùng cơ cấu GATE có đại diện, CI95 có điều kiện của trung bình là [+0,00244 đến +0,25055]. Khoảng thứ hai lấy lại các nguồn FIT trong từng ô, giữ nguyên trọng số của ô và giá trị quan sát ở các ô đơn. Cả hai khoảng dùng 10.000 lượt, seed 20261120. [Trung bình, SD và khoảng theo giả định](dft0_pq_power.csv)

FIT đại diện 15/23 tổ hợp nhãn. Tám tổ hợp thiếu đại diện chứa 25 nguồn GATE. Trong 15 tổ hợp có đại diện, bảy ô chỉ có một nguồn FIT nhưng chứa 123 nguồn GATE. Tám ô còn lại cung cấp 13 bậc tự do cho SD gộp 0,42371. Trọng số trên 231 nguồn tương ứng cỡ mẫu FIT hiệu dụng 12,16. [Số nguồn FIT và GATE của từng ô](dft0_pq_profiles.csv)

| Phân bố dùng để lập kế hoạch | Hệ số SD ô đơn | SD của ΔPQ | Power ở n=128, Δ thật = 0 | Power ở n lớn hơn, Δ thật = 0 | n cho power 80%, Δ thật = 0 |
|---|---:|---:|---:|---:|---:|
| Cân đều 28 nguồn FIT | — | 0,35539 | 25,29% | 49,94% ở n=256 | 483 |
| Cơ cấu 231 nguồn có đại diện | 0 | 0,41431 | 18,69% | 33,83% ở n=231 | 656 |
| Cơ cấu 231 nguồn có đại diện | 1 | 0,51696 | 12,34% | 21,79% ở n=231 | 1.019 |
| Cơ cấu 231 nguồn có đại diện | 2 | 0,74433 | 6,83% | 11,01% ở n=231 | 2.109 |

Theo C3-v34-065, mô hình xấp xỉ các nguồn độc lập bằng phân phối chuẩn có cùng trung bình và phương sai, dùng kiểm t một phía, biên −0,05 và α=0,0125. Với hệ số SD bằng 1 và n=231, power là 6,55% nếu Δ thật bằng −0,025 và 99,84% nếu Δ thật bằng tâm có trọng số +0,12736. K4 khớp trung bình, SD và power ở cả 24 hàng khi tính lại từ hiệu gốc từng cặp. Power trên toàn cơ cấu 256 nguồn còn phụ thuộc hiệu và độ phân tán của 25 nguồn thiếu đại diện. C1-143 giữ G1 đóng. [Cả ba giả định hiệu thật ở mỗi phân bố](dft0_pq_power.csv)

## LSD ở cùng PQ bản phối

Trên FOCUS, LSD của prompt-vocal thấp hơn blend 2,54535 dB ở cùng PQ bản phối. Hiệu trước E3 là −0,02332 dB và CI95 chứa 0. Mỗi lượt chọn LSD thấp nhất trong tất cả nghiệm của đường đối chứng. Bảng ghi hiệu ứng viên trừ đối chứng, CI95 trên các lượt có giao và số lượt thuận trên đủ 10.000 lượt. K4 khớp cả sáu hàng LSD. ViSQOL của ứng viên đang được chấm trong batch quality. [Mọi nghiệm trung bình, độ phủ và kiểm tra](matched_lsd_visqol.csv)

| Panel (nguồn/cặp) | Đối chứng | ΔLSD, dB [CI95 có điều kiện] | Lượt có giao | Lượt LSD thấp hơn |
|---|---|---:|---:|---:|
| Toàn DEV_FIT32 (32/224) | Blend | −3,05148 [−3,88293 đến −2,21071] | 9.973 | 9.973 |
| Toàn DEV_FIT32 (32/224) | E3 | +0,02572 [−0,11056 đến +0,36467] | 10.000 | 3.389 |
| FOCUS (28/140) | Blend | −2,54535 [−3,40535 đến −1,54606] | 9.768 | 9.768 |
| FOCUS (28/140) | E3 | −0,02332 [−0,27530 đến +0,65172] | 9.990 | 5.977 |
| Bản phối có giọng (17/119) | Blend | −3,21775 [−4,29902 đến −1,96259] | 9.950 | 9.950 |
| Bản phối có giọng (17/119) | E3 | −0,08885 [−0,27115 đến +0,37082] | 9.993 | 7.497 |

DEV_FIT32 thuộc danh mục SonicMaster đã thấy khi huấn luyện. C2-147 khóa `IAD_PLABELS_VSTEM_SONIC_w0500` ở `358a4e64bb7094e3f13d962421bdbb89daa95906`, checkpoint `5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db`. Bảng đếm nhãn lấy từ `452f9246847ec13f625497141f6262cc13301092`. Cả ba CSV đến từ cùng một lượt CPU Kaggle private v1.
