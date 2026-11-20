# Scorer smoke và latent reload v33

Scorer fast-r1 đã trả đủ8 dòng trên4 nguồn DEV_FIT, không lỗi; bốn đối chứng C có Mel-SSIM=1, KL=0, LSD=0. Receipt `outputs/lanes/c3/provenance/c3-v33-score-fast-r1_verified.json` kiểm exact submitted source, source hashes, request/split/audio bindings, đủ row/arm và hash JSONL tái tạo. Đây là kiểm runtime/transport của API v1, chưa chứng nhận prefix API v1.1, E0 hoặc metric đầy đủ.

Reload-r1 kiểm8 record/49 file trên Kaggle, các tensor FP32 [2,64,645] và nạp giải mã VAE lại. Delta lớn nhất: S_FLOAT2.086162567138672e-06; Cv_FLOAT3.516674041748047e-06; S_PCM16 3.0517578125e-05, tương đương một mức lượng tử. Không khớp bitwise và chưa đo delta metric. Receipt `outputs/lanes/c3/provenance/c3-v33-latent-reload-r1_verified.json` kiểm binding của kết quả remote; không đọc tensor hoặc audio trên Mac. Đây là consumer job cùng owner, không thay consumer verification bằng account C2/C4.

GPU giờ0.085885 chỉ là worker154.593s nhân2 T4; không phải toàn thời gian session. Không có CI khoa học vì đây là đối chứng hạ tầng, không estimand hiệu quả phương pháp.
