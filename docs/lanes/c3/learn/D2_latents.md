# D.2 — Latent SM5 và lưu trữ

Chọn FP32 theo cấu hình tác giả cho cả train và evaluation; không trộn APPROX vào một phía. Số đo TRAIN cũ trong `docs/v25/ENGINE_CHECK.md` cho thấy lệch ViSQOL và KL có CI không chứa 0; throughput của engine cũ không phải dự báo SM5 PR5.

Nguồn: [bài SonicMaster v3](https://arxiv.org/html/2508.03448v3), [infer_single PR5 đã pin](https://github.com/AMAAI-Lab/SonicMaster/blob/cdf43061f2474e54ec91bd0b4903eb3e5d15a229/infer_single.py), [Kaggle datasets](https://www.kaggle.com/docs/datasets), [Kaggle CLI dataset implementation](https://github.com/Kaggle/kaggle-cli/blob/main/docs/datasets.md). C4 đã chạy CLI SM5 nguyên bản; C3 dùng cùng source/asset pin và ghi rõ runtime package khác môi trường tác giả.

PR5 dùng VAE-native chunk 1.320.960 mẫu, overlap 440.320 và stride 880.640 ở 44.1 kHz. Input 30 giây có 1.323.000 mẫu nên có hai chunk. Phải lưu từng latent, start, valid samples và cách crossfade; không gọi một chunk là full song. VAE dùng posterior mode; Euler 10, guidance 1, seed 0, FP32 và TF32 theo tác giả. Huấn luyện dùng latent nguyên FP32, không mã hóa lại S để giả làm latent transformer.

Giữ S xuất PCM16 theo CLI tác giả, đồng thời lưu bản FLOAT trước export để đối chiếu decode và phục vụ loss. X/C giữ FLAC gốc; Cv là decode latent X theo cùng geometry. Lưu waveform full length, evaluator dùng support chung được pin. Dữ liệu lớn chỉ trên Kaggle; không tải qua Mac để chấm. Mỗi shard hoàn tất độc lập, ghi checksum/receipt từng mục trước mục tiếp; resume chỉ tái dùng đúng config/source/input hash.

Tài liệu Kaggle hiện nêu private storage tổng 200 GB và hỗ trợ tạo dataset từ notebook outputs. Đây là giới hạn tài khoản, không phải cam kết quota trống; kiểm dung lượng từng shard và thực trạng owner. Chia shard nhỏ, deduplicate C theo nguồn, dataset private và viewer add-only/readback. Không đưa credential vào notebook hoặc source bundle. Nếu không có server-side copy, chỉ dùng transport streaming đã kiểm checksum, không lưu audio/latent xuống Mac.
