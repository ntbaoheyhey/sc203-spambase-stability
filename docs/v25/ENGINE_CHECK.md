# T0 — kiểm định engine

Trạng thái 15/11/2026: **T0 acceptance DONE**: parity, length, throughput đã PASS; precision đã đo bằng pinned evaluator trên 64 nguồn train. Learn notes: `learn/T0.md`, `learn/T0_score.md`; H-T0a–c ghi trước chạy. DONE là hoàn thành kiểm định, không phải chấp nhận APPROX tương đương EXACT.

| Tiêu chí | Số đo Kaggle | Kết luận |
|---|---|---|
| EXACT vs logic val64 | 16/16 train clips: max abs = 0; min correlation = 0.9999999999999998 | PASS trong runtime này |
| OFFICIAL vs logic infer_single, trim T | 16/16: max abs = 0; min correlation = 0.9999999999999998 | PASS trong runtime này |
| Độ dài | Mỗi chunk decode 1.320.960 frames; input/export 1.323.000 | Right-pad zero (2.040) hoặc trim về T; score common valid support |
| APPROX−EXACT | 64 cặp FLOAT WAV / 64 nguồn train; bảng bên dưới | Đã đo; EXACT vẫn là mặc định báo cáo/nghe |
| Throughput EXACT, 2×T4 | 200 items / 551.014489 s = **2.755072 s/item** | PASS phép đo |
| Throughput APPROX, 2×T4 | 200 items / 185.224450 s = **0.926122 s/item** | PASS phép đo; chưa kết luận chất lượng |

Throughput là wall-time pha hai worker đã warmup, gồm đọc input và ghi 64/200 outputs; không gồm initial load. Load hai worker: 7.326284 và 7.324458 s. Ratio EXACT/APPROX ≈2.975; không phải speedup so upstream load-per-item. Teammate báo 3.264 items/48–49 phút, tương đương 0.882–0.901 s/item; khác cohort/runtime/I/O nên chỉ so mô tả.

Job `lquangnhtt/sc203-v25-t0-acceptance-r1` COMPLETE; worker wall 1.164.517126 s, 0.646954 T4-h khi tính hai GPU, chưa gồm startup/bootstrap. Hai synthetic unit tests chạy trên Kaggle: 2/2 PASS (chunk counts/shortfall và position-correct stitch); log `outputs/v25/jobs/t0-acceptance-r1/collected/t0-unit-tests.log`.

Bằng chứng số: `outputs/v25/jobs/t0-acceptance-r1/collected/t0/result.json`, `gpu0.jsonl`, `gpu1.jsonl`; hash audio trong result, audio chỉ ở private Kaggle. Registry toàn v25 đã nhập **468 dòng duy nhất** (parity candidate/reference, throughput, warmup). Runtime/bootstrap và manifest nằm cùng job; không inference/scoring trên Mac.

Cohort khóa seed 20261115, tái dùng fgd-dev train: 64 nguồn × một clip precision; thêm 136 clip throughput; 16 đầu parity. Hai control paths trong `reference.py` độc lập chunk/encode/decode/stitch với candidate; cùng trọng số và input PCM16 để tránh trộn input-rounding vào kiểm engine.

Không suy bit-exact trên GPU/library khác; chưa nhận APPROX tương đương hoặc thấp hơn seed noise. Quy tắc toàn v25: FLOAT WAV đúng input frames; metadata giữ raw support; evaluator cắt tất cả về support chung, báo trim.

Scorer CPU r1 **SUBMISSION_REJECTED**: Kaggle báo `invalid_kernels=[lquangnhtt/sc203-v25-t0-acceptance-r1]`; chưa chạy scoring, không phát sinh số precision. Lần gửi 1/3 được giữ trong manifest `t0-score-r1`; ref Kaggle trả về `sirvesta128/sc203-v25-t0-pinned-precision-score-r1`. Đang kiểm quyền mount từ owner output. Pinned function/binary giữ nguyên; learn/T0_score.md; chỉ thay bookkeeping bằng scratch.

## Kết quả precision — scorer r2 COMPLETE

`lquangnhtt/sc203-v25-t0-score-r2` đã hoàn tất với trạng thái `COMPLETE_PINNED_PRECISION_SCORE`. Worker kiểm waveform hash, support và source/binary pinned trước chấm. Thu thập đã đối chiếu SHA256 cả 5 artifact với manifest; 128 scoring rows nhập qua T7, registry toàn v25 hiện có 1.596 rows. Không chạy lại scoring trên Mac.

| Metric | EXACT mean | APPROX−EXACT | CI 95% paired source-bootstrap |
|---|---:|---:|---|
| Mel-SSIM | 0.603112 | −0.004532 | [−0.011045, 0.000125] |
| ViSQOL | 3.787362 | −0.049055 | [−0.106971, −0.005363] |
| PQ | 7.744710 | −0.014227 | [−0.041525, 0.001351] |
| SI-SDR local (dB) | −1.941664 | −0.019100 | [−0.043964, 0.004840] |
| KL×1000 (bổ sung) | 0.726321 | +0.098879 | [0.006344, 0.230213] |
| LSD local (bổ sung, dB) | 15.212352 | +0.616314 | [0.275961, 1.016179] |

Common support 1.320.960 frames, cắt 2.040 right-pad frames; 64 nguồn khác nhau, một pair/nguồn. Bootstrap cặp 10.000 draws, seed 20261115; các CI là từng metric, chưa điều chỉnh đa kiểm định. CPU scoring wall 5.070,900355 s (1,408583 h), GPU 0 h. Pinned CPU FP32 functions và ViSQOL transport/binary giữ nguyên; SI-SDR/LSD là công thức local, không thay cho 4 mentor metrics.

ViSQOL có CI delta dưới 0; KL/LSD bổ sung cũng có CI lệch 0 theo chiều xấu. Mel-SSIM/PQ/SI-SDR có CI chứa 0 không chứng minh equivalence. Chưa đo seed floor hoặc nhãn nghe cho precision: không kết luận perceptual equivalence hay effect thấp hơn seed noise. Phase A vẫn phải tách VAE FP16/AMP và so seed variance; EXACT tiếp tục mặc định.

Bằng chứng: `outputs/v25/jobs/t0-score-r2/collected/t0-score/result.json` (SHA256 `83fe1d49667fe78ce4bf52ae33238196b03fba69fed3475ce24145895d1ff60f`), `per_item.jsonl`, `RUN_REGISTRY.csv`; runtime lock/bootstrap và source hashes trong manifest. T8 chưa chạy; đây là pinned evaluator, không phải bằng chứng evaluator mới đã đạt parity.
