# Đóng góp cho SC203 Music Source Restoration

Đọc README, docs/PREREGISTRATION.md, docs/TEAM.md và docs/DECISIONS.md trước khi nhận việc. Mỗi việc có issue hoặc mục kế hoạch, người phụ trách, đầu ra và người review. Vai trò trong tài liệu không phải thay đổi quyền GitHub.

## Nhánh và PR

- Main là mốc đã review. Không push thẳng main.
- Tạo nhánh riêng cho từng việc; nhánh chuyển cấu trúc hiện tại là `research-v2`.
- PR mô tả vấn đề, thay đổi cuối cùng, lệnh đã chạy, kết quả thật và phần chưa chạy. Đính kèm file ID/run config khi thảo luận số liệu.
- Chỉ chủ repo hoặc thành viên được phép tự quyết định merge. Không tự mời người, đổi quyền, bật branch protection hoặc đổi tên repo qua tác vụ này.

## Bảo toàn thực nghiệm

Giữ nguyên checkpoint và pilot gốc. Không chỉnh seed, ngưỡng, gain, audio hoặc chọn lại mẫu để làm đẹp điểm. Thí nghiệm mới phải có output mới và protocol ghi trước; không ghi đè results/pilot_test, results/pilot_validation hoặc demo gốc. Kết quả âm cũng phải được báo cáo. Validation trung bình full−base là −1,30 dB, 4/12 clip tăng.

## Kiểm tra

```bash
make test
make reproduce
```

Đó là unit tests CPU và kiểm tra dữ liệu đã lưu; không được gọi là chạy lại toàn bộ neural inference hay kiểm thử GPU. Nếu sửa notebook, kiểm tra cú pháp và nói rõ chưa chạy GPU khi chưa có log.

## Trao đổi và sử dụng AI

Dùng issue để ghi câu hỏi hoặc phân tích lỗi; PR để review thay đổi; docs/DECISIONS.md để chốt quyết định có lý do và bằng chứng. Không tạo giả đóng góp hay ghi tên người khác đã làm khi chưa xác nhận. AI có thể hỗ trợ code/tài liệu; người phụ trách kiểm tra số liệu và giải thích phần nộp. Không đăng secrets, thông tin tài khoản, đường dẫn cá nhân hoặc dữ liệu ngoài phạm vi cho phép.
