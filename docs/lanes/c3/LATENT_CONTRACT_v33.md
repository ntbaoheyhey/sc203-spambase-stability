# Hợp đồng latent v33

Latent train và evaluation đều là đầu ra transformer SM5 PR5 ở FP32, với cùng source/asset/config; chưa có dataset được phát hành khi hợp đồng này được viết.

- Upstream PR5: `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`. Euler 10, guidance 1, seed 0, duration 30, VAE posterior mode, FP32, TF32 như CLI tác giả. Không dùng legacy SkipChunk engine hoặc APPROX thay cho PR5.
- Chọn precision từ phép đo TRAIN n=64 đã có: APPROX−EXACT ViSQOL −0,049055, CI95 [−0,106971; −0,005363]; KL×1000 +0,098879, CI95 [0,006344; 0,230213]. Nguồn `outputs/v25/jobs/t0-score-r2/collected/t0-score/result.json`, SHA256 `83fe1d49667fe78ce4bf52ae33238196b03fba69fed3475ce24145895d1ff60f`. Đây không phải phép đo mới hoặc chứng minh parity SM5.
- Mỗi item lưu `z_hat` theo chunk ở dạng `[chunks, channels, latent_frames]`, `z_x`, prompt gốc, source ID, row ID, split, 19-type/5-group metadata, hidden clipping, starts/valid lengths, model/config/input/output hashes.
- Với input 1.323.000 mẫu: chunk 1.320.960, overlap 440.320, starts [0, 880640], valid lengths [1320960, 442360], latent 645 frame/chunk. Không đếm chunk thành nguồn độc lập. Loss của consumer phải xử lý padding/overlap theo metadata; C3 không chỉnh phương pháp C2.
- X/C giữ FLAC gốc và hash waveform decode; S author PCM16 giữ đúng CLI. S_FLOAT giữ float trước lượng tử hóa để kiểm zero-adapter; không gọi S_FLOAT là file CLI. Cv FLOAT = D(E(X)) với posterior mode, cùng chunk/crossfade/clamp. C2/C4 phải ghi rõ representation được dùng; scorer dùng chung transport, không tự sửa export của S.
- Lưu đủ 1.323.000 mẫu ở 44.1 kHz stereo. Default parity/scoring support là `[0,1320960)` như C1; đủ full support vẫn được giữ cho phân tích full-length đã định trước. Không pad silence rồi chấm như output thật. `author_export=PCM_16`, `internal_export=FLOAT` là hai trường riêng.
- Đầu tiên release 5.000 POOL_TRAIN, sau đó prefix 20.000. DEV_FIT và các reference S/latent DEV_GATE/CONFIRM được staging sau C1 ACK split; không chấm arm cổng nếu chưa GATE_REQUEST/FREEZE. POWER_RESERVE không staging.
- Shard resume chỉ đọc receipt đúng split lock và source/config hashes, kiểm tất cả tensor/audio hashes trước skip. Dữ liệu lớn và checkpoint chỉ nằm trong private Kaggle outputs/datasets. Dataset release xong khi viewer của C2 đọc lại được manifest và object hashes.
