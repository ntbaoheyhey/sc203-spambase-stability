# Đối soát v9 — Phase A chỉ đọc local

07/11/2026, 20:11:15 Việt Nam (13:11:15 UTC), từ commit `f60869e`. Receipt cùng tên `.json`, SHA256 `fdf0725b986388e386eb71b91926ce9d3519b97792627f8000674f3dd96bb455`; receipt lưu hash từng nguồn bằng chứng và phạm vi kiểm. Không gọi API Kaggle, khởi động pipeline, retry hoặc sửa ledger/khóa.

**(a) Process kết thúc: không xác minh nguyên nhân.** Kiểm PID 99120/4531/9210/11544/99579 đều vắng; không thấy script nghiên cứu đang chạy. Receipt 08:27 UTC còn thấy chúng; receipt 13:02 UTC đã vắng. Chỉ có bằng chứng SIGSTOP riêng 9210 lúc 08:25:31, không phải bằng chứng kill. Không có exit receipt/terminal traceback liên kết năm PID. OOM, đóng phiên, SIGKILL/SIGTERM hoặc lỗi 403 gây chết process đều là giả thuyết chưa kiểm chứng. Probe 403 lúc 08:00 còn trước snapshot process sống. Kiểm tên/mtime DiagnosticReports không xác định được nguyên nhân; chưa audit toàn bộ OS event log.

**(b) Archive và intent: đã kiểm lại.** Đủ 474 nguồn/474 receipt; tính lại hash 948 FLAC, không lệch. Không giải mã PCM. Hai chuỗi `intent → build → archive` đều khớp; s1 recovery còn khớp hash intent gốc và reconcile cũ.

| Shard | Byte archive | SHA256 archive |
| --- | ---: | --- |
| s1 | 3.151.064.995 | `fb4c688cf4bb6529e24a812081083abfaaa8bf72c89fe6ff1097c1053b6e1840` |
| s2 | 3.121.148.054 | `ff5d807065d52ac0ab8103bab441cefa7ec6c606d3376967be4b5402e5aeac0e` |

**(c) Khả năng tái dùng.** Tái dùng archive và intent làm định danh để đối soát; **không phát lại lệnh từ intent**. Cả hai thiếu `upload.json`/`verified.json`; chưa xác minh session resumable còn hợp lệ hoặc thực sự cần gửi lại. Nếu remote đã hoàn tất thì chỉ đóng receipt; nếu cần recovery phải có đồng ý mới và đối soát trước. S1 đã dùng **1/2** lần khắc phục H9, đồng thời đã hết guard **1/1** của script hiện tại; s2 **0/2**. Một lượt bổ sung sẽ là s1 recovery #2, s2 #1, không được xóa/đè recovery #1. Hai lần xử lý 429 downloader là blocker riêng đã giải quyết, không cấp quyền upload mới. Không khuyến nghị ref mới để né intent/403.

**(d) GPU mồ côi.** Không tìm thấy submission-intent GPU trong output v8; ledger `attempts={}`. Không gọi API, nên chưa kết luận inventory GPU remote. Ledger 23,693540; còn 12,306460 tới trần 36, 10,306460 tới gate 34. Ledger/mã vẫn ghi 60/58; chưa tạo `gate-amendment`. `status.json` là snapshot 07:43 UTC cũ, không phải bằng chứng PID 9210 hiện còn sống; giữ nguyên file trong Phase A.

**(e) Mã đã nạp và sửa finish(): phân biệt bằng chứng với suy luận.** Giờ dưới đây là Việt Nam; thời điểm khởi chạy uploader suy từ elapsed trong receipt, chính xác khoảng một giây.

| Thành phần | Bằng chứng local | Kết luận được phép |
| --- | --- | --- |
| Recovery 99120 | Bắt đầu ~14:00:39; mtime file 14:01:22; receipt 14:03 hash `92a27a…`; commit `acf065c` có `finish()` | Hash sau sửa trên đĩa đã biết; **bytes đã nạp trước sửa không xác minh**. Không coi process nhận bản sửa khi file đổi. |
| Launcher 9210 | Log 14:34:34; file mtime 14:33:18; commit `12db82b` lúc 14:34:12; hash `e6f2bf…` | Phù hợp launcher sau sửa `finish_input_preparation`, nhưng không có hash code nạp tại launch. |
| Analysis 11544 | Log 14:46:26; commit `07eb915` lúc 14:46:03; hash `0949f9…` | Là analysis CPU, không phải driver gửi GPU; code nạp chính xác chưa được attestation. |
| Driver R2 | Log cũ 12:54:19; receipt dừng PID 89271 lúc 12:58:12; mã khóa `7d3e6d…` | Chưa có bằng chứng launcher mới gọi R2; không nhận log cũ là lượt sau sửa. |

Hash đầy đủ, mtime, git commit và nguồn suy thời điểm nằm trong JSON. Cả ba khóa R1/adapter/analysis đều khớp. Dừng Phase A, chờ năm lựa chọn trong `docs/v8/DECISIONS_v9.md`; không chạy Task 3.
