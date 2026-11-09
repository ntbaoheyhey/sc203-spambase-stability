# Mở bộ nghe B1 trên Mac

Bộ nghe đã qua QA kỹ thuật; chưa có dữ liệu người nghe. Dùng tai nghe, nơi yên tĩnh và trình duyệt desktop. Bản này chạy riêng trên máy, không phải một website công khai. Mỗi đoạn dài 10 giây; tổng thời gian hoàn thành cần đo qua pilot thật.

## Xem thử

Trong Terminal tại thư mục worktree `research-v5-panel`, chạy:

```sh
python3 scripts/v16/start_listening.py
```

Script kiểm lại hash của toàn bộ bản giao trước khi mở. Sau đó mở [hai mục tập nghe](http://127.0.0.1:8766/?config=sc203_training_vi.yaml). Chế độ mặc định chỉ xem thử, không lưu điểm. Nhấn Ctrl+C trong Terminal để dừng.

## Thu điểm thật khi tổ chức pilot

Dừng preview, rồi chạy:

```sh
python3 scripts/v16/start_listening.py --collect
```

Trình tự cho một người:

1. Làm [2 mục tập nghe](http://127.0.0.1:8766/?config=sc203_training_vi.yaml) để hiểu Reference và cách chấm. Đặt âm lượng tai nghe thoải mái, giữ nguyên trong các mục.
2. Làm [block 1, 12 mục](http://127.0.0.1:8766/?config=sc203_block1_vi.yaml), nghỉ, rồi [block 2, 12 mục](http://127.0.0.1:8766/?config=sc203_block2_vi.yaml). Người tổ chức có thể đổi thứ tự hai block giữa người nghe và ghi lại thứ tự.
3. [7 mục thăm dò](http://127.0.0.1:8766/?config=sc203_exploratory_vi.yaml) là block riêng, chỉ làm thêm nếu còn thoải mái. Không gộp vào 24 mục chính.
4. Ở cuối mỗi block, hoàn tất thao tác gửi kết quả. Nếu trình duyệt báo lỗi, giữ nguyên trang và kiểm Terminal; không coi một block đã lưu chỉ vì đã chấm xong các mục. Không tự tạo điểm thay cho phần còn thiếu.

Đổi hậu tố `_vi.yaml` thành `_en.yaml` trong địa chỉ nếu muốn câu hỏi bổ sung bằng tiếng Anh. Các nhãn Play/Reference và thang chất lượng của webMUSHRA vẫn bằng tiếng Anh trong cả hai cấu hình.

Trả lời hai câu bổ sung cho từng điều kiện: lỗi giọng hát và độ rõ tiếng gõ/trống. Khi không có giọng/tiếng gõ, hoặc không đánh giá được, chọn đúng mục đó; không nhập điểm 0 thay cho “không áp dụng”. Số điều kiện bên dưới tương ứng phần phát nhạc phía trên, không phải tên phương pháp.

Điểm ẩn danh lưu dưới `outputs/v16_20261108T162135Z/local-only/listening-kit-v3/responses/`; mapping phương pháp nằm trong `admin/`, không được phục vụ qua web. Giữ các file JSON gốc để phân tích. Không mở mapping cho người nghe. Nếu cần liên kết các block của cùng một người khi phân tích, người tổ chức giữ sổ riêng với mã ẩn danh và thời điểm/block; ứng dụng không thu danh tính và không tự nối UUID giữa các block. Các file synthetic QA ở thư mục khác, không phải dữ liệu người nghe.

Pilot 3–5 người là bước kiểm cách dùng và độ dài phiên, không đủ tự nó chứng minh B1 vượt SonicMaster. Ghi phản hồi về câu hỏi khó hiểu, lỗi phát, mệt và thời lượng từng block. Người dùng tự mời người nghe; số người của nghiên cứu chính chưa được khóa. Cần quyết định cỡ mẫu và thủ tục nghiên cứu với TA trước khi gọi là đánh giá xác nhận.

## Giới hạn và khả năng kiểm lại

Lệnh `python3 scripts/v16/start_listening.py --verify-only` kiểm bản giao mà không mở server. Audio dùng cho nghe được cân loudness; không dùng phiên này để đánh giá khả năng sửa mức âm lượng tuyệt đối. 26 mục train dùng CPU, 7 mục thăm dò dùng GPU; giữ thông tin thiết bị và block riêng khi báo cáo. QA hiện hành: [delivery-qa.json](delivery-qa.json).
