Lô s001, s002, s003, s004 gồm 20/40 bài và 80/160 biến thể đăng ký.

FAD-CLAP được tính trên các phân bố embedding của H-C1 và từng nút blend đã đo, cùng tham chiếu sạch C.

Đã tính 170 hàng ở các panel đủ embedding ghép. FAD nhỏ hơn biểu thị phân bố gần C hơn. Cột fad_minus_hc1 lấy FAD từng arm trừ FAD của H-C1 trên cùng lượt lấy lại cụm. [FAD, số bài và khoảng phân vị](fad.csv)

Phân tích chính cân đều bài. Phép nhạy cân đều nghệ sĩ và giữ các bài của mỗi nghệ sĩ cùng nhau. Dùng 10.000 lượt, seed 20261120. Tập MedleyDB này nằm trong phần train của MUSDB18-HQ. Các bản HTDemucs và SCNet-small đã khóa có MUSDB trong dữ liệu huấn luyện được công bố. [Các hàng thiếu hoặc có V dưới ngưỡng](missing.csv) · [Các ref điểm gốc](result.json)
