# D.5 — phạm vi nhãn vocal

Chưa tìm được nhãn người nghe robot/chìm/rè có phạm vi được phép đọc; chưa có AUC thực nghiệm. Hai tài liệu đã kiểm, `docs/v24/VOCAL_LABELS.md` và `docs/v25/T6_VOCAL_LABELS.md` của C1, mô tả nhãn hiện diện vocal do HTDemucs/quy tắc năng lượng, không phải nhãn lỗi của người nghe. CSV được chúng dẫn có cả nguồn test nên C3 chưa mở. Chỉ dùng nhận định về loại nhãn, không dùng bảng test để lựa chọn D1.

C3-036 xin C1 locator REVIEW_4/msr-rescope và scope đọc nhãn ngày16/11. Khi có quyền cho tập phù hợp, khóa định nghĩa positive robot và split theo nguồn trước metric; tính AUC cùng CI bootstrap nguồn, báo missingness, không dùng label đó để chọn method trên test. Nếu không có nhãn phù hợp, báo thiếu kiểm định nhãn người và chỉ chạy controlled distortion trên DEV_FIT.

Controlled tests dự kiến: vocal gain attenuation, nhiễu định lượng và biến đổi thời gian/phổ trên stem tham chiếu đã pin, giữ mixture và thay đổi nhiều mức trước outcomes. Không gọi hiệu ứng nhân tạo là robot ground truth. Tách C và output bằng cùng separator tạo pseudo-reference có shared bias; EQ vocal-range proxy chỉ đo cân bằng phổ, không chứng minh độ tự nhiên giọng. Bộ type controls23/23 hiện tại không thay được kiểm định này.

C1-048 ngày 20/11 xác nhận inventory tài liệu SC203 chưa tìm thấy locator REVIEW_4/msr-rescope. Chưa có phép đọc human quality labels hoặc CSV test outcomes. Vì vậy nhánh AUC theo nhãn người hiện thiếu bằng chứng; tiếp tục controlled tests, không suy nhãn từ vocal-presence hoặc mở test.
