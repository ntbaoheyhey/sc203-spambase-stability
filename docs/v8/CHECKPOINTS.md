# Checkpoint v8-AUTO

## R1 — đã khóa, chuyển R2 tự động

Đã mở PDF, code upstream và catalog revision khóa; xác minh trực quan bảng 1–4 và đối chiếu độc lập 31 ô baseline giữa bảng chính và appendix (yêu cầu tối thiểu bốn). Đủ 7000 test rows, 1000 nguồn, 19 thuộc tính; chọn 474 nguồn cho tái lập một phần theo quy tắc A. Test formula CPU độc lập trên đủ 19 thuộc tính, KL và paired metrics đạt. Receipt và hash trong `outputs/v8_20261107T051659Z/r1-lock.json`; PREREG_v8.sha256 khóa trước GPU. Chưa tạo metric mới R2. Ledger 23.693539570463336/60; gate 58, reserve 2. Bước tiếp: hoàn tất tải/kiểm input, đóng gói private, chạy hai shard tuần tự theo gate; mỗi shard tối đa 2 giờ.
