Lô s001 gồm 5/40 bài và 20/160 biến thể đăng ký.

Bảng dùng cùng stem giọng gốc V để đo đầu vào lỗi, bản sạch, bản sạch qua codec và bản phục hồi SonicMaster.

| Bộ tách | X | C | Cv | S | Cv − C [CI95] | S − X [CI95] | Bài / biến thể đủ bốn phiên bản |
|---|---:|---:|---:|---:|---:|---:|---:|
| HTDemucs | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | 0 / 0 |
| SCNet-small | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | 0 / 0 |
| Mel-Band RoFormer | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | chưa ước lượng | 0 / 0 |

Hiệu dương nghĩa là phiên bản sau xa V hơn. C và Cv có một phép đo gốc cho mỗi bài và bộ tách. Cả sáu cột dùng cùng các bài, trọng số và lượt lấy mẫu. Bảng gộp chỉ dùng bài đủ bốn phiên bản ở cả bốn lỗi. Bảng từng biến thể ghi lý do loại và các hàng có V dưới ngưỡng. Stem của Hop Along – Sister Cities có lẫn tiếng nhạc cụ. [Độ phủ, CI95 và kết quả từng lỗi](localisation.csv) · [Khoảng cách từng biến thể](per_variant.csv)

Phân tích chính cân đều bài. Phép nhạy cân đều nghệ sĩ và giữ các bài của mỗi nghệ sĩ cùng nhau. Dùng 10.000 lượt, seed 20261120. Tập MedleyDB này nằm trong phần train của MUSDB18-HQ. Các bản HTDemucs và SCNet-small đã khóa có MUSDB trong dữ liệu huấn luyện được công bố. [Các hàng thiếu hoặc có V dưới ngưỡng](missing.csv) · [Các ref điểm gốc](result.json)
