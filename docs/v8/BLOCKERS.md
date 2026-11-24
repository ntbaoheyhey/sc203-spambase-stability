# Blocker v8-AUTO

## B1 — dữ liệu full song, piano và RemFX chưa đủ

Kiểm README revision khóa và toàn bộ metadata test: tất cả 7000 clip dài 30 giây. Không có manifest full song/piano/RemFX tương ứng bảng 1–4/Figure 2 trong asset đang khóa. Code full song upstream có, nhưng không đủ waveform và exact evaluation list. Đã kiểm hai nguồn độc lập (dataset tree/README và catalog); không dựng full song giả từ snippet. Dừng phần full song/piano/RemFX, tiếp tục snippet R2 và R3. Cần file list/dữ liệu/protocol nếu nhóm muốn tái lập các phần này sau phạm vi hiện tại.

## B2 — kênh mono của target: đã xử lý tương thích trước GPU

Target `1125372_deg5` là mono native, bộ đọc v5 chỉ nhận stereo. Ba lần tải trước cho cùng dữ liệu hợp lệ và lỗi shape. Không tải lại target; kiểm file local với soundfile và đối chiếu code upstream (hàm load_audio/stereo_energy_ratio), bổ sung adapter mono bảo toàn mẫu. Cách khắc phục thứ nhất: wrapper mới, không sửa nguồn đã khóa; ba test đạt. Receipt `outputs/v8_20261107T051659Z/audio-adapter-lock.json`.

## B3 — HTTP 429 khi tải input: đang khắc phục có giới hạn

Sau resume thấy downloader cũ còn tồn tại cùng downloader mới, có request bị giới hạn. Dừng hai PID, thêm singleton lock và nhịp request; giữ mọi tệp đã tải. Cách khắc phục thứ nhất: một downloader, concurrency 2, tối thiểu hai giây giữa tải audio; dừng lượt khi nhận 429. Chưa được coi input đủ cho tới khi đủ 474 receipt/hash và verification đạt.

B3 cập nhật: lần khắc phục thứ nhất còn HTTP 429 và đã dừng đúng gate. Sau thời gian không gửi request, một probe metadata trả HTTP 200 (`rate-limit-diagnostic.json`). Lần khắc phục thứ hai giữ singleton, pacing cả metadata lẫn audio, và receipt mỗi lượt đặt tên mới. Nếu tiếp tục 429 thì dừng phần tải theo H9; không lặp thêm hoặc đổi IP/tài khoản để né giới hạn.

B3 đã giải quyết lúc 07:22 UTC: downloader hoàn tất 474/474, blocked=0; hai verification input đều đạt, mỗi shard 237 nguồn. Không cần tải thêm. Hai dataset private vẫn đang upload, không đồng nhất hoàn tất tải local với ready remote.

## B4 — upload s1 bị ngắt khi người dùng tạm dừng: đang recovery

Uploader trước bị dừng theo yêu cầu, có upload-intent/build nhưng chưa có response. Sau khi người dùng cho tiếp tục, status target trả 403; không dùng 403 đơn lẻ làm bằng chứng thiếu dataset. Đã xác minh tài khoản đúng owner, một dataset private control ready, và toàn bộ owner inventory không có ref s1. Receipt `dataset-s1/reconcile-current-session.json` và `reconcile-1794034844350261000.json` ghi bằng chứng.

Cách khắc phục thứ nhất: một recovery cùng ref `aajayagh/sc203-v8-inputs-20261107-s1`, dùng resumable upload của SDK, giữ nguyên upload-intent/build/partial và thêm upload-recovery-1-intent.json. Máy chủ xác nhận HTTP 308 có byte đã nhận; archive 3.151.064.995 byte đang truyền. Chưa coi blocker đã xử lý xong cho tới khi private owner/inventory/hash gate đạt và có verified.json. Không khởi chạy upload thứ hai khi process hiện tại còn sống hoặc chưa reconcile kết quả.

### B4 cập nhật — 2026-11-07 08:27 UTC: vẫn chưa được công nhận

Receipt `readiness-inspection-1794038422480574000.json` lúc 08:00:17 UTC ghi HTTP 403 khi đọc metadata cả s1 và s2. Đây là bằng chứng lịch sử của probe, không phải lỗi mới do uploader trả và không đủ chứng minh dataset không tồn tại. Lượt này không gửi probe/retry hay upload mới. Hai uploader 99120/4531 còn sống nhưng cả hai cặp `upload.json`/`verified.json` vẫn thiếu. Theo H9 và task 2, dừng phần R2 phụ thuộc; chỉ hoàn tất kiểm trạng thái và báo cáo. Giữ mọi intent, archive, partial và receipt.

## B5 — gate 60/58 cũ và thiếu đồng ý dùng tài khoản, launcher đã SIGSTOP

Chỉ thị hiện tại trong chat áp trần 36 T4-giờ; chưa xác nhận đồng ý dùng `aajayagh`/`lquangnhtt` cho GPU/upload mới. `budget-ledger.json`, `resume_after_upload.py`, `continue_r2.py` và `submit_r2.py` vẫn dùng 60/58. `cap-amendment.json` là bằng chứng lịch sử, không thay thế yêu cầu xác nhận trong chat hiện tại. R2 dự toán 7 giờ gồm margin 25% vẫn nằm trong gate 34, nhưng số học đó không thay quyền dùng tài khoản hoặc chứng minh gate đang thực thi đúng.

Đã xác minh launcher 9210 có thể gọi driver gửi GPU sau khi s1 hoàn tất. Người dùng đã trả lời: “Cho phép tạm dừng launcher 9210 bằng SIGSTOP; giữ hai uploader chạy.” Đã gửi đúng SIGSTOP cho PID đã đối chiếu args/cwd, kiểm trạng thái Ts lúc 08:25:31 UTC; không signal uploader và không sửa mã/ledger/khóa. Receipt `launcher-suspended-20261107T082531Z.json`. Không SIGCONT hoặc tạo driver thay thế trước quyết định của người dùng về quyền tài khoản và cách cưỡng chế trần 36. Việc cho phép SIGSTOP không phải đồng ý GPU hay nâng trần.

Bằng chứng kiểm tại `outputs/v8_20261107T051659Z/status-check-20261107T082626Z.json` (SHA256 `b9c2a3271f7faa5f61e97c1f2dc34d738f39471b6303130df7e3dc8637ff7cad`) và `process-check-20261107T082701Z.json` (SHA256 `d1c751430dffe13856943343c2c0fa17cf293a64c0a242f3ff27d7ffd7830704`). Receipt process bổ sung sửa lỗi bộ lọc cột comm bị cắt ngắn trong status-check; phần số process bằng 0 của receipt đầu không được dùng. Giữ nguyên receipt đầu; kiểm hash input/archive/khóa không bị ảnh hưởng.

## B6 — sau gián đoạn, process không còn nhưng upload chưa có receipt hoàn tất

Kiểm trực tiếp lúc 2026-11-07 13:02:55 UTC (20:02:55 Việt Nam): PID 99120, 4531, 9210, 11544, 99579 đều không còn tồn tại; kiểm toàn bộ args không thấy process script nghiên cứu. Đây là thay đổi sau snapshot 08:27 UTC, khi uploader còn sống và launcher đã được SIGSTOP theo người dùng. Chưa xác minh nguyên nhân hay thời điểm kết thúc; không quy kết cho thao tác nào. Cả hai dataset vẫn thiếu upload.json/verified.json, không có R2 verification/submission-intent hoặc orchestration-stop receipt; log chưa có dòng hoàn tất. Không thể coi upload thất bại hoặc thành công chỉ từ việc PID biến mất.

Theo task 2/H9, không khởi tạo/restart/retry. Giữ nguyên upload-recovery-1-intent.json và mọi intent/partial. Bước cần làm trước một quyết định recovery là đối soát chỉ đọc kết quả remote của đúng hai intent cũ; nếu vẫn 403 thì dừng, không dùng account khác để né quyền. B5 về gate 36 và thiếu đồng ý tài khoản còn nguyên. Không còn PID 9210 để SIGCONT; không tạo launcher thay thế. Receipt `post-interruption-check-20261107T130255Z.json`, SHA256 `68040554da886185c2ec6cb8768da43c864393e223dcd5868e87ac8ea2242975`. Không sửa nguồn, ledger hoặc scientific locks; cả ba khóa được kiểm lại và vẫn khớp.

### v9 Phase A — 2026-11-07 13:11 UTC, chỉ đọc local

Receipt `reconcile-readonly-20261107T131115Z.json` (SHA256 `fdf0725b986388e386eb71b91926ce9d3519b97792627f8000674f3dd96bb455`) tính lại hash 948 FLAC/hai archive, kiểm toàn bộ chuỗi intent/build/recovery và ba khóa: không lệch. Năm PID vẫn vắng, upload/verified vẫn thiếu; nguyên nhân kết thúc không xác minh. Probe 403 không phải exit receipt. Mã recovery trên đĩa được sửa sau thời điểm uploader khởi chạy; hash ghi sau đó không attestation bytes đã nạp trước sửa finish(). Timeline và giới hạn bằng chứng nằm trong receipt/bản .md cùng tên.

B4/B5/B6 còn mở. S1 đã dùng recovery 1/2 H9 và 1/1 guard của script; s2 0/2 H9. Không tái phát intent hoặc giả định còn session resumable. Phase A không gọi API tài khoản, không sửa gate/ledger/code/khóa, không tạo gate-amendment, không restart/retry. Gói năm lựa chọn `DECISIONS_v9.md` cần người dùng trả lời; khuyến nghị giữ 36/34, giữ ref cũ và giới hạn tối đa một lượt bổ sung mỗi shard chỉ sau đồng ý và đối soát hợp lệ. Không dùng 403 làm lý do tự tạo ref mới.
