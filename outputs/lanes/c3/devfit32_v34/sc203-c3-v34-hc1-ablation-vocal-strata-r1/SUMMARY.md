Lợi ích của cấu hình đầy đủ trước bản bỏ stem xuất hiện ở cả hai nhóm FOCUS tại cùng PQ bản phối. Theo ước lượng điểm, phần của 17 bài có giọng lớn hơn ở Mel-SSIM, còn phần của 11 bài nhạc cụ lớn hơn ở Multi-Mel-SNR. Các CI95 cho bốn đóng góp này đều nằm trên 0. Trước bản bỏ nhãn, cả bốn CI95 chứa 0. [Dữ liệu tám hàng](ablation_vocal_strata.csv)

| Đối chứng tại PQ toàn FOCUS | Fidelity | Nhóm nguồn | Nguồn/cặp | Đóng góp vào hiệu toàn FOCUS [CI95] | Hiệu trung bình trong nhóm [CI95] |
|---|---|---|---:|---:|---:|
| Bỏ nhãn | Mel-SSIM | Có giọng | 17/119 | −0,00018 [−0,00958 đến +0,00150] | −0,00029 [−0,01647 đến +0,00249] |
| Bỏ nhãn | Mel-SSIM | Nhạc cụ | 11/21 | −0,00024 [−0,00882 đến +0,00125] | −0,00061 [−0,02115 đến +0,00294] |
| Bỏ nhãn | Multi-Mel-SNR, dB | Có giọng | 17/119 | +0,00566 [−0,00149 đến +0,04081] | +0,00933 [−0,00252 đến +0,06680] |
| Bỏ nhãn | Multi-Mel-SNR, dB | Nhạc cụ | 11/21 | +0,00042 [−0,02264 đến +0,01028] | +0,00107 [−0,05677 đến +0,02653] |
| Bỏ stem | Mel-SSIM | Có giọng | 17/119 | +0,01664 [+0,00893 đến +0,03339] | +0,02740 [+0,01690 đến +0,05380] |
| Bỏ stem | Mel-SSIM | Nhạc cụ | 11/21 | +0,00860 [+0,00323 đến +0,02169] | +0,02188 [+0,01066 đến +0,05021] |
| Bỏ stem | Multi-Mel-SNR, dB | Có giọng | 17/119 | +0,04360 [+0,00570 đến +0,10176] | +0,07181 [+0,01006 đến +0,17053] |
| Bỏ stem | Multi-Mel-SNR, dB | Nhạc cụ | 11/21 | +0,06615 [+0,01142 đến +0,18182] | +0,16837 [+0,03473 đến +0,43668] |

Đích là PQ 7,53381 của C2-147 w=0,50 trên 28 nguồn/140 cặp DEV_FIT. Cùng một lượt nguồn, C3 xét tất cả nghiệm PQ của đối chứng trên toàn FOCUS, chọn nghiệm mạnh nhất riêng cho từng metric, rồi dùng chính nghiệm đó để tính hai đóng góp. Mỗi bài có trọng số như nhau sau khi lấy trung bình biến thể đủ điều kiện. Trong mỗi lượt bootstrap, trọng số của nhóm bằng tỷ lệ bài thuộc nhóm trong lượt đó. Hai đóng góp cộng lại thành hiệu C1-149 ở mọi lượt có giao, sai khác tối đa dưới 5 × 10⁻¹⁵. Các khoảng riêng của hai nhóm được tính trên cùng lượt có giao. [K4 của hiệu toàn FOCUS từ điểm gốc](../sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv)

Trước bản bỏ stem, có 9.537/10.000 lượt có giao và 9.515 lượt cùng dương ở hai fidelity trên toàn FOCUS. Trước bản bỏ nhãn, các số tương ứng là 10.000 và 4.405. Cả hai nhóm có mặt trong mọi lượt có giao. Không lượt nào có nhiều nghiệm hòa ở giá trị đối chứng cao nhất. Seed là 20261120.

Đây là phân rã mô tả sau C1-149 trên dữ liệu SonicMaster đã thấy khi huấn luyện. Các bài có giọng góp đủ bảy biến thể mỗi bài, còn nhóm nhạc cụ góp 21 biến thể đơn đủ điều kiện. Hai nhóm khác nhau cả về giọng lẫn cơ cấu lỗi.
