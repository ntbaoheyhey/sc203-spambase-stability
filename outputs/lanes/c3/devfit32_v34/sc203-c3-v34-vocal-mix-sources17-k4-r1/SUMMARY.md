Trên 17 bài có giọng của DEV_FIT32, bản đầy đủ ở w=0,50 cải thiện đồng thời hai chỉ số bản phối và ba chỉ số giọng trên 14 bài so với bản bỏ stem, 3 bài so với bản bỏ nhãn và 2 bài trước cả hai đối chứng. C3 đã tính lại đúng ba hàng C2-171 từ bốn batch PQ/fast và hai batch khoảng cách gốc. [Số bài, danh sách nguồn, trọng số và CI95](frozen_vocal_mix_source_counts_k4.csv)

| Đối chứng tại PQ bản phối 7,16587 | Bài đạt / 17 | Tỷ lệ | CI95 có điều kiện | Lượt có giao / 10.000 |
|---|---:|---:|---:|---:|
| Bỏ stem, giữ nhãn | 14/17 | 82,4% | 58,8% đến 94,1% | 9.751 |
| Bỏ nhãn, giữ stem | 3/17 | 17,6% | 0,0% đến 41,2% | 10.000 |
| Thắng cả hai trên cùng bài | 2/17 | 11,8% | 0,0% đến 41,2% | 9.751 |

Một bài đạt khi Mel-SSIM và Multi-Mel-SNR của bản phối cùng tăng, đồng thời khoảng cách tới giọng sạch giảm theo HTDemucs, SCNet-small và Mel-Band RoFormer. Hai bài đạt trước cả hai đối chứng có mã `1707899` và `1810489`. Ở ước lượng điểm, cả năm chỉ số cùng chọn w=0,40423 cho bản bỏ stem và w=0,52385 cho bản bỏ nhãn. Cả 34 cờ theo bài và các trọng số đều khớp bảng C2 ở `782362dc65`.

C3 lấy trung bình bảy biến thể của mỗi bài trước khi lấy lại 17 bài có hoàn lại, dùng seed 20261120. Từng lượt tính lại PQ đích của bản đầy đủ và chọn w mạnh nhất riêng cho từng chỉ số, ưu tiên w thấp nhất khi hòa. Một bài xuất hiện nhiều lần được đếm từng lần. Khoảng của hàng cuối dùng các lượt mà cả hai đường đối chứng đều giao PQ đích. Cả 17 bài đều thuộc danh mục SonicMaster đã thấy khi huấn luyện.
