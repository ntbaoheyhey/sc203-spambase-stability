Trên FOCUS, ghép PQ với bản bỏ stem làm lợi thế LSD của H-C1 tăng, đồng thời làm raw KL của H-C1 tăng thêm so với đối chứng. Bản bỏ nhãn cho phần thay đổi LSD dương và khoảng của phần thay đổi raw KL chứa 0. K4 độc lập khớp cả bốn hàng C1-158. [Bốn hàng, nghiệm w và độ phủ](frozen_spectral_pq_adjust_k4.csv)

| Đối chứng | Chỉ số | w tại PQ khớp | Hiệu cùng w=0,50 [CI95] | Hiệu cùng PQ [CI95 có điều kiện] | Thay đổi khi ghép [CI95 có điều kiện] | Lượt có giao / 10.000 |
|---|---|---:|---:|---:|---:|---:|
| Bỏ stem | LSD (dB) | 0,39662 | −0,02505 [−0,05831 đến +0,01091] | −0,58431 [−1,23462 đến −0,34629] | −0,55926 [−1,20783 đến −0,32324] | 9.537 |
| Bỏ stem | raw KL (×10⁻⁶) | 0,39662 | +7,24 [−16,24 đến +32,51] | +82,97 [+39,24 đến +199,37] | +75,73 [+38,59 đến +191,82] | 9.537 |
| Bỏ nhãn | LSD (dB) | 0,52448 | −0,01578 [−0,02986 đến −0,00237] | +0,04986 [−0,01220 đến +0,42087] | +0,06563 [+0,00830 đến +0,43911] | 10.000 |
| Bỏ nhãn | raw KL (×10⁻⁶) | 0,52448 | +6,34 [−11,50 đến +19,52] | −18,74 [−84,61 đến +223,90] | −25,08 [−87,63 đến +221,84] | 10.000 |

Mỗi hiệu lấy bản đầy đủ trừ đối chứng. Với cả LSD và raw KL, giá trị âm thuận lợi cho bản đầy đủ. PQ mục tiêu của 28 bài/140 biến thể là 7,53381. Các giá trị KL trong CSV giữ đơn vị gốc.

C3 lấy trung bình các biến thể trong từng bài, sau đó lấy lại bài có hoàn lại 10.000 lượt với seed 20261120. Mỗi lượt tính lại PQ và tìm giá trị đối chứng thấp nhất của từng chỉ số trên mọi đoạn có giao. Phần thay đổi lấy hiệu cùng PQ trừ hiệu cùng w ngay trong lượt đó. CI95 của hiệu cùng w dùng đủ 10.000 lượt. Hai khoảng còn lại dùng các lượt có giao. Đây là các bài thuộc danh mục SonicMaster đã thấy khi huấn luyện.
