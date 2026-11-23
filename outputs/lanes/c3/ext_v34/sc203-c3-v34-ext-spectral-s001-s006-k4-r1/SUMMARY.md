Lô s001, s002, s003, s004, s005, s006 gồm 30/40 bài và 120/160 biến thể đăng ký.

Phép so đặt H-C1 ở w=0,50 trước blend tại Audiobox PQ của chính H-C1 trên các hàng ghép đủ.

| Endpoint | Bài / biến thể | Nghệ sĩ | PQ đích | Hiệu thuận H-C1 [CI95] | Có giao / thiếu giao |
|---|---:|---:|---:|---:|---:|
| Mel-SSIM | 30 / 120 | 25 | +7,37324 | chưa có giao trên đường trung bình, CI có điều kiện [−0,15191 đến −0,07855] | 177 / 9823 |
| Multi-Mel-SNR (dB) | 30 / 120 | 25 | +7,37324 | chưa có giao trên đường trung bình, CI có điều kiện [−3,78760 đến −1,35817] | 177 / 9823 |
| HTDemucs | 5 / 20 | 5 | +6,90722 | chưa có giao trên đường trung bình, CI có điều kiện [−0,14979 đến −0,00632] | 865 / 9135 |
| SCNet-small | 5 / 20 | 5 | +6,90722 | chưa có giao trên đường trung bình, CI có điều kiện [−0,18533 đến −0,00488] | 865 / 9135 |
| Mel-Band RoFormer | 5 / 20 | 5 | +6,90722 | chưa có giao trên đường trung bình, CI có điều kiện [−0,13142 đến −0,02393] | 865 / 9135 |

Dấu dương nghĩa là H-C1 có fidelity bản phối cao hơn hoặc có giọng gần V hơn. Mỗi endpoint dùng nghiệm thuận lợi nhất cho blend. CI95 lấy các lượt có giao. Lượt thiếu giao vẫn nằm trong mẫu số tỷ lệ hiệu dương. [Mọi nghiệm, từng loại lỗi và độ nhạy theo nghệ sĩ](matched.csv) · [Tọa độ các arm](arm_coordinates.csv)

Phân tích chính cân đều bài. Phép nhạy cân đều nghệ sĩ và giữ các bài của mỗi nghệ sĩ cùng nhau. Dùng 10.000 lượt, seed 20261120. Tập MedleyDB này nằm trong phần train của MUSDB18-HQ. Các bản HTDemucs và SCNet-small đã khóa có MUSDB trong dữ liệu huấn luyện được công bố. [Các hàng thiếu hoặc có V dưới ngưỡng](missing.csv) · [Các ref điểm gốc](result.json)
