# C2-v33

1. Mechanics r1 ERROR: DNS PyPI trước test. Giữ log; r2 dùng archive wheel private đã pin, chạy cả fixed probe/schema/resume tests mới.
2. Stage8 C3 đã phát hành; lấy private viewer/readback cho account chạy, bind result/FLAC/decoded PCM hashes. Smoke IAD 200 optimizer steps/8 nguồn trên T4; cùng fixed probe trước/sau.
3. Gửi code/recipe pin đã kiểm cho C4; C4 E2a/DFT0 và C2 E2b theo cùng LR1e-4/order/steps, chốt full recipe trước DEV_FIT. Không chạy lặp E2a.
4. C3 cần waveform DEV_FIT và scorer v33 cho nhiều arm. C2 thêm render theo PR5 và dùng harness ở pin; IAD.2 chưa hoàn tất trước smoke/harness integration.
5. E3 theo latent C3 NCT/SM5 PR5; quét w0/0.25/0.5/0.75/1 trên DEV_FIT rồi FREEZE/GATE_REQUEST C1. Không tự đọc DEV_GATE.
6. P1 tổng100 GPU-giờ/hai vòng, gồm30 dự trữ cho C4; cập nhật RUNS.csv cả failure. Tự làm A2; không đợi Antigravity.
