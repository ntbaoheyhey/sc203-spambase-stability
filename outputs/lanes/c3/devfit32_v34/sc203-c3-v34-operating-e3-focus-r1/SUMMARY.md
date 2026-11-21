E3 ở điểm đã khóa w=0,25 thắng cả blend cùng PQ và DFT0 ở cả Mel-SSIM lẫn Multi-Mel-SNR trong **8.034/10.000** lượt bootstrap trên FOCUS. C3 lấy mẫu lại 28 nguồn và giữ cùng lượt cho cả bốn phép so. 140 cặp này thuộc DEV_FIT mà SonicMaster đã thấy khi huấn luyện. [Bảng điểm](operating_points.csv)

| w của E3 | Có giao với blend | Thiếu giao | Thắng cả hai fidelity trước DFT0 | Thắng cả bốn phép so |
|---:|---:|---:|---:|---:|
| 0,25 | 8.422 | 1.578 | 10.000 | 8.034 |
| 0,50 | 9.565 | 435 | 10.000 | 9.191 |
| 0,75 | 9.771 | 229 | 10.000 | 7.372 |
| 1,00 | 9.997 | 3 | 10.000 | 3.633 |

Mẫu số của mỗi hàng là 10.000, seed 20261120. Lượt thiếu giao đóng góp 0 lượt thắng. Ở w=0,25, PQ của E3 là 7,57027, PQ của S là 7,58096 và giao điểm trung bình có α=0,10564. [Nghiệm PQ](operating_crossings.csv)

Trên 28 nguồn/140 cặp ở w=0,25, E3 trừ blend đạt +0,03422 Mel-SSIM [CI95 −0,00446 đến +0,04403] và +0,26265 dB Multi-Mel-SNR [−0,03767 đến +0,53758]. Hai khoảng có điều kiện trên 8.422 lượt khớp. Trước DFT0 cố định, hai hiệu tương ứng là +0,03796 [+0,03013 đến +0,04562] và +1,22691 dB [+1,04095 đến +1,41909] trên đủ 10.000 lượt. [Điểm và khoảng tin cậy](operating_points.csv)

Lượt CPU này trả bảy guard scalar ở từng w. FAD-CLAP của E3 ở w=0,25 so với S đã có trong phép đo functional trước đó trên cùng 28 nguồn/140 cặp, ΔFAD −0,05600 [CI95 −0,10373 đến −0,01555]. C2 đã freeze E3 trước phép đếm này. G1 còn ở DRAFT. [Guard scalar](operating_guards.csv) · [FAD-CLAP](../sc203-c3-v34-e3-reference-fad32-r1/fad32.csv)
