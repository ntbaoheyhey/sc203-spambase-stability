# Blocker v8-AUTO

## B1 — dữ liệu full song, piano và RemFX chưa đủ

Kiểm README revision khóa và toàn bộ metadata test: tất cả 7000 clip dài 30 giây. Không có manifest full song/piano/RemFX tương ứng bảng 1–4/Figure 2 trong asset đang khóa. Code full song upstream có, nhưng không đủ waveform và exact evaluation list. Đã kiểm hai nguồn độc lập (dataset tree/README và catalog); không dựng full song giả từ snippet. Dừng phần full song/piano/RemFX, tiếp tục snippet R2 và R3. Cần file list/dữ liệu/protocol nếu nhóm muốn tái lập các phần này sau phạm vi hiện tại.

## B2 — kênh mono của target: đã xử lý tương thích trước GPU

Target `1125372_deg5` là mono native, bộ đọc v5 chỉ nhận stereo. Ba lần tải trước cho cùng dữ liệu hợp lệ và lỗi shape. Không tải lại target; kiểm file local với soundfile và đối chiếu code upstream (hàm load_audio/stereo_energy_ratio), bổ sung adapter mono bảo toàn mẫu. Cách khắc phục thứ nhất: wrapper mới, không sửa nguồn đã khóa; ba test đạt. Receipt `outputs/v8_20261107T051659Z/audio-adapter-lock.json`.

## B3 — HTTP 429 khi tải input: đang khắc phục có giới hạn

Sau resume thấy downloader cũ còn tồn tại cùng downloader mới, có request bị giới hạn. Dừng hai PID, thêm singleton lock và nhịp request; giữ mọi tệp đã tải. Cách khắc phục thứ nhất: một downloader, concurrency 2, tối thiểu hai giây giữa tải audio; dừng lượt khi nhận 429. Chưa được coi input đủ cho tới khi đủ 474 receipt/hash và verification đạt.

B3 cập nhật: lần khắc phục thứ nhất còn HTTP 429 và đã dừng đúng gate. Sau thời gian không gửi request, một probe metadata trả HTTP 200 (`rate-limit-diagnostic.json`). Lần khắc phục thứ hai giữ singleton, pacing cả metadata lẫn audio, và receipt mỗi lượt đặt tên mới. Nếu tiếp tục 429 thì dừng phần tải theo H9; không lặp thêm hoặc đổi IP/tài khoản để né giới hạn.
