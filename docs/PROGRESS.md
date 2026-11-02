# Tiến độ nghiên cứu restoration và source separation

## 2026-11-02 06:00 UTC — commit 3f96a73bda81a0c9db9aebc7cb936693cefeb230

Giai đoạn hiện tại: P0 · Rubric: 0/10 PASS, 10 FAIL, 0 BLOCKED (chưa đánh giá rubric A–J mới).
Đã chạy thật: kiểm kê PR #1 (draft, research-v2), lịch sử preregistration và working tree; đọc final_check v2 (12 PASS/20, 8 FAIL); kiểm CUDA=False, MPS=True. Có kết quả đảo thứ tự 12 clip validation và positive control keyboards từ phiên trước, không chạy lại. Snapshot SHA256 111 file kết quả/demo trong results/v3/audit-20261102T0600/preserved_files.csv.
Chưa chạy: mọi test xác nhận v3; power theo bài xác minh; grid SNR×RT60; gate; GPU; nghe.
Bị chặn (lý do + bằng chứng + con người cần làm gì): BLOCKED: GPU — CUDA không có (run.json), runner complex STFT chưa hỗ trợ MPS; cần runtime CUDA. Song ID pilot chưa xác minh 20/20 (docs/SONG_IDS.md); cần mapping chính thức hoặc cohort mới với license và split xác minh. Không nâng nhãn clip thành song ID.
Việc tiếp theo: bảo toàn thay đổi chưa commit của phiên trước; kiểm tra CPU; P1 tài liệu; P2 bổ sung preregistration trước bất kỳ xác nhận nào. Các snapshot cũ chỉ là exploratory.

## Quy tắc cho phiên này
- Giữ mọi CSV/WAV cũ nguyên byte; kết quả mới chỉ ở results/v3/<run_id>/, không commit audio mới.
- GitHub: chỉ research-v2, PR #1 giữ draft; không main push/merge, không thay quyền.
- Rubric A–J mới nghiêm hơn rubric v2; không lấy PASS cũ chuyển sang PASS mới.
- Thay đổi có sẵn lúc bắt đầu được bảo toàn trong commit P0, không nhận là kết quả vừa chạy.
- Cả hai lượt gọi inventory đầu thất bại do lỗi cú pháp inline; không tạo số liệu. Baseline lần đầu dùng environment gốc thiếu pytest-cov; đã đổi sang environment sạch của v2.
