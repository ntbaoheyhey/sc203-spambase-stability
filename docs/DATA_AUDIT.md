# Kiểm tra dữ liệu và thay đổi trong pilot

Ngày 1 tháng 11 năm 2026. Kiểm tra sau khi pipeline dừng ở cặp đầu tiên không khớp độ dài, trước khi tính điểm cho streaming.

Dataset card mô tả clip 10 giây. Tuy nhiên ba trong bốn mixture streaming được chọn (`str_Vocals_012`, `str_Vocals_006`, `str_Vocals_005`) có 480.256 mẫu ở 48 kHz; target có 480.000 mẫu. Phần chênh lệch là 256 mẫu, khoảng 5,33 ms. Cặp `str_Vocals_000` có độ dài bằng nhau.

Quy tắc sau audit: resample cả hai về 44,1 kHz; chỉ giữ prefix chung nếu độ lệch không vượt 10 ms. Nếu vượt ngưỡng thì dừng. Ghi `trimmed_mixture_samples` và `trimmed_target_samples` cho từng metric row. Không dịch waveform, không tối ưu gain và không tìm độ trễ theo target. Quy tắc áp dụng cho tất cả phương pháp như nhau. Cần thảo luận ảnh hưởng của căn chỉnh/codec trong giới hạn nghiên cứu; việc bỏ đuôi không sửa được độ trễ nội tại nếu có.

Các lượt thử đầu dừng sau bốn clip non-blind và nằm trong thư mục chẩn đoán; bảng báo cáo cuối chỉ lấy lượt chạy hoàn chỉnh được liên kết trong README. Sai khác độ dài này là một phát hiện thực tế khi tái lập, không phải cải tiến mô hình.
