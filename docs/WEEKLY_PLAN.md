# Kế hoạch tuần cho Music Source Restoration

Lịch đề xuất từ ngày 1 tháng 11 năm 2026; đối chiếu hạn nộp thật của lớp. Không coi lịch là công việc đã chạy.

| Ngày | Việc | Phụ trách đề xuất | Đầu ra |
|---|---|---|---|
| 1 | Review PR chuyển cấu trúc, đọc kết quả âm và giới hạn | Bảo, cả nhóm | Danh sách phản hồi, quyết định merge của chủ repo |
| 2 | Chạy make test trên máy khác; kiểm tra notebook GPU nếu có runtime | Thảo Anh | Log mới, phiên bản, trạng thái GPU thật |
| 3 | Kiểm tra dữ liệu/nhãn và keyboards gần im lặng | Nhật, Thảo Anh | Audit với file ID; ghi rõ thiếu target |
| 4 | Chỉ mở rộng sau khi đủ mapping bài và manifest đăng ký trước | Bảo | Output riêng, manifest và số liệu đầy đủ |
| 5 | Phân tích theo điều kiện; không loại ca xấu | Nhật, Bảo | Bảng ghép cặp và giới hạn |
| 6 | Hoàn thiện báo cáo, tập trình bày và phản biện | Cả nhóm | Báo cáo đã review, ghi nhận phần chưa hiểu |
| 7 | Kiểm tra gói nộp và nộp theo yêu cầu lớp | Bảo, cả nhóm | Bản nộp và log kiểm tra |

Hiện tại chỉ có pilot CPU, không train mạng mới; notebook GPU chưa chạy. Validation full−base −1,30 dB, 4/12 clip tăng. Không đổi checkpoint hoặc hậu xử lý để làm đẹp kết quả. Nghe có hệ thống và xác nhận chất lượng keyboards vẫn là việc chưa hoàn tất.
