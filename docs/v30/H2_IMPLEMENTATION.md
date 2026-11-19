# H2-Q — hợp đồng triển khai grid TRAIN đã khóa

19/11/2026, trước inference/score H2-Q; H2-G chỉ đã có census riêng. Không đổi [prereg H2](prereg/H2.md) hoặc chọn length theo census. Localisation vẫn ưu tiên1.

Hai GPU packages8 nguồn trên aajayagh, đúng16 nguồn đầu của TRAIN64; chỉ mount stage/runtime/K1+ pilot gốc cùng owner. Sáu prefix10/20/20.1/25/29.9/30s đã khóa. Engine/core nguyên bytes từ K1+ pilot; mode EXACT/ OFFICIAL, seed0/Euler10/guidance1/mode-VAE/FP32/clamp và ghi decoded chunks giữ nguyên. Không PR5 clock hoặc restitch mới. Mỗi nguồn chạy8 executions mới: một ở10s, một ở20s, hai ở mỗi20.1/25/29.9s. 30s chỉ rehash và tham chiếu waveform gốc, không chạy lại.

Control10/20s có plan identity; S_off alias waveform/runtime S_on, giữ conceptual config riêng, không gọi hai quan sát độc lập hoặc zero runtime. Plans được assert trên Kaggle trong job nghiên cứu, không thêm numerical/parity fixtures. Với20.1/25/29.9s, nominal S_on dừng sau một chunk, S_off vẫn có chunk thứ hai; worker giữ raw decoded/stitch/output lengths. Metadata/hash/scientific source IDs được kiểm trước đọc waveform; không test access.

Scorer sau inference phải dùng common=min(input_frames,1320960), target10s cuối common, head10s và whole; raw/aligned common intersection C/X/S_off/S_on với xcorr±4410, không gain-fit. Length30 target bắt đầu879960 samples, khác tail K1+882000; phải chấm mới dù waveform dùng lại. Frozen evaluator/CLAP/PQ/ViSQOL/Mel-SSIM/KL giữ nguyên, không positional windows. Tất cả metric/bootstrap chỉ Kaggle. Chưa có scorer/aggregate hoặc quality verdict lúc khóa hợp đồng này.

CPU jobs H1/localisation đang chạy giữ nguyên. GPU H2 chỉ admit qua dispatcher sau commit package/quota thật,≤2GPU/5CPU/account tính cả QUEUED; không chiếm slot GPU localisation nếu phát sinh remedy ưu tiên1. Full16 và mọi length đủ trước overall WIN_SHORT_GRID/NULL_SHORT_GRID; thiếu là INCOMPLETE. Không suy census là gain chất lượng hoặc full-song generality.


## 2026-11-19T09:00:53.242415+00:00 — scoring và aggregate khóa trước outcome H2-Q

Hai inference COMPLETE/verified, mỗi job77 hashes. Sáu support giữ nguyên; scorer24shards (sáu length×bốn shard×bốn nguồn), owneraajayagh với mount gốc, ưu tiên sau localisation/H1. Entry bootstrap/cache giống scorer H1 đã COMPLETE; tạo parent tạm trước Extras. Không đổi metric functions/weights hoặc chạy fixture/parity. Head10s, tail10s cuối common, whole trên common; whole ViSQOL vẫn ba crop bằng nhau theo evaluator. Common intersection C/X/S_off/S_on theo mỗi length; CLAP cohort-level cùng owner.

Aggregate chỉ nhận đủ24shards verified, cùng16nguồn ở mọi length. Dùng một ma trận source draws10000×16, seed20261119, chia sẻ cho mọi length/metric/arm. Primary raw, aligned sensitivity; năm NI margins và OR tail-superiority nguyên prereg. Overall cần ít nhất2/3 length20.1/25/29.9 đạt gate, control alias10/20 đã kiểm và mọi length đủ primary/runtime. FAD draws lưu riêng từng length để giữ metadata dưới giới hạn collection, không transport. Runtime30 lấy records K1+ cũ; thiếu hardware pin lịch sử được báo, không claim hardware-matched speedup. Gate/waveform/alias không sửa theo kết quả H2-G hoặc score.

Static review chỉ AST, source/interface/pins, mapping/cohort và quy tắc đã prereg; không numerical execution trên Mac. [Mã aggregate](../../scripts/v30/h2_length_aggregate_worker.py), [preparer](../../scripts/v30/prepare_h2_length_score.py).
