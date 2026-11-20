# IAD v33 — thiết kế vòng 1

Kết luận: vòng 1 dùng năm residual adapter nhận đặc trưng X từ encoder Oobleck đóng băng. Thiết kế này kiểm được đường hồi quy decoder; chưa có số chất lượng DEV_FIT hay bằng chứng vượt G1.

## 1. Phạm vi và nguồn

Theo REQUEST_C2_v33.md; Method B nhánh N vẫn đóng. Antigravity không khả dụng, C2 tự đọc nguồn. C1 quyết G0/G1; C3 sở hữu split và harness. Sáu ghi chú học và nguồn nằm trong learn/; source code/hash tại outputs/lanes/c2/literature/v33/.

Kiến trúc đối chiếu [stable-audio-tools](https://github.com/Stability-AI/stable-audio-tools/blob/3241adba4fc2a85cf5b29d9eb68d42f40a28e820/stable_audio_tools/models/autoencoders.py), [Diffusers 0.35.1](https://github.com/huggingface/diffusers/blob/v0.35.1/src/diffusers/models/autoencoders/autoencoder_oobleck.py), [SonicMaster inference](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/infer_single.py). VAE config SHA256: 858b6cce27aa1b2d1e8d331734d2d9690d9ea1dad2fb1e6bd23ee67a61058ad9; weights: 2131cdb52020b2473707465449d8bdb4f6cca61c93150a947baca02bc58ffd7b. Đây là pin từ base_assets_binding.json; runtime phải kiểm lại bytes.

## 2. Sơ đồ tensor và điểm chèn

Stereo 44.1 kHz, latent 64 kênh, hop 2048. Encoder gồm conv7, năm block residual dilation 1/3/9 + Snake + strided conv, rồi Snake/conv3 tới posterior 128 kênh. Dùng mean/mode, không sample và không scaling kiểu Stable Diffusion ảnh.

| Decoder | Kênh | Số mẫu so với waveform L | Đặc trưng X |
|---|---:|---:|---|
| conv1(z) | 2048 | L/2048 | Không chèn |
| block 0, up 8 | 1024 | L/256 | encoder.block[3] |
| block 1, up 8 | 512 | L/32 | encoder.block[2] |
| block 2, up 4 | 256 | L/8 | encoder.block[1] |
| block 3, up 4 | 128 | L/2 | encoder.block[0] |
| block 4, up 2 | 128 | L | encoder.conv1 |
| Snake + conv7 | 2 | L | Waveform |

Mỗi block decoder gồm Snake, ConvTranspose1d và ba residual unit. Adapter đặt sau cả block, trước block tiếp theo. L phải chia hết 2048; không nội suy X feature để che sai support.

Công thức: h' = h + w*A(e_X,h). A gồm hai projection 1x1 tới width 32, concatenate, conv3 64→32, SiLU, projection 1x1 tới kênh h. Projection cuối khởi tạo weight/bias bằng 0. Tổng dự kiến 229,856 tham số; runtime đếm lại. Encoder X chạy no_grad; decoder đóng băng nhưng gradient xuyên qua nó tới adapter.

Chọn feature VAE nhiều tầng vì có sẵn và giữ chi tiết trước bottleneck. Chưa dùng encoder riêng: thêm biến khó quy nguyên nhân và cần train nhiều hơn. Không pooling waveform kiểu F0 cũ. Chưa thêm prompt/vocal trước G1. w=0 gọi thẳng decoder gốc, không thực hiện nhánh X.

## 3. Nhánh không X và latent nguồn

--no-x mở toàn bộ decoder để E2a/DFT0 fine-tune, encoder vẫn đóng băng; loader và forward không đọc X. Không có adapter ở nhánh này. Đây là baseline full fine-tuning, không phải ablation đồng số tham số. Báo số tham số và GPU-giờ thực tế; C4 dùng cùng loader/loss/crop/checkpoint. w chỉ áp dụng IAD có base đóng băng; DFT0 sau train không có bảo đảm w=0.

--latent-source oracle tính E(C_window).mode(), chỉ là oracle. --latent-source sonic đọc z-hat .npy CT đã pin từ C3, không đổi solver/steps hay lấy latent từ C để giả làm E3.

## 4. Crop, loss và train

Khởi đầu 96 latent frames = 196,608 mẫu (4.458 s); halo 16 frames mỗi bên, loss trên 131,072 mẫu giữa (2.972 s). Start chia hết 2048. C/X/z cùng origin/support; không pad đuôi vào metric. Oracle encode cả window có halo; cached SonicMaster latent giữ ngữ cảnh sinh gốc. Phải ghi khác biệt biên này, không claim hai ngữ cảnh tương đương tuyệt đối.

Loss = waveform L1 + trung bình MR-STFT spectral convergence/log-magnitude L1, FFT 512/1024/2048, hop n/4, Hann, center=False; mọi phép phổ FP32. Không fit gain, shift hay normalize theo C. [Loss audio](learn/audio_losses.md) giải thích chọn chưa dùng GAN/mel/PQ loss. Đây là lựa chọn vòng 1, không phải reproduction loss VAE.

AdamW, lr 1e-4 cho cả IAD và DFT0, cùng số optimizer steps, dữ liệu, thứ tự lấy mẫu, seed, crop, loss và precision. Đề xuất lr 1e-5 riêng cho DFT0 đã bị C4/C1 bác trước mọi run và được thay thế bởi lr chung này. Nếu DFT0 lỗi ở lr chung, giữ và báo failure; không hạ riêng baseline. Batch 1, accumulation 4, seed 20333. FP32 smoke trước, FP16+GradScaler tùy chọn phải đổi đối xứng và có parity/runtime receipt. Checkpoint non-reentrant từng block; không deepcopy weight_norm. 200 bước là smoke, chưa là ngân sách E2/E3 đầy đủ.

Smoke bắt buộc: 200 optimizer steps, đúng tám nguồn từ POOL_TRAIN do C3 cấp; so mean loss đầu/cuối và fixed probe để tránh nhiễu do sampling. Test synthetic chỉ kiểm mechanics, không được báo là smoke tám nguồn thật.

## 5. Checkpoint, Kaggle và ngân sách

Trainer lưu model học, AdamW, scaler, RNG, step, recipe/hash và elapsed time nguyên tử. Resume cùng recipe, hash checkpoint đã biết; loader lấy mẫu theo seed+global step. Checkpoint mỗi 50 bước; chừa 120 giây và xử lý SIGTERM. Session tối đa 11 giờ, còn phụ thuộc quota thật. Lưu checkpoint trên output/dataset private Kaggle, không về Mac.

Ngân sách P1 tối đa 100 GPU-giờ và hai vòng thiết kế. Phân bổ kế hoạch: C4 E2a 10, C2 E2b 10; E3 vòng 1 gồm IAD 20 và C4 DFT0 20; render/eval 10, dự phòng vòng 2 30 GPU-giờ. C2 dự trữ 30 GPU-giờ của C4 trong ledger và không dùng phần đó. Quyền chạy E2a gửi C4 để tránh chạy trùng. Smoke nằm trong arm tương ứng; failed run vẫn tính. Trước E2/E3 đầy đủ phải khóa cùng số bước theo throughput smoke; cap giờ không thay cho matched optimizer steps. Không dùng budget không tiêu của lane khác để tự gia hạn.

Tính GPU-giờ theo toàn session × số GPU được cấp, không chỉ kernel train. job_c2.py cần bỏ ngoại lệ v25 FOCUS đối với v33 để server timeout không vượt forecast. Submit phải qua lease/capacity gồm QUEUED/quota/exact-ref guards.

Ledger ban đầu tính bảo thủ toàn bộ timeout × 2 T4 cho từng intent đã submit, kể cả failure/acceptance chưa rõ; chưa hoàn lại phần không dùng khi chưa có thời gian session chính xác. Policy ở outputs/lanes/c2/v33_budget.json. Wheel runtime dùng archive private đã pin; không phụ thuộc PyPI trong worker. Lần mechanics r1 lỗi DNS trước mọi test được giữ nguyên.

## 6. Đánh giá và rủi ro

Chỉ POOL_TRAIN và DEV_FIT; C2 không mở DEV_GATE. C3 phải cấp schema/pin trước train. Renderer xuất FLOAT và record support/hash, raw peak, tỷ lệ clipping; chính sách clamp phải khớp S/harness C3 trước so sánh. Test parity kiểm raw D(z).

E2a/E2b báo năm nhóm của C3, n theo nguồn và CI theo nguồn. E3 quét w 0/0.25/0.5/0.75/1, cùng checkpoint/latent/support, so blend X/S và M1. Không coi w tạo Pareto đơn điệu. Metric C3 gồm fidelity, quality và từng lỗi để phát hiện chép lỗi X; không chọn bằng Mel-SSIM riêng.

Checkpoint SM đã thấy TRAIN: không claim unseen music. Yêu cầu C1 tóm tắt distribution gap từ số được phép chia sẻ; không tự đọc test60/OFFICIAL. Chỉ cân nhắc latent perturbation sau DEV_FIT, ghi trước vòng thiết kế sau; EXT chỉ đánh giá. Kiểm lag, length, gain trước diễn giải khoa học.

## 7. Điều còn cần kiểm

Cần parity trên model/weights thật, gradient/resume tests, smoke T4 200 bước/tám nguồn, C3 schema/harness integration và bảng E2. Tài liệu này không chứng nhận các mục chưa chạy. G0 phải phân biệt DisCoder, AudioGAR và VoiceBridge; không claim first input-aware audio decoder.
