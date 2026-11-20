# Handoff C2-v33

Đọc REQUEST_C2_v33.md qua WAKE_READS.md, STATE_C2.md và INBOX_C2 trước khi tiếp tục. Người dùng đã yêu cầu tiếp tục; Antigravity không khả dụng, C2 tự làm A2. N vẫn đóng, không V/T.

Mechanics r1 lỗi DNS PyPI trước mọi test; giữ evidence. R2 offline đã COMPLETE trên Kaggle CPU, 7/7 tests + pinned VAE parity pass: zero/w0 max_abs0, adapter229856. Proof ở outputs/lanes/c2/iad_mechanics_verified_v33.json. Đây chưa là 200-step TRAIN smoke hoặc DEV_FIT quality.

Training code pin và argv chung: outputs/lanes/c2/shared_smoke_recipe_v33.json, docs/lanes/c2/DFT0_HANDOFF_v33.md. C4 nhận E2a/DFT0; C2 E2b. LR1e-4 chung, FP32/TF32TrueTrue, seed20333, batch1/accum4, frames96/halo16, fixed probe8 trước/sau lưu trong checkpoint. Smoke r1 PREPARED; chỉ submit sau lease/capacity/quota/exact-ref và committed pins. Runtime dùng wheel private offline, không PyPI.

C3 stage8 đã cấp viewer sirvesta128 và đọc lại metadata; source/audio hashes được kiểm trên Kaggle. DEV_FIT waveform/scorer còn phát triển. Renderer C2 theo PR5 đã viết nhưng chưa numerical validation hoặc harness integration; không gọi IAD.2 xong. C1 G0 DIFFERENTIATE có FlashSR/BaME: không claim first decoder nhìn input.

P1 cap100 gồm30 dự trữ C4; ledger tính bảo thủ toàn server_timeout×2T4, failure vẫn tính. Đúng một C2 dispatcher collect-only dưới caffeinate; automation cũ giữ PAUSED. Raw kernel logs còn local/private remote, không stage vì hook absolute_path; failure summaries và hashes được commit. Không xóa evidence.
