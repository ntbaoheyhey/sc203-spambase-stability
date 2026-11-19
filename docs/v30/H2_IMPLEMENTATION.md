# H2-Q — hợp đồng triển khai grid TRAIN đã khóa

19/11/2026, trước inference/score H2-Q; H2-G chỉ đã có census riêng. Không đổi [prereg H2](prereg/H2.md) hoặc chọn length theo census. Localisation vẫn ưu tiên1.

Hai GPU packages8 nguồn trên aajayagh, đúng16 nguồn đầu của TRAIN64; chỉ mount stage/runtime/K1+ pilot gốc cùng owner. Sáu prefix10/20/20.1/25/29.9/30s đã khóa. Engine/core nguyên bytes từ K1+ pilot; mode EXACT/ OFFICIAL, seed0/Euler10/guidance1/mode-VAE/FP32/clamp và ghi decoded chunks giữ nguyên. Không PR5 clock hoặc restitch mới. Mỗi nguồn chạy8 executions mới: một ở10s, một ở20s, hai ở mỗi20.1/25/29.9s. 30s chỉ rehash và tham chiếu waveform gốc, không chạy lại.

Control10/20s có plan identity; S_off alias waveform/runtime S_on, giữ conceptual config riêng, không gọi hai quan sát độc lập hoặc zero runtime. Plans được assert trên Kaggle trong job nghiên cứu, không thêm numerical/parity fixtures. Với20.1/25/29.9s, nominal S_on dừng sau một chunk, S_off vẫn có chunk thứ hai; worker giữ raw decoded/stitch/output lengths. Metadata/hash/scientific source IDs được kiểm trước đọc waveform; không test access.

Scorer sau inference phải dùng common=min(input_frames,1320960), target10s cuối common, head10s và whole; raw/aligned common intersection C/X/S_off/S_on với xcorr±4410, không gain-fit. Length30 target bắt đầu879960 samples, khác tail K1+882000; phải chấm mới dù waveform dùng lại. Frozen evaluator/CLAP/PQ/ViSQOL/Mel-SSIM/KL giữ nguyên, không positional windows. Tất cả metric/bootstrap chỉ Kaggle. Chưa có scorer/aggregate hoặc quality verdict lúc khóa hợp đồng này.

CPU jobs H1/localisation đang chạy giữ nguyên. GPU H2 chỉ admit qua dispatcher sau commit package/quota thật,≤2GPU/5CPU/account tính cả QUEUED; không chiếm slot GPU localisation nếu phát sinh remedy ưu tiên1. Full16 và mọi length đủ trước overall WIN_SHORT_GRID/NULL_SHORT_GRID; thiếu là INCOMPLETE. Không suy census là gain chất lượng hoặc full-song generality.
