Ở cùng chất lượng bản phối với prompt-vocal w=0,50, blend X/S thu hẹp từ 7,84% đến 9,74% phần sai khác giọng của S vượt sàn, tùy bộ tách. Đây là mức phục hồi của đối chứng trên 17 nguồn vocal/119 cặp DEV_FIT thuộc danh mục huấn luyện của SonicMaster. Điểm giọng của prompt-vocal đang được đo riêng.

| Bộ tách | Khoảng cách giọng của S tới C | Khoảng cách của blend tới C | Phần sai khác vượt sàn mà blend thu hẹp [CI95 có điều kiện] |
|---|---:|---:|---:|
| HTDemucs | 1,01665 | 0,97143 | 7,84% [1,96% đến 13,70%] |
| SCNet-small | 1,01851 | 0,96437 | 9,29% [3,37% đến 15,86%] |
| Mel-Band RoFormer | 1,01129 | 0,95552 | 9,74% [3,79% đến 16,58%] |

PQ bản phối của prompt-vocal trên panel này là 7,16587. Đường blend 16 mức có một nghiệm trung bình ở α=0,24284. C3 lấy trung bình bảy biến thể trong mỗi nguồn, rồi lấy lại cùng 17 nguồn trong từng lượt với seed 20261120. Có 9.950/10.000 lượt khớp PQ và 50 lượt thiếu giao. Trong mỗi lượt có giao, mỗi bộ tách dùng nghiệm cho khoảng cách blend tới stem sạch nhỏ nhất. Các CI95 dùng 9.950 lượt đó, với mẫu số dương ở cả ba bộ tách. Đại lượng phục hồi bằng phần giảm khoảng cách so với S chia cho khoảng cách từ S đến sàn.

C3 dựng lại kết quả từ các bản ghi theo biến thể và kiểm bằng bảng theo nguồn đã giao. Cả ba hàng K4 đều MATCH, với sai khác tuyệt đối lớn nhất dưới 1,9 × 10⁻¹⁴. Các lượt lấy mẫu và khoảng cách đối chứng tương ứng được lưu ở Kaggle để ghép với phép đo ứng viên. [Khoảng cách, sàn, tử số và CI95](frozen_vocal_controls.csv)
