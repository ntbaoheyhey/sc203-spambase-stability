# Bắt đầu pilot nội bộ sớm nhất khi nhóm sẵn sàng

## Verified — phần đã sẵn sàng

Bộ `listening-kit-v3` đã qua kiểm audio, cấu hình, trình duyệt và phân tích synthetic. Archive nội bộ có 430 tệp đã kiểm hash, gồm 156 WAV cho 24 nguồn chính và 2 nguồn luyện tập. Chưa có phản hồi người nghe thật. Người dùng ưu tiên tổ chức sớm nhất có thể; chưa có người phụ trách hoặc khung giờ được xác nhận.

Pilot cần thiết để kiểm quy trình và ước lượng phương sai trước khi khóa cỡ mẫu nghiên cứu nghe chính. Không cần chờ R2 hoặc Apollo để chạy bộ hiện tại. Pilot không dùng để chọn lại mô hình hoặc chứng minh người nghe thích phương pháp nào hơn.

## Chuẩn bị một lần

1. Một thành viên nội bộ làm người phụ trách, hoàn thiện các mục còn trống trong [mẫu đồng ý](CONSENT_vi.md), giữ tài liệu đồng ý riêng khỏi điểm số. Dùng 3–5 người trong nhóm khi họ sẵn sàng; chưa gửi lời mời hoặc đặt lịch trong phiên làm việc này.
2. Giải nén archive nội bộ vào thư mục riêng, hoặc dùng thư mục local đã chuẩn bị. Không sửa audio, mapping, cấu hình hoặc các quy tắc screening. Máy nghe cần Python 3, trình duyệt và tai nghe; máy chạy phân tích sau đó cần NumPy và SciPy.
3. Kiểm thử một lượt bằng chế độ preview trước khi có người nghe. Chế độ này từ chối lưu điểm. Nếu đang có preview ở cổng 8765, dùng 8766.

Từ thư mục `sc203-listening-kit` đã giải nén:

```bash
python3 serve.py --public public --responses responses-pilot --port 8766
```

Mở `http://127.0.0.1:8766/?config=sc203_training_vi.yaml`. Giữ `admin/` riêng; máy chủ chỉ phục vụ `public/` trên loopback. Kiểm hai kênh tai nghe, phát/tạm dừng, chuyển điều kiện, nhập mã Pxxx và thông báo preview không lưu điểm.

## Mỗi người nghe

Sau khi hoàn tất chuẩn bị và đồng ý tham gia, người phụ trách dừng đúng tiến trình preview vừa mở bằng Ctrl-C trong terminal của nó rồi bật thu pilot:

```bash
python3 serve.py --public public --responses responses-pilot --port 8766 --collect
```

1. Dùng mã P001, P002…; không nhập tên/email vào bộ điểm. Giữ cùng mã cho hai block. Kiểm mức nghe thoải mái; không tăng âm lượng để cố nghe khác biệt.
2. Hoàn thành hai clip luyện tập ở `sc203_training_vi.yaml`, rồi hai block `sc203_block1_vi.yaml` và `sc203_block2_vi.yaml`. Cho mã lẻ làm block1 trước, mã chẵn làm block2 trước; ghi thứ tự thực vào nhật ký. Đổi `_vi` thành `_en` nếu cần tiếng Anh.
3. Nghỉ ít nhất 5 phút giữa hai block; có thể nghỉ hoặc dừng thêm khi cần. Ghi thời điểm bắt đầu/kết thúc từng block, khó khăn UI, mệt và lỗi phát vào bản sao của `pilot-session-log.template.json`. Thời lượng tổng chưa được xác minh nên không hứa một khung giờ cố định.
4. Chỉ xác nhận block đã lưu khi UI báo thành công và có tệp JSON mới trong `responses-pilot`. Không chia sẻ mapping cho người nghe. Giữ nguyên phản hồi gốc; không chỉnh điểm hoặc loại người vì kết quả trái kỳ vọng.

Không tự chuyển sang main sau khi đủ 3–5 người. Pilot và main có thư mục dữ liệu riêng; N của main chỉ được khóa sau phân tích phương sai.

## Sau pilot

Sao lưu nguyên thư mục phản hồi và nhật ký vào nơi nội bộ; giữ thông tin đồng ý riêng. Khi dữ liệu đã có, người phụ trách kiểm [screening](ATTENTION_CHECKS.md) trước khi xem kết quả theo hệ thống, rồi dùng công cụ đã giao:

```bash
python3 admin/import_sessions.py --sessions responses-pilot --mapping admin/mapping.json --output imported-pilot
python3 admin/analyze.py imported-pilot/primary.csv pilot-analysis.json
```

Chỉ chạy lệnh phân tích nếu `primary.csv` tồn tại và có ít nhất 3 người hợp lệ với đủ 24 nguồn. Thư mục `imported-pilot` và tệp `pilot-analysis.json` phải chưa tồn tại; công cụ không ghi đè. Không thêm `--synthetic` cho phản hồi thật. Kết quả ở đây là mô tả pilot và đầu vào cho [kế hoạch phương sai/power](PILOT_POWER_PLAN.md), chưa phải kết quả nghiên cứu nghe chính hoặc một N đã được chốt.

## Assumed — việc cần nhóm xác nhận

Người phụ trách, sự sẵn sàng của thành viên, địa điểm, thời lượng thực, quy trình đồng ý và phương sai chưa xác minh. “Sớm nhất” là ngay sau khi nhóm hoàn tất các mục trên, không phải lịch đã được đặt. Không thay đổi quy tắc hoặc bộ điều kiện theo điểm pilot trong cùng phiên bản.
