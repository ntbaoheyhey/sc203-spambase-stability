# Bàn giao v16 — đang tiếp tục

UTC 2026-11-08T18:00:51.059169+00:00. Branch research-v5-panel. STOP không tồn tại. D1 2026-11-09 00:30Z, Final Z 13:00Z. Đây không phải Final Z.

## Verified

- Prereg committed 11b652c; support amendment 1acbc21, trước mọi B1 metric. Chưa chấm B1 hoặc chọn tham số.
- Run1400 đủ 5600/5600 WAV, mọi SHA256 khớp inventory; download complete_verified lúc17:47Z.
- Step0 đủ1400: 387 cờ lag, ngưỡng14. 106 V/S không có một shift chung đủ làm mono/L/R cùng trong±1. Không nới gate, chưa căn chỉnh. B1 chưa chạy.
- VAE mode trên official-val cho seed0/0/1 giống hệt; sample khác seed khác. Pinned path dùng mode.
- Baseline parity Kaggle CPU50 mẫu/537checks:139 lỗi KL, max sai khác KL×1000 0.0001834630966. SSIM/attributes khớp; gate1e-6 relative còn FAIL. Numerical/layout probes chưa giải quyết.
- Clipping audit hoàn tất trên tất cả mẫu clip: cùng WAV/dtype/support, hai code path chênh0. Chênh14× giữa cohort không phải hệ số evaluator.11matched clip inputs khớp tuyệt đối; SonicMaster delta−1.5431e−7. Còn chưa tái lập giá trị paper.
- Overlap98; pipeline-deviation cóCI, không gọi riêng device. FAD cached9cell parity PASS;1/n extrapolation không giải thích hết gap.
- V15 controllers đã xong; P1-full descriptive/exploratory official test. Không kill/duplicate.
- WS4 đã submit private lquangnhtt sc203-v16-val64-20261108-a1 đúng1intent; kernel COMPLETE17:48:59Z, collectorPID3204 đang tải output, không launch lại.
- Literature reading log có10entries READ_FULL (1reused AudioSR); chưa đủ15new. G-R CLOSED.

## Ledger

Prior 24.034732859 T4-h; run1400 provisional reservation 10.460787523 T4-h (2 T4 giả định cộng margin 10 phút/kernel, không nhận exact billing); tổng encumbered 34.495520382 <58. registry/v16-gpu-ledger.jsonl append-only. lquangnhtt 29.826374444 h available; aajayagh 23.688817222 h. WS4 reservation1h đã ghi, tổng encumbered35.495520382. Kernel COMPLETE nhưng thời gian cuối cần reconcile. F4 extra2h chỉ sau core/gate.

## Process và runtime

Collector val64PID3204, reminderPID56534; recheck ps trước launch, không duplicate. Downloader/Step0/clip đã hoàn tất. Metrics .qa/v16-metrics311/bin/python; model .qa/v14-device/bin/python; remote .qa/v15-remote/bin/python; PYTHONPATH=src cho model/clip. Docker image sc203-v16-parity:x86 có sẵn. Local worktree hiện hành đúngbranch; home clone thực sự tồn tại nhưng làbranch orchestrator-sc203 có nhiều thay đổi khác, không chỉnh ở đó.

## Assumed / chưa xác minh

KL có thể phụ thuộc float32/layout/backend; đổi NumPy hoặc Linux alone chưa đủ. Alignment có output khác pha, không xem mọi argmax là physical delay. Chưa chứng minh B1 tốt hơn. Literature19 PDF được tải nhưng chưa đọc đủ; G-R vẫn khóa WS5.

## Bước tiếp theo

1. Đối chiếu KL provenance: PCM vs float, config gốc, numerical sensitivity; không nới ngưỡng hay chữa theo expected scores.
2. Alignment: chẩn đoán shared stereo shift trên X/V/S, không C; giữ từng flag, không bỏ mẫu hoặc đổi gate theo kết quả.
3. Thu receipt validation, kiểm hashes/coverage/config rồi reconcile ledger; không submit lại khi kernel COMPLETE.
4. Đọc nốt ít nhất15 nguồn mới/8 recent, viết LIT_REVIEW/NOVELTY rồi commit. G-R vẫn CLOSED tới lúc đủ.
5. D1 trung thực dù chưa B1, PDF≤4 trang visual QA trước00:30Z. Baseline analysis đã có; cập nhật clipping/fidelity vào addendum.
6. Handoff≤60phút; commit/push chỉ nhánh này; PR4 draft, chỉ body, không comment. Tiếp tục tới13:00Z09/11 rồi FinalZ.

Resume: đọc outputs/v16_20261108T162135Z/local-only/user-request.txt và receipts mới nhất. Tiếp tục B1 core, không dừng sớm, không tune official test.
