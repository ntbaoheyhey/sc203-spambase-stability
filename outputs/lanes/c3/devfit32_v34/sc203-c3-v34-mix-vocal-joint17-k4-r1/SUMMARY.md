E3 ở w=0,25 cải thiện đồng thời fidelity bản phối và độ gần của stem giọng với stem sạch trong **8.812/10.000** lượt bootstrap ghép theo nguồn trên 17 nguồn có giọng/119 cặp DEV_FIT. Các bản nhạc này thuộc danh mục huấn luyện của SonicMaster. [Bảng K4](mix_vocal_joint_k4.csv)

| Kết quả trên cùng lượt nguồn | Số lượt / 10.000 |
|---|---:|
| Cả bản phối và giọng cùng đạt | 8.812 |
| Chỉ bản phối đạt | 2 |
| Chỉ giọng đạt | 430 |
| Cả hai đều không đạt | 756 |

Bản phối đạt khi cả Mel-SSIM và Multi-Mel-SNR của E3 cao hơn cả blend cùng PQ lẫn DFT0 cố định ở w=1. Giọng đạt khi stem E3 gần stem sạch hơn blend cùng PQ theo cả HTDemucs, SCNet-small và Mel-Band RoFormer. Mỗi chỉ số so với giá trị blend tốt nhất cho chỉ số đó qua mọi nghiệm trên lưới 16 mức.

Hai phép đo có giao PQ trên cùng 9.282 lượt. 718 lượt còn lại thiếu giao ở cả hai phép đo, đều nằm trong ô cuối. Hai tổng biên là 8.814 lượt đạt ở bản phối và 9.242 lượt đạt ở giọng. [Mốc bản phối](../sc203-c3-v34-operating-e3-fit-vocal-r1/operating_points.csv) · [Mốc ba separator](../sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv)

**K4 đạt cho số đếm mô tả trong báo cáo thầy.** C3 ghép điểm gốc theo biến thể, bình quân bảy biến thể trong mỗi nguồn và dùng chung 10.000 lượt PCG64 với seed 20261120. Cách tính lại dùng hai thuật toán tìm giao và hai cách tính trung bình nguồn. Chúng khớp từng lượt về kết quả chung của bốn phép so bản phối, kết quả chung của ba separator và độ phủ PQ, với 0 lượt khác kết quả.
