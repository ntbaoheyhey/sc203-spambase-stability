# Kiểm tra keyboards trong demo

- Input: clip `nb_Vocals_054`, 10 giây stereo 44,1 kHz.
- Kiểm tra đường gọi: `keyboards` → `key_mss.pth`; khớp `ans.py` của upstream. Cấu hình `roformer_key_frozenall` ánh xạ head `key` sang chỉ số 5 trong script chuyển trọng số. Không đổi checkpoint.
- RMS: **−102,3094 dBFS**; peak: **0,0001263186**. Stem gần im lặng ở biên độ gốc. Khi khuếch đại riêng, cặn tín hiệu rất nhỏ có thể bị nghe như nhiễu; đây không phải đánh giá nghe đã thực hiện.
- Chạy lại đúng nhánh denoise → key_mss, CPU fp32, chunk 5 giây, 50% overlap, 2 threads: các mẫu PCM **giống hệt**, max absolute difference = 0. SHA256 của toàn file WAV khác do phần bao gói/header; không gọi hai file giống hệt theo byte.
- Tương quan với `mixture − tổng bảy stem còn lại`: **−0,0803**. Tương quan tuyệt đối lớn nhất với từng stem khác khoảng **0,1092**. Không có bằng chứng ở các phép đo này cho việc keyboards là bản sao trực tiếp của stem khác/phần dư. Các phép đo không xác nhận danh tính nhạc cụ.
- Không có target keyboards cho cặp demo đã tải. Chưa phân biệt được trường hợp nhạc cụ vắng mặt với lỗi bỏ sót của mô hình. **Chất lượng keyboards chưa được xác nhận; giới hạn chưa được giải quyết.**
- Giữ nguyên tám WAV demo. Không tăng gain, không khử nhiễu bổ sung, không thay stem. Chưa nghe đánh giá có hệ thống, chưa chạy GPU hoặc train mạng mới.

Số liệu chẩn đoán: `results/review/keyboards_diagnostics.json`. Log chạy lại: `results/review/keyboards_recheck.log`.
