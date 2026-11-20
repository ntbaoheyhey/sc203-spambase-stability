# Scorer smoke và latent reload v33

Scorer fast-r1 đã trả đủ8 dòng trên4 nguồn DEV_FIT, không lỗi; bốn đối chứng C có Mel-SSIM=1, KL=0, LSD=0. Receipt `outputs/lanes/c3/provenance/c3-v33-score-fast-r1_verified.json` kiểm exact submitted source, source hashes, request/split/audio bindings, đủ row/arm và hash JSONL tái tạo. Đây là kiểm runtime/transport của API v1, chưa chứng nhận prefix API v1.1, E0 hoặc metric đầy đủ.

Reload-r1 kiểm8 record/49 file trên Kaggle, các tensor FP32 [2,64,645] và nạp giải mã VAE lại. Delta lớn nhất: S_FLOAT2.086162567138672e-06; Cv_FLOAT3.516674041748047e-06; S_PCM16 3.0517578125e-05, tương đương một mức lượng tử. Không khớp bitwise và chưa đo delta metric. Receipt `outputs/lanes/c3/provenance/c3-v33-latent-reload-r1_verified.json` kiểm binding của kết quả remote; không đọc tensor hoặc audio trên Mac. Đây là consumer job cùng owner, không thay consumer verification bằng account C2/C4.

GPU giờ0.085885 chỉ là worker154.593s nhân2 T4; không phải toàn thời gian session. Không có CI khoa học vì đây là đối chứng hạ tầng, không estimand hiệu quả phương pháp.

## API v1.1 và consumer DEV_FIT

Reference-check-r1 kiểm đủ 28 mục, 169 file, tensor FP32 [2,64,645] và 112 pin PCM trên Kaggle. Trên 4 nguồn đầu, S và Cv_FLOAT mỗi arm có một đối chiếu full 1.323.000 mẫu với prefix 1.320.960: cả 8 cặp có toàn bộ trường score fast bằng nhau chính xác. Phạm vi chỉ gồm các metric fast đã thực thi; không suy chứng nhận full/PQ/ViSQOL/vocal. Result SHA256 9da13fd1638c66ef00e153b410b181bac603ad00cb3da942ef03b514b23278ba. Consumer chạy cùng owner vanthinhh; metadata readback của C2/C4 không được gọi thành numerical consumer check.

PCM supplement: outputs/lanes/c3/provenance/devfit_reference_pcm_v33.json. Source/record/file pins giữ canonical S PCM16 và Cv_FLOAT = D(E(X)); không sửa latent release cũ.
