# E2: đã tiếp nhận điểm fast IAD và DFT0 trên cùng cohort

C4 đã kiểm độc lập 168 hàng điểm fast từ C3 trên cùng 28 cặp/bốn nguồn của baseline BLEND/M1. Chưa có tổng hợp theo nguồn, CI95 hoặc các endpoint PQ/full để kết luận hiệu quả hay đường Pareto.

C3 commit `f966382c65b6a6f4476d4ebd46ba9a2fd9195795`; scorer numerical giữ `aa1b21ce3106d75e6d771af9cf671dc9d2008ecc`. Script `scripts/lanes/c4/intake_v33_e2_fast_scores.py` đã kiểm từng request, source tại submission, private/version/source/result qua API và mọi row binding. C/X có cùng file hash và decoded PCM hash với baseline; đường dẫn mount khác nhau giữa staging và latent. Reference record và identity canonical vẫn giống nhau. Không tải waveform/checkpoint hoặc tính lại metric trên Mac.

| Arm | n nguồn / cặp | Hàng điểm fast | CI95 theo nguồn |
|---|---:|---:|---|
| C_ORACLE_ROUNDTRIP | 4 / 28 | 28 | Chưa có |
| IAD_ORACLE w=0,25 | 4 / 28 | 28 | Chưa có |
| IAD_ORACLE w=0,5 | 4 / 28 | 28 | Chưa có |
| IAD_ORACLE w=0,75 | 4 / 28 | 28 | Chưa có |
| IAD_ORACLE w=1 | 4 / 28 | 28 | Chưa có |
| DFT0_ORACLE | 4 / 28 | 28 | Chưa có |

IAD result SHA256 `89d3512110dc2abb2f3932ffb0695a87d0b78a5c6575900faa32e9f4df4f8bb2`, private version 1 `vanthinhh/sc203-c3-v33-iad-e2-fast-r1`. Bản sao: `outputs/lanes/c4/scores/v33_iad_e2_fast_p001/rows.jsonl` và `intake.json`.

DFT0 result SHA256 `713a97170b03a44a44e6bb126b3b9ed6d6e5ee25d6ebd27d39db5e5d4e6e3a67`, private version 1 `vanthinhh/sc203-c3-v33-dft0-e2-fast-r1`. Bản sao: `outputs/lanes/c4/scores/v33_dft0_e2_fast_p001/rows.jsonl` và `intake.json`.

Các endpoint hiện có là Mel-SSIM, Multi-Mel-SNR, LSD, KL và proxy lỗi theo loại. Raw alignment, không gain fit; support [0,1320960), stereo 44,1 kHz. PQ, ViSQOL, vocal supplement và FAD chưa có trong các bảng fast này. C3 đang làm bảng sáu arm theo nguồn/nhóm/loại/vocal và các delta ghép cặp; C4 không tự tính trung bình hoặc bootstrap.

Cả hai arm dùng E2 oracle, checkpoint fresh400 bước/64 nguồn TRAIN; không thay bằng checkpoint smoke. DFT0 train 78.122.626 tham số, IAD train 229.856, nên khớp dữ liệu/bước/hyperparameters nhưng không là isolated-X ablation ở cùng capacity. Không chọn w, alpha, luật cổng hoặc panel từ fast-only; không đọc DEV_GATE/CONFIRM/OFFICIAL.
