Lô s001 gồm 5/40 bài và 20/160 biến thể đăng ký.

Bảng dùng cùng stem giọng gốc V để đo đầu vào lỗi, bản sạch, bản sạch qua codec và bản phục hồi SonicMaster.

| Bộ tách | X | C | Cv | S | Cv − C [CI95] | S − X [CI95] | Bài / biến thể đủ bốn phiên bản |
|---|---:|---:|---:|---:|---:|---:|---:|
| HTDemucs | +0,90572 | +0,45963 | +0,85641 | +1,08117 | +0,39678 [+0,35339 đến +0,44091] | +0,17545 [+0,09546 đến +0,26429] | 5 / 20 |
| SCNet-small | +0,87051 | +0,39011 | +0,82146 | +1,03962 | +0,43134 [+0,38309 đến +0,49213] | +0,16911 [+0,09570 đến +0,26337] | 5 / 20 |
| Mel-Band RoFormer | +0,88174 | +0,37553 | +0,93953 | +1,10237 | +0,56399 [+0,42092 đến +0,79995] | +0,22063 [+0,10840 đến +0,37005] | 5 / 20 |

Hiệu dương nghĩa là phiên bản sau xa V hơn. C và Cv có một phép đo gốc cho mỗi bài và bộ tách. Cả sáu cột dùng cùng các bài, trọng số và lượt lấy mẫu. Bảng gộp chỉ dùng bài đủ bốn phiên bản ở cả bốn lỗi. Bảng từng biến thể ghi lý do loại và các hàng có V dưới ngưỡng. Stem của Hop Along – Sister Cities có lẫn tiếng nhạc cụ. [Độ phủ, CI95 và kết quả từng lỗi](localisation.csv) · [Khoảng cách từng biến thể](per_variant.csv)

Phân tích chính cân đều bài. Phép nhạy cân đều nghệ sĩ và giữ các bài của mỗi nghệ sĩ cùng nhau. Dùng 10.000 lượt, seed 20261120. Tập MedleyDB này nằm trong phần train của MUSDB18-HQ. Các bản HTDemucs và SCNet-small đã khóa có MUSDB trong dữ liệu huấn luyện được công bố. [Các hàng thiếu hoặc có V dưới ngưỡng](missing.csv) · [Các ref điểm gốc](result.json)
