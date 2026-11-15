# Trạng thái SonicMaster v25
Cập nhật UTC: 2026-11-15T04:25:13.578953+00:00
Trạng thái: HARD_STOP_SCOPE
Dừng theo REQUEST.md §3: inventory đã giữ nhầm metadata dự án ngoài SC203; xem BLOCKED.md.
Không mở nội dung dataset ngoài SC203; không truy cập thư mục ZAIC; không dùng tài khoản ngoài tám tên.
Bộ lọc đã siết, inventory đã loại mục ngoài phạm vi; chưa chạy lại truy vấn.
Nhánh: research-v5-panel; S1 supersede v24 commit 2264b01fb2; S1–S3/WP2/source push cb2168611c.
Đã kiểm repo private, pull --ff-only up-to-date, không STOP ở root SC203/worktree.
Disk: 102952779776 bytes trống; 0 file dữ liệu SC203 bị xóa.
Download audio/model trên Mac tiếp tục khóa; tổng download cũ toàn dự án chưa xác minh <60 GB.
Đã kế thừa metadata 1000 clean/7000 items và rule vocal docs/v24/VOCAL_LABELS.md.
5 job vocal v24: PREPARED theo manifest, chưa gửi.
Đã tìm hai notebook SpeedUp tại Downloads/SonicMaster_SkipChunk_Study; worker src/v25/engine/upstream_boost.py.
Đã đọc quota tám tài khoản; provenance/*_inventory.json. Quota phải đọc lại trước GPU.
Job v25 đã gửi: 0. Inference/scoring/test số v25 đã chạy: 0.
L0: đọc một phần source/paper; sáu tài liệu chưa viết xong. Không DONE.
T0: source có, EXACT/OFFICIAL/APPROX chưa kiểm định.
K0: inventory có; chưa gắn bộ run7000 nào với Table 1 hoặc ~100 clip nghe.
Chờ lệnh tiếp tục sau hard stop; bước tiếp L0 + T0 + K0, không làm lại phần DONE.
Tái dùng Phase R, fgd-dev, run1400; không train/tune restoration; FGD/DFT/F0/F1 FROZEN.
R1/R2/R3; giả định 30 phút/người/ngày; kit chưa phát, chưa cần nhãn.
CSV sau này: /Users/bao/Documents/ChatGPT/sc203/labels_v24/v25/.
