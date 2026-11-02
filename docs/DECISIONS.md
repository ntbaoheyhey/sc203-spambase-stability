# Quyết định của dự án MSR

| Ngày | Quyết định | Lý do và bằng chứng |
|---|---|---|
| 2026-11-01 | Dừng đề tài Spambase, chuyển repo làm việc sang MSR | Yêu cầu của chủ repo; lịch sử lưu bằng archive/spambase-v1 |
| 2026-11-01 | Lưu main trước mọi xóa file cũ | Tag trỏ commit f6259bd534db1cc3d2d3e46923162878c1befc55; inventory 187 file |
| 2026-11-01 | Chỉ làm nhánh restructure-msr và mở PR | Main chờ chủ repo review/merge; không đổi quyền hoặc bảo vệ nhánh |
| 2026-11-01 | Giữ checkpoint và dữ liệu pilot | Không train, không chọn lại mẫu/metric/đầu ra để tăng điểm |
| 2026-11-01 | Đưa kết quả validation âm vào tóm tắt và kết luận | Mean −1,30 dB, 4/12 tăng; 215_DT0 −11,4 dB |
| 2026-11-01 | Công khai giới hạn keyboards | RMS −102,3 dBFS, replay PCM giống hệt; thiếu target keyboards |
| 2026-11-01 | CI chỉ dùng CPU | 12 test số học/audio không cần trọng số hay dữ liệu tải thêm |

Chỉ cập nhật trạng thái đã chạy khi có log. Notebook GPU chưa chạy, chưa có đánh giá nghe có hệ thống. Việc đổi slug GitHub chỉ đề xuất trong PR cho chủ repo tự quyết định.

| 2026-11-02 | Nhánh mới research-v2 theo yêu cầu mới nhất | Thay quy định nhánh restructure-msr trước đó; main không đổi |
| 2026-11-02 | Commit đăng ký trước 08a689b, chưa mở xác nhận | Thiếu song ID và chỉ 16 vocals streaming có target |
| 2026-11-02 | Chỉ phân tích hồi cứu với proxy-label | Không gọi CI proxy là theo bài; không fit gate bằng test |
