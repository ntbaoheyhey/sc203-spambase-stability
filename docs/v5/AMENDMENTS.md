# Điều chỉnh quy trình SC203 v5

## A1 — tiếp tục liên tục và khôi phục sau gián đoạn

Ngày 2026-11-06, sau khi xem kết quả B0 và CP1, người dùng làm rõ yêu cầu làm việc liên tục vì họ có thể ít theo dõi chat. Lịch hằng giờ được dùng để khôi phục công việc nếu phiên bị ngắt do nguyên nhân khách quan.

Chỉ dẫn mới này thay thế yêu cầu đợi câu duyệt thủ công tại CP1, CP2 và CP3. Agent ghi kết quả và bằng chứng kiểm chứng của mỗi checkpoint vào `docs/v5/CHECKPOINTS.md`, sau đó tiếp tục bước kế tiếp trong phạm vi đã được giao. CP1 đã hoàn tất và kiểm chứng ở commit `d9f6fe4`. B1 được bắt đầu theo chỉ dẫn mới.

Tiền đăng ký khoa học được tham chiếu bằng SHA256 `d523f6fd15bb4a21b8bb4543fb127654d41e0cc9ae2c9ee7152e488991177151`. Các lựa chọn cấu hình vẫn chỉ dùng validation. Held-out được chấm sau khi khóa cấu hình ở CP3. Trần 12 T4-giờ, điều kiện dữ liệu disjoint và quy tắc báo thiếu capability tiếp tục áp dụng. Khi cần thay đổi thiết kế khoa học hoặc vượt ngân sách, agent ghi blocker và cần quyết định của người dùng.

Lịch `sc203-v5-nh-c-ti-p-t-c-m-i-gi` đã được cập nhật để gửi yêu cầu tiếp tục làm việc vào đúng chat mỗi giờ. Mỗi lượt khôi phục kiểm tra tiến trình và receipt trước khi chạy, tiếp tục từ trạng thái đã lưu và tuân theo chỉ dẫn mới nhất của người dùng.

## A2 — môi trường metric B1 và kiểm tương thích

Ngày 2026-11-06, trước khi chấm metric B1, chuẩn bị wheelhouse Linux trên Kaggle CPU riêng tư. B1 ghim LAION CLAP 1.1.7 và Audiobox Aesthetics 0.0.4. Phụ thuộc của Audiobox yêu cầu safetensors 0.5.3, nên môi trường B1 dùng phiên bản này thay cho 0.4.5 ở B0. Torch 2.8.0+cu126, NumPy 1.26.4, SciPy 1.14.1, librosa 0.11.0 và scikit-image 0.25.2 được ghim như B0. Hash mọi wheel, checkpoint và tokenizer được khóa trước khi chấm. B1 phải đối chiếu bit-exact waveform baseline trên 32 nguồn trùng với B0 để kiểm ảnh hưởng của môi trường.

Đo thời gian CUDA của các lần gọi transformer trong inference baseline B1 bằng event hooks để dự toán B2. Mọi dự toán phải nêu giả định về scaling, thiết bị và phần chi phí chưa tính. Đường tính waveform tiếp tục dùng adapter frozen đã khóa.
