# Bàn giao v16 — đang tiếp tục

UTC 2026-11-08T17:12:33.944466+00:00. Branch research-v5-panel. STOP không tồn tại. D1 2026-11-09 00:30Z, Final Z 13:00Z. Đây không phải Final Z.

## Verified

- Prereg committed 11b652c; common-support amendment 1acbc21, trước mọi B1 metric. Chưa chấm B1 hoặc chọn tham số.
- Package run1400 đã kiểm; WAV đang tải với SHA256 mỗi file. Snapshot 2311/5600 WAV hiện diện, chưa đồng nghĩa tất cả verified; k1 receipt complete_verified.
- Step0 snapshot 575/1400, 158 mẫu bị cờ lag. Gate chưa đạt, chưa căn chỉnh.
- VAE mode trên một official-val file: seed 0/0/1 latent và decode giống hệt; sample khác seed có khác biệt. vae-mode-check/result.json PASS.
- Baseline parity Mac NumPy1/2 chưa đạt KL tại 1e-6 relative. Linux x86 image dựng xong, audit đang chạy; vẫn thấy KL lệch, không nới ngưỡng. SSIM và attributes trên các mẫu đã đọc đạt.
- Overlap 98 cặp có từng mẫu/CI; gọi là pipeline deviation, chưa riêng device. FAD cached 9 cell parity PASS; fit 1/n chưa thu hẹp gap paper, cần diễn giải/uncertainty.
- Clipping same-WAV audit đang chạy; hai triển khai cùng squared-power, power mặc định 2, khớp khi cùng dtype/support. Chưa kết luận 14x do evaluator; có thể cohort.
- V15 controllers đã xong; P1-full là descriptive/exploratory official test, không mở chọn/tune.
- Quota lquangnhtt đã đọc thành công sau sửa lỗi SDK consume token khi import. Không đọc tài khoản khác.

## Ledger

Prior 24.034732859 T4-h; run1400 provisional reservation 10.460787523 T4-h (2 T4 giả định cộng margin 10 phút/kernel, không nhận exact billing); tổng encumbered 34.495520382 <58. registry/v16-gpu-ledger.jsonl append-only. lquangnhtt 29.826374444 h available; aajayagh 23.688817222 h. Chưa launch GPU v16. WS4 cap 1 h; F4 extra 2 h sau core/gate.

## Process và runtime

Downloader PID69012; Step0 PID69953; NumPy2 parity PID73770; clip PID76535; Docker sc203-v16-parity. Recheck ps trước launch, không duplicate. Metrics .qa/v16-metrics311/bin/python; model .qa/v14-device/bin/python; remote .qa/v15-remote/bin/python; PYTHONPATH=src cho model/clip. Docker image sc203-v16-parity:x86, network none.

## Assumed / chưa xác minh

KL có thể phụ thuộc float32/layout/backend; đổi NumPy hoặc Linux alone chưa đủ. Alignment có output khác pha, không xem mọi argmax là physical delay. Chưa chứng minh B1 tốt hơn. Literature19 PDF được tải nhưng chưa đọc đủ; G-R vẫn khóa WS5.

## Bước tiếp theo

1. Giải quyết KL parity: helper preprocessing, dtype/layout, FFT/BLAS. Giữ mọi fail.
2. Hoàn tất raw Step0; commit alignment rule không dùng C trước B1, kiểm lại gate, không loại mẫu khó.
3. WS4: cache v5 không khớp float32 run1400 (transformer AMP), không nhận reuse S. Chuẩn bị private lquangnhtt val ≤1 T4-h với intent/quota/ledger; H9 thì MPS.
4. Đọc đủ15 nguồn mới/8 recent, viết LIT_REVIEW/NOVELTY rồi commit. WS3 có thể chạy khi gate PASS trước G-R.
5. D1 trung thực dù thiếu B1, PDF ≤4 trang visual QA trước00:30Z.
6. Handoff ≤60 phút; commit/push chỉ nhánh này; PR4 giữ draft, sửa body không comment.

Resume: đọc outputs/v16_20261108T162135Z/local-only/user-request.txt và receipts mới nhất. Tiếp tục B1 core, không dừng sớm, không tune official test.
