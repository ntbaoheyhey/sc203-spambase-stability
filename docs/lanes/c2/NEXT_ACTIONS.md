# C2-v33

1. IAD.1: đọc Oobleck pin, SonicMaster encode/decode, CFW StableSR/CodeFormer; sáu ghi chú học và IAD_DESIGN.md.
2. IAD.2: code zero-init, w, --no-x, oracle/sonic latent, train/checkpoint/resume; parity và smoke 200 bước/8 nguồn TRAIN trên Kaggle.
3. IAD.3: E2a no-X và E2b có-X trên split C3, báo 5 nhóm lỗi; ghi RUNS.csv và gửi FINDING khi có số.
4. IAD.4: E3 khi có latent; quét w, đối chiếu baseline DEV_FIT.
5. IAD.5: FREEZE và GATE_REQUEST; không tự chấm DEV_GATE.
6. Tối đa hai vòng thiết kế và 100 GPU-giờ P1; không phụ thuộc Antigravity.
