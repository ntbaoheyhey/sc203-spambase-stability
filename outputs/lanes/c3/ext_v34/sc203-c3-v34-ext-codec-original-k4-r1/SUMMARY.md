Với cả ba bộ tách, giọng tách sau vòng codec sạch của SonicMaster xa stem thu gốc hơn về trung bình.

Mỗi hiệu lấy khoảng cách v29 tới stem giọng thu gốc sau codec trừ khoảng cách trước codec. Dấu dương nghĩa là xa stem gốc hơn. Mỗi bộ tách nhận cùng 1.320.960 khung stereo đầu ở 44,1 kHz của hai bản, tại cùng mốc thời gian và gain.

| Bộ tách | Bài ghép / nghệ sĩ | Cân đều bài [CI95] | Cân đều nghệ sĩ [CI95] | Thay đổi do cân theo nghệ sĩ |
|---|---:|---:|---:|---:|
| HTDemucs | 38 / 30 | +0,33464 [+0,29500 đến +0,37199] | +0,34141 [+0,29311 đến +0,38756] | +0,00676 |
| SCNet-small | 38 / 30 | +0,35702 [+0,31333 đến +0,39769] | +0,36659 [+0,31285 đến +0,41761] | +0,00956 |
| Mel-Band RoFormer | 38 / 30 | +0,40717 [+0,34606 đến +0,47049] | +0,41517 [+0,33755 đến +0,49286] | +0,00800 |

Trong 40 đoạn đăng ký, 38 đoạn có năng lượng giọng đạt ngưỡng 10⁻¹⁰. Các đoạn dưới ngưỡng gồm Alexander Ross - Goodbye Bolero và Meaxic - You Listen. Stem giọng của Hop Along – Sister Cities có lẫn tiếng nhạc cụ. [Khoảng cách, độ phủ và lý do theo bài](distances_k4.csv)

CI95 mô tả dùng 10.000 lượt lấy lại bài ghép, seed 20261120. Phép nhạy tính trung bình trong từng tên ghi công rồi lấy lại các tên với xác suất bằng nhau, giữ cả nhóm bài. C3 tính lại khoảng cách từ các stem FLOAT đã lưu và V gốc trên Kaggle, rồi tính độc lập sáu trung bình và CI95. [Đối chiếu sáu hiệu](effects_k4.csv) · [Khoảng cách GPU](../sc203-c3-v34-ext-codec-vocal40-r1/distances.csv)

Các đoạn thuộc phần train của MUSDB18-HQ. HTDemucs và SCNet-small có MUSDB trong dữ liệu huấn luyện được công bố. Kết quả mô tả vòng codec sạch trên panel MedleyDB này. [Ghi chú dữ liệu huấn luyện của từng bộ tách](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/19f392051bee87657b3957bb9a423aa85f899e12/docs/lanes/c1/learn/ext_original_vocal_v35.md)
