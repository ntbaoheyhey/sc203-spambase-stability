Bảng dùng cùng stem giọng gốc V để đo đầu vào lỗi, bản sạch, bản sạch qua codec và bản phục hồi SonicMaster.

| Bộ tách | X | C | Cv | S | Cv − C [CI95] | S − X [CI95] | Bài / biến thể đủ bốn phiên bản |
|---|---:|---:|---:|---:|---:|---:|---:|
| HTDemucs | +0,94020 | +0,42919 | +0,76383 | +1,04365 | +0,33464 [+0,29500 đến +0,37199] | +0,10345 [+0,05571 đến +0,15037] | 38 / 152 |
| SCNet-small | +0,92044 | +0,37658 | +0,73360 | +1,01921 | +0,35702 [+0,31333 đến +0,39769] | +0,09877 [+0,04918 đến +0,14572] | 38 / 152 |
| Mel-Band RoFormer | +0,92315 | +0,37506 | +0,78223 | +1,04185 | +0,40717 [+0,34606 đến +0,47049] | +0,11870 [+0,06493 đến +0,17092] | 38 / 152 |

Hiệu dương nghĩa là phiên bản sau xa V hơn. C và Cv có một phép đo gốc cho mỗi bài và bộ tách. Cả sáu cột dùng cùng các bài, trọng số và lượt lấy mẫu. Bảng gộp chỉ dùng bài đủ bốn phiên bản ở cả bốn lỗi. Bảng từng biến thể ghi lý do loại và các hàng có V dưới ngưỡng. Stem của Hop Along – Sister Cities có lẫn tiếng nhạc cụ. [Độ phủ, CI95 và kết quả từng lỗi](localisation.csv) · [Khoảng cách từng biến thể](per_variant.csv)

Phân tích chính cân đều bài. Phép nhạy cân đều nghệ sĩ và giữ các bài của mỗi nghệ sĩ cùng nhau. Dùng 10.000 lượt, seed 20261120. Tập MedleyDB này nằm trong phần train của MUSDB18-HQ. Các bản HTDemucs và SCNet-small đã khóa có MUSDB trong dữ liệu huấn luyện được công bố. [Các hàng thiếu hoặc có V dưới ngưỡng](missing.csv) · [Các ref điểm gốc](result.json)
