# Collector tiếp tục sau lỗi đọc API

Collector C4 trước đây thoát khi một lần đọc status hoặc output thất bại; r4 đã gặp HTTPError. Bản sửa lấy cách tổ chức đã dùng tại C3 `75b972039a`: mỗi status chạy trong process riêng để không dùng lẫn trạng thái xác thực Kaggle giữa các tài khoản, với giới hạn 120 giây cho status và 900 giây cho collect.

Chỉ chế độ `--collect-only` giữ job chưa đọc được là unknown, ghi `deferred_reads`, tiếp tục job khác và đọc lại ở vòng sau. Không suy ra COMPLETE, không viết trạng thái giả và không gửi lại job. Nếu collection dở, giữ các tệp nhỏ và chưa ghi `end_utc` cho tới khi collect thành công. Chế độ có admission vẫn dừng khi không biết trạng thái. STOP và kiểm prefix/đĩa vẫn ở đầu mỗi vòng, ngoài phần khôi phục đọc.

Năm kiểm tra stdlib với metadata giả đã PASS: giữ nguyên manifest khi status lỗi; thu job khác; giữ collection dở; admission không chạy tiếp sau trạng thái unknown; STOP vẫn dừng; status dùng process và timeout riêng, log không đưa các trường nhạy cảm ra ngoài. Các kiểm tra không gọi Kaggle, không đọc audio/tensor và không chạy phép tính khoa học. `guards.py`, `job_c4.py`, các nguồn training/render và bằng chứng 21 controls không đổi.

Nguồn sửa: `scripts/lanes/c4/dispatch_c4.py`; kiểm tra: `tests/lanes/c4/test_dispatch_read_recovery.py`. Chỉ thay dispatcher C4 sau commit/push, đối soát exact ref đang chạy và xác nhận không còn dispatcher cũ giữ lock. Mô tả PID/log hiện hành nằm trong `.qa/c4/dispatcher.json`.
