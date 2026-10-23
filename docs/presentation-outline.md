# Nội dung trình bày nhóm — 6 phần

## 1. Vấn đề
Thay đổi mẫu dữ liệu có làm thay đổi tập đặc trưng? Giới thiệu Nogueira et al. 2018 và mục tiêu đối chiếu Figure 12(a).

## 2. Dữ liệu và giả thuyết
Spambase: 4.601 email, 57 đặc trưng. Giả thuyết: Stability Selection ổn định hơn LASSO. Không dùng LLM.

## 3. Thiết kế
100 bootstrap bên ngoài; CV 10-fold cho LASSO; 100 lần lấy nửa mẫu bên trong SS. Sáu cấu hình ngưỡng × q. Phân biệt hai vòng lấy mẫu.

## 4. Kết quả
Dùng `results/full/comparison.png`. LASSO stability=0.5135. Cả sáu cấu hình Stability Selection có ước lượng độ ổn định cao hơn LASSO. Trình bày CI và số đặc trưng; không nói có ý nghĩa thống kê khi chưa kiểm định.

## 5. Kiểm chứng và sai khác
Hàm nhóm khớp hàm tác giả <10⁻⁸; kết quả tái tạo được. Script gốc Housing, nhóm điều chỉnh binomial cho Spambase. Điểm tham khảo trên hình chỉ là ước lượng.

## 6. Kết luận và hướng tiếp
Nêu kết quả trong phạm vi một dataset. Stability không thay thế accuracy. Đề xuất mở rộng riêng sau khi giảng viên xác nhận baseline.
