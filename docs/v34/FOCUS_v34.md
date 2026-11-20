C1 đã viết trước năm tiêu chí chọn FOCUS, trước khi đọc thẻ AT1 và bảng baseline theo loại của DEV_FIT32.

# Tập FOCUS v34

**Trạng thái:** ĐÃ GHI TIÊU CHÍ TRƯỚC KHI CHỌN.

1. **SonicMaster còn yếu.** Trên cùng nguồn, dùng khoảng cách giữa S và C qua độ hụt Mel-SSIM (1 − Mel-SSIM) và LSD. Khoảng cách lớn ở cả hai thước đo làm tăng ưu tiên. Đọc thêm chênh lệch Multi-Mel-SNR giữa các đầu ra cùng so với C. SNR khi sai số bằng 0 không cho một mốc hữu hạn để trừ.
2. **Phần lỗi có thể đến từ VAE.** So khoảng cách đến C của vòng mã hóa sạch D(E(C)) với khoảng cách S đến C trên cùng nguồn. Chỉ báo tỷ số khi mẫu số dương. Tỷ số mô tả độ lớn, không phân rã nguyên nhân. Nếu arm do C3 giao là Cv_FLOAT = D(E(X)), ghi đúng tên, đối chiếu thêm X và dùng Phase R để chỉ rõ phần quy nguyên nhân còn chưa xác định.
3. **Thông tin còn trong X.** Ưu tiên gain, bộ lọc có đáp ứng khác 0, nén đơn điệu ngoài vùng bão hòa hoặc phép trộn stereo đủ hạng. Cũng xét các loại mà X gần C hơn S. Đối chiếu với phép sinh thực tế để nhận diện xóa dải tần, mất kênh, clipping và tham số chưa biết.
4. **Liên hệ giọng hát.** Với từng loại, nêu cơ chế có thể đổi âm sắc, mức giọng so với nền hoặc tạo méo tiếng. Robot, chìm và rè là câu hỏi của nhóm. Panel vocal dùng nhãn nguồn upstream.
5. **Số nguồn.** Đếm source ID riêng có ít nhất một biến thể chỉ mang loại lỗi đó trong DEV_FIT32, DEV_GATE và CONFIRM. Báo cả ba số. Tối thiểu ba nguồn thăm dò để tránh chọn một trường hợp cá biệt, và phải có nguồn ở cả hai tập sau. Cỡ mẫu đủ cho suy luận G1 được xét riêng bằng E0.

Trong số loại đủ nguồn, chọn 3–5 loại có bằng chứng cho các tiêu chí trên. Khi hai loại có căn cứ tương đương, ưu tiên loại phủ nhiều nguồn hơn, sau đó ưu tiên cơ chế khác nhau. Phân biệt bằng chứng đo theo loại, tính khả nghịch có điều kiện và bằng chứng VAE toàn tập từ Phase R. Quần thể G1 là hợp các nguồn FOCUS và nguồn vocal, mỗi nguồn chỉ có một trọng số. Chỉ đọc nhãn manifest của DEV_GATE và CONFIRM để đếm. Outcome từ các tập đó, test60, OFFICIAL và bảng IAD theo loại nằm ngoài dữ liệu chọn FOCUS.
