# T0 — kiểm định engine

Trạng thái 15/11/2026: **parity, length, throughput PASS; precision metrics PENDING; T0 chưa DONE**. Learn note: `learn/T0.md`; H-T0a–c ghi trước chạy.

| Tiêu chí | Số đo Kaggle | Kết luận |
|---|---|---|
| EXACT vs logic val64 | 16/16 train clips: max abs = 0; min correlation = 0.9999999999999998 | PASS trong runtime này |
| OFFICIAL vs logic infer_single, trim T | 16/16: max abs = 0; min correlation = 0.9999999999999998 | PASS trong runtime này |
| Độ dài | Mỗi chunk decode 1.320.960 frames; input/export 1.323.000 | Right-pad zero (2.040) hoặc trim về T; score common valid support |
| APPROX−EXACT | Đã giữ 64 cặp FLOAT WAV của 64 nguồn train trên Kaggle | Chờ Mel-SSIM/ViSQOL/PQ/SI-SDR và CI source-bootstrap bằng scorer pinned |
| Throughput EXACT, 2×T4 | 200 items / 551.014489 s = **2.755072 s/item** | PASS phép đo |
| Throughput APPROX, 2×T4 | 200 items / 185.224450 s = **0.926122 s/item** | PASS phép đo; chưa kết luận chất lượng |

Throughput là wall-time pha hai worker đã warmup, gồm đọc input và ghi 64/200 outputs; không gồm initial load. Load hai worker: 7.326284 và 7.324458 s. Ratio EXACT/APPROX ≈2.975; không phải speedup so upstream load-per-item. Teammate báo 3.264 items/48–49 phút, tương đương 0.882–0.901 s/item; khác cohort/runtime/I/O nên chỉ so mô tả.

Job `lquangnhtt/sc203-v25-t0-acceptance-r1` COMPLETE; worker wall 1.164.517126 s, 0.646954 T4-h khi tính hai GPU, chưa gồm startup/bootstrap. Hai synthetic unit tests chạy trên Kaggle: 2/2 PASS (chunk counts/shortfall và position-correct stitch); log `outputs/v25/jobs/t0-acceptance-r1/collected/t0-unit-tests.log`.

Bằng chứng số: `outputs/v25/jobs/t0-acceptance-r1/collected/t0/result.json`, `gpu0.jsonl`, `gpu1.jsonl`; hash audio trong result, audio chỉ ở private Kaggle. Registry toàn v25 đã nhập **468 dòng duy nhất** (parity candidate/reference, throughput, warmup). Runtime/bootstrap và manifest nằm cùng job; không inference/scoring trên Mac.

Cohort khóa seed 20261115, tái dùng fgd-dev train: 64 nguồn × một clip precision; thêm 136 clip throughput; 16 đầu parity. Hai control paths trong `reference.py` độc lập chunk/encode/decode/stitch với candidate; cùng trọng số và input PCM16 để tránh trộn input-rounding vào kiểm engine.

Không suy bit-exact trên GPU/library khác; chưa nhận APPROX tương đương hoặc thấp hơn seed noise. Quy tắc toàn v25: FLOAT WAV đúng input frames; metadata giữ raw support; evaluator cắt tất cả về support chung, báo trim.

Scorer CPU r1 **SUBMISSION_REJECTED**: Kaggle báo `invalid_kernels=[lquangnhtt/sc203-v25-t0-acceptance-r1]`; chưa chạy scoring, không phát sinh số precision. Lần gửi 1/3 được giữ trong manifest `t0-score-r1`; ref Kaggle trả về `sirvesta128/sc203-v25-t0-pinned-precision-score-r1`. Đang kiểm quyền mount từ owner output. Pinned function/binary giữ nguyên; learn/T0_score.md; chỉ thay bookkeeping bằng scratch.

R2 PREPARED trên owner `lquangnhtt`: direct dataset metadata xác nhận private mirror gồm Audiobox, CLAP và wheel archive cùng tên/kích thước đã ghim. Worker sẽ kiểm SHA256 trên Kaggle trước phép chấm; chưa coi tên/kích thước là hash verification. Ref `lquangnhtt/sc203-v25-t0-score-r2`, CPU; không thay metric functions.
