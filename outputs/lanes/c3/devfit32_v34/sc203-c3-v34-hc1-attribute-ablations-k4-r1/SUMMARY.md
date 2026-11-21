Ở w=0,50, bản đầy đủ có sai số cao hơn bản bỏ nhãn ở xband và comp. CI95 từng chỉ số nằm trên 0 ở hai hiệu này. Tám hiệu còn lại có CI95 chứa 0, gồm cả năm phép so với bản bỏ stem. C3 tính lại 10/10 hàng khớp từ điểm gốc. [Mười hiệu và số đối chiếu](frozen_ablation_attributes_k4.csv)

| Đối chứng của bản đầy đủ | Chỉ số | Nguồn/cặp | Hiệu [CI95] | K4 |
|---|---|---:|---:|---|
| Bỏ nhãn | Sai số dark | 8/8 | +0,00014588 [−0,00050722 đến +0,00078447] | Khớp |
| Bỏ nhãn | Sai số xband theo cosin | 8/9 | +0,00049014 [+0,00009226 đến +0,00117209] | Khớp |
| Bỏ nhãn | Sai số comp | 5/7 | +0,00049036 [+0,00035442 đến +0,00063738] | Khớp |
| Bỏ nhãn | Sai số volume | 17/18 | +0,00031280 [−0,00019048 đến +0,00080323] | Khớp |
| Bỏ nhãn | raw KL | 28/140 | +0,00000634 [−0,00001150 đến +0,00001952] | Khớp |
| Bỏ stem | Sai số dark | 8/8 | −0,00009221 [−0,00058401 đến +0,00041932] | Khớp |
| Bỏ stem | Sai số xband theo cosin | 8/9 | +0,00045529 [−0,00044949 đến +0,00151336] | Khớp |
| Bỏ stem | Sai số comp | 5/7 | −0,00020937 [−0,00115253 đến +0,00057190] | Khớp |
| Bỏ stem | Sai số volume | 17/18 | +0,00087796 [−0,00028618 đến +0,00225343] | Khớp |
| Bỏ stem | raw KL | 28/140 | +0,00000724 [−0,00001624 đến +0,00003251] | Khớp |

Mỗi hiệu là bản đầy đủ C2-147 trừ đối chứng ở cùng w=0,50. Giá trị dương ở bốn hàng thuộc tính cho biết sai số của bản đầy đủ cao hơn. C3 lấy các biến thể đơn đủ điều kiện cho từng thuộc tính và lấy toàn bộ hợp FOCUS cho raw KL. C3 tính hiệu từng cặp, lấy trung bình trong bài, cân đều bài rồi lấy lại bài trong đúng mask 10.000 lượt với seed 20261120. Đây là phép so thăm dò trên dữ liệu SonicMaster đã thấy khi huấn luyện. Sai khác số học lớn nhất giữa các trung bình, cận CI95 được tính lại và bảng ban đầu dưới 5 × 10⁻²⁰. [Bảng thuộc tính ban đầu](../sc203-c3-v34-ablations-paired32-r2/e3_type_errors.csv) · [Bảng raw KL ban đầu](../sc203-c3-v34-ablations-paired32-r2/e3_paired.csv)
