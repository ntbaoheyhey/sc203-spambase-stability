# T0 — kiểm định engine

Trạng thái 15/11/2026: **SUBMITTED, chưa thu số đo; không PASS**. Learn note: `learn/T0.md`; giả thuyết H-T0a–c đã ghi trước chạy.

Engine giữ model riêng mỗi GPU, năm cờ SpeedUp, `stitch=official|fix`, `save_chunks`, steps/solver/guidance/seed/prompt/vae_mode/input_gain/clamp. Mỗi inference ghi RUN_REGISTRY; JSONL tách load/inference/VAE/I/O theo GPU. Không đổi NaN thành số 0.

| Tiêu chí | Mẫu đã khóa | Trạng thái |
|---|---|---|
| EXACT so logic val64 | 16 train clips, cùng waveform PCM16 đọc vào; maxabs ≤1e-4, correlation ≥0.99999 từng clip | Chưa chạy |
| OFFICIAL so infer_single @ ab32b2d, trim T | Cùng 16 clips và ngưỡng trên; control path độc lập | Chưa chạy |
| Độ dài | Lưu raw decoded length; right-pad zero hoặc trim về input. Scoring trên common valid support chưa pad | Chưa kiểm thực nghiệm |
| APPROX−EXACT | 64 clips/64 nguồn train; cần scorer pinned và CI source-bootstrap cho Mel-SSIM, ViSQOL, PQ, SI-SDR | Chưa chạy |
| Throughput 2×T4 | 200 items train cho mỗi mode; barrier đồng bộ hai worker; warmup ghi riêng; load/I/O có log | Chưa chạy |

Tập dùng lại fgd-dev (64 nguồn × 7), không chọn theo metric; seed lấy mẫu 20261115. 64 clip đầu: mỗi nguồn một clip; thêm 136 clip khác cho throughput. 16 clip đầu dùng parity. Manifest/items tại `outputs/v25/jobs/t0-acceptance-r1/`.

Đường reference giữ FP32 với TF32 như mã đội; không hứa bit-exact ngoài runtime/GPU đã ghi. Source upstream model kế thừa bản đã dùng cho baseline (offline text path, không tạo reference model không dùng); hai control path tự thực hiện encode/inference/decode/stitch, không gọi helper chunk của candidate.

Đã kiểm trên Mac: AST Python; chưa chạy unit test số hay model. Hai test synthetic được đóng gói để chạy trên Kaggle trước model. Sau job: cập nhật bảng bằng số đo thật, không đánh dấu T0 DONE trước khi đủ năm tiêu chí.

Job private: `lquangnhtt/sc203-v25-t0-acceptance-r1`, submitted 2026-11-15T07:18Z; quota fresh 24.283 h.
