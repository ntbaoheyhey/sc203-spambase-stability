# T0 scoring — học trước khi so precision

Câu hỏi: đo APPROX−EXACT sao cho sai khác đến từ engine, không từ evaluator mới? Trước tiên khóa waveform/support, dùng đúng hàm đã ghim và bootstrap cặp theo nguồn.

Nguồn đã mở 15/11/2026:
- `outputs/v25/provenance/pinned_scorer/metric_runtime.py`, `upstream_runtime.py`, `ablation_metrics.py` (trích nguyên byte từ job baseline-score-dev-pilot cũ): scalar Mel-SSIM/KL, PQ CPU FP32 và ViSQOL ba crop có transport riêng; không chạy code render M1/B1.
- [ViSQOL official guidelines](https://github.com/google/visqol#guidelines): audio mode 48 kHz, mono; ghim binary/model/resampler, không đổi mode để nhanh hơn.
- [Audiobox Aesthetics §2](https://arxiv.org/html/2502.05139): PQ là trục riêng và không dùng clean reference; paired fidelity vẫn cần metric khác.
- [FAD music evaluation](https://arxiv.org/html/2311.01616v2): n/source và metric validity phải rõ; T0 precision không dùng FAD để chọn mode.

Áp dụng: 64 nguồn đã khóa trước inference, một cặp mỗi nguồn; crop C/EXACT/APPROX về 1.320.960 frame, FLOAT transport trừ ViSQOL giữ PCM16 nội bộ theo pinned recipe. Mel-SSIM/PQ/ViSQOL gọi nguyên hàm; SI-SDR của code nhóm ghi nhãn local. Bootstrap 10.000 lần, seed 20261115, resample cùng source ở hai arm, báo mean paired delta và percentile CI. CPU Kaggle để giữ evaluator FP32; không phải T8 evaluator mới.

Loại bỏ: lọc clip theo kết quả; coi CI chứa 0 là equivalence; so average của hai cohort khác nhau; đo seed floor từ precision difference; tải audio về Mac. Chỉ bỏ lớp bookkeeping seal của scorer bằng scratch directory, không thay phép tính hay binary.

Pilot: parity T0 đã PASS 16/16 mỗi mode. Trước scoring, kiểm hash/support 64 cặp và bootstrap hằng số có CI đúng hằng số trên Kaggle. Chưa có số precision; không đánh dấu H-T0c hoàn tất.

Sửa vận hành 15/11: r1 bị từ chối private mount, chưa compute. Dùng mirror đã có trên owner output cho r2; giữ model/source/wheel hash và kiểm trực tiếp trên Kaggle. Không đổi quyền hay tạo dataset mới.
