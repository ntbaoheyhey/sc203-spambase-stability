# Thiết kế IAD của C2

Vòng một đã khóa E3 ở w=0,25. Vòng hai đã khóa `prompt-vocal` ở w=0,50 và đã huấn luyện, render đủ hai ablation `no-prompt` và `no-vocal` trên cùng quy trình. G1 đang đóng. Các mục 1–7 ghi thiết kế và quá trình kiểm vòng một theo v33. [Phép thử E2 trên bốn nguồn](E2_PAIRED_FAST_v33.md) · [Thiết kế vòng hai và kết quả DEV_FIT32](METHOD_DRAFT_v33.md#điều-kiện-nhãn-lỗi-stem-giọng-và-điểm-vận-hành)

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

Chọn feature VAE nhiều tầng vì có sẵn và giữ chi tiết trước bottleneck. Chưa dùng encoder riêng: thêm biến khó quy nguyên nhân và cần train nhiều hơn. Không pooling waveform kiểu F0 cũ. Vòng 1 dùng X. V34 chuẩn bị cổng theo loại lỗi và nhánh vocal để smoke trước khi chọn vòng 2. w=0 gọi thẳng decoder gốc, không thực hiện nhánh X.

## 3. Nhánh không X và latent nguồn

--no-x mở toàn bộ decoder để E2a/DFT0 fine-tune, encoder vẫn đóng băng; loader và forward không đọc X. Không có adapter ở nhánh này. Đây là baseline full fine-tuning, không phải ablation đồng số tham số. Báo số tham số và GPU-giờ thực tế; C4 dùng cùng loader/loss/crop/checkpoint. w chỉ áp dụng IAD có base đóng băng; DFT0 sau train không có bảo đảm w=0.

--latent-source oracle tính E(C_window).mode(), chỉ là oracle. --latent-source sonic yêu cầu contract hash C3 và đọc riêng z_hat từ NPZ dạng NCT [2,64,645]. Không flatten hai chunk chồng lấp và không đọc z_x. Loader giữ chunk_index, start mẫu và frame trong cả sampling lẫn fixed probe/resume. Renderer dùng từng latent chunk nguyên bản, không encode C để thay E3.

Đơn vị lấy mẫu là nguồn; chọn biến thể đều trong nguồn, rồi chọn đều trên các cặp (chunk, cửa sổ) có đủ mẫu thật thuộc common support. Với crop96 có 550 cửa sổ của chunk0 và120 của chunk1. Overlap có hai biểu diễn latent theo ngữ cảnh chunk, được giữ riêng; không coi chunk là nguồn độc lập. Đây là policy vòng1 trước outcome E3, dùng giống nhau cho IAD/DFT0. Cửa sổ cuối chunk1 không được ăn padding hoặc vượt support1.320.960.

## 4. Crop, loss và train

Khởi đầu 96 latent frames = 196,608 mẫu (4.458 s); halo 16 frames mỗi bên, loss trên 131,072 mẫu giữa (2.972 s). Start chia hết 2048. C/X/z cùng origin/support; không pad đuôi vào metric. Oracle encode cả window có halo; cached SonicMaster latent giữ ngữ cảnh sinh gốc. Phải ghi khác biệt biên này, không claim hai ngữ cảnh tương đương tuyệt đối.

Loss = waveform L1 + trung bình MR-STFT spectral convergence/log-magnitude L1, FFT 512/1024/2048, hop n/4, Hann, center=False; mọi phép phổ FP32. Không fit gain, shift hay normalize theo C. [Loss audio](learn/audio_losses.md) giải thích chọn chưa dùng GAN/mel/PQ loss. Đây là lựa chọn vòng 1, không phải reproduction loss VAE.

AdamW, lr 1e-4 cho cả IAD và DFT0, cùng số optimizer steps, dữ liệu, thứ tự lấy mẫu, seed, crop, loss và precision. Đề xuất lr 1e-5 riêng cho DFT0 đã bị C4/C1 bác trước mọi run và được thay thế bởi lr chung này. Nếu DFT0 lỗi ở lr chung, giữ và báo failure; không hạ riêng baseline. Batch 1, accumulation 4, seed 20333. FP32 smoke trước, FP16+GradScaler tùy chọn phải đổi đối xứng và có parity/runtime receipt. Checkpoint non-reentrant từng block; không deepcopy weight_norm. 200 bước là smoke, chưa là ngân sách E2/E3 đầy đủ.

Smoke bắt buộc: 200 optimizer steps, đúng tám nguồn từ POOL_TRAIN do C3 cấp; so mean loss đầu/cuối và fixed probe để tránh nhiễu do sampling. Test synthetic chỉ kiểm mechanics, không được báo là smoke tám nguồn thật.

## 5. Checkpoint, Kaggle và ngân sách

Trainer lưu model học, AdamW, scaler, RNG, step, recipe/hash và elapsed time nguyên tử. Resume cùng recipe, hash checkpoint đã biết; loader lấy mẫu theo seed+global step. Checkpoint mỗi 50 bước; chừa 120 giây và xử lý SIGTERM. Session tối đa 11 giờ, còn phụ thuộc quota thật. Lưu checkpoint trên output/dataset private Kaggle, không về Mac.

Ngân sách P1 tối đa 100 GPU-giờ và hai vòng thiết kế. Phân bổ kế hoạch: C4 E2a 10, C2 E2b 10; E3 vòng 1 gồm IAD 20 và C4 DFT0 20; render/eval 10, dự phòng vòng 2 30 GPU-giờ. C2 dự trữ 30 GPU-giờ của C4 trong ledger và không dùng phần đó. Quyền chạy E2a gửi C4 để tránh chạy trùng. Smoke nằm trong arm tương ứng; failed run vẫn tính. Trước E2/E3 đầy đủ phải khóa cùng số bước theo throughput smoke; cap giờ không thay cho matched optimizer steps. Không dùng budget không tiêu của lane khác để tự gia hạn.

Tính GPU-giờ theo toàn session × số GPU được cấp, không chỉ kernel train. job_c2.py đã tách v33 khỏi ngoại lệ v25 FOCUS; server timeout bị chặn bởi cap đã khai báo và quota thực. Submit phải qua lease/capacity gồm QUEUED/quota/exact-ref guards.

Ledger tính bảo thủ toàn bộ timeout × 2 T4 cho từng intent đã submit, kể cả failure/acceptance chưa rõ; chưa hoàn lại phần không dùng khi chưa có thời gian session chính xác. Policy ở outputs/lanes/c2/v33_budget.json. Wheel runtime dùng archive private hoặc cùng năm wheel byte-identical sẵn trong K0, kiểm hash/size rồi cài offline. Mechanics r1 lỗi DNS trước test; smoke GPU r1 không thấy driver trước training. Hai lỗi không là scientific failure. Smoke r2 giữ nguyên recipe/code khoa học và đã VERIFIED200 bước/8 nguồn trên hai T4. Fixed TRAIN probe giảm; không phải chất lượng held-out. Full E2b khởi tạo mới đã VERIFIED đủ 400 bước/64 nguồn TRAIN trên hai T4 sau C4-056 ACK. Tất cả loss/gradient hữu hạn; fixed TRAIN probe n=8 từ 1.5716936886310577 xuống 1.257342368364334 chỉ diagnostic. Proof iad_e2b_verified_v33.json đã push tại fc00886143612c8bbe60612423e33ff43e4449ed. E2b charged/reserved 10/10, không được tự thêm session. Render 28 cặp × 5 mức w đã hoàn tất trong timeout 1.800 giây và đã tính 1 GPU-giờ; bảng fast cùng CI95 thăm dò có trong E2_PAIRED_FAST_v33.md. Full scoring E2 đang RUNNING theo quyền một lần save C2-086 và dự trữ 4 GPU-giờ, chưa có kết quả full.

E3 vòng 1 đã khóa đối xứng với C4 tại shared_e3_recipe_v33.json: 2.000 bước trên 147 nguồn, server 14.400 giây/trainer 14.220 giây, giữ 8 GPU-giờ cho session đầu trong cap 20 của mỗi arm. C3 cấp manifest COMPLETE riêng cho prefix; shard gốc vẫn PARTIAL_CHECKPOINT. Consumer CPU đã kiểm đủ147 tensor/PCM/native crops,12/12 synthetic controls; proof ở iad_e3_consumer_verified_v33.json. E3-r1 từ093965630e8dae61e299f6906c386f588042cf3d nay đã COMPLETE/VERIFIED2000 bước/147 nguồn/8000 native windows/actual2T4 tại cbfc8625cf. Render cùng 28 cặp ở năm mức w đã hoàn tất với 140 waveform. C3 giữ phần chấm chất lượng. Không warm-start từ E2 hoặc smoke; code khoa học NCT giữ pin dae668e5c6. Recipe được khóa trước outcome; số training chỉ là diagnostic, không chứng minh efficacy E3.

## 6. Đánh giá và rủi ro

Chỉ POOL_TRAIN và DEV_FIT; C2 không mở DEV_GATE. C3 phải cấp schema/pin trước train. Renderer xuất FLOAT và record support/hash, raw peak, tỷ lệ clipping; chính sách clamp phải khớp S/harness C3 trước so sánh. Test parity kiểm raw D(z).

E2a/E2b báo năm nhóm của C3, n theo nguồn và CI theo nguồn. E3 quét w 0/0.25/0.5/0.75/1, cùng checkpoint/latent/support, so blend X/S và M1. Không coi w tạo Pareto đơn điệu. Metric C3 gồm fidelity, quality và từng lỗi để phát hiện chép lỗi X; không chọn bằng Mel-SSIM riêng.

Checkpoint SM đã thấy TRAIN: không claim unseen music. Yêu cầu C1 tóm tắt distribution gap từ số được phép chia sẻ; không tự đọc test60/OFFICIAL. Chỉ cân nhắc latent perturbation sau DEV_FIT, ghi trước vòng thiết kế sau; EXT chỉ đánh giá. Kiểm lag, length, gain trước diễn giải khoa học.

## 7. Các phép kiểm vòng một trong v33

Kaggle CPU đã qua7 mechanics tests cộng VAE pin thật; renderer synthetic nâng tổng lên9, w0 max error0. NCT trainer/probe/render đã qua consumer Kaggle CPU: 12/12 tests và byte/tensor/native-crop verification tám nguồn thật, result9830700d801353aa19006e895bf2bc8bc6ff2a857f04395b73c5328fd7e25440. Không model/quality call trên dữ liệu thật trong consumer. Smoke T4 200 bước/tám nguồn đã hoàn thành và được kiểm. CPU checkpoint readback khôi phục chính xác40 learned tensors/229856 tham số và optimizer/scaler. Full E2 render thật và fast scoring đã hoàn tất; actual GPU resume và full quality vẫn cần kết quả riêng. Proof: outputs/lanes/c2/iad_smoke_verified_v33.json, iad_checkpoint_verified_v33.json và E2_PAIRED_FAST_v33.md.

G0 của C1 là DIFFERENTIATE: FlashSR đã đưa LR waveform feature nhiều tầng vào decoder để phục hồi audio/music; BaME dùng degraded phase và chọn theo quality. Không claim first input-aware/music decoder hoặc novelty của multilevel injection. Phân biệt cần chứng minh là frozen SonicMaster/Oobleck adapter, phục hồi đa lỗi và frontier ở cùng PQ kèm kiểm sao chép lỗi X; việc huấn luyện đầy đủ vòng 2 phụ thuộc đường Pareto DEV_FIT32 và FOCUS. G1 chưa mở.

Cập nhật E2 inference: full checkpoint đã nạp trên actual2T4 và render đủ140 waveform/28pairs/4DEV_FITsources ở năm mức w; metadata/hash/native support/FLOAT verification PASS. E2_RENDER_v33.md giữ proof và request C3. Đây đóng kiểm thử render thật, chưa đóng quality hoặc actual GPU resume.

## Kiến trúc vòng hai đã khóa

Mỗi tầng dùng g = sigmoid(Wt + b), với t là vector 19 nhãn đa trị của biến thể. Ở đối chứng no-prompt của H-C1, decoder dùng t = 0 và giữ bias tầng. Cả ba arm tái sử dụng ẑ sinh từ cùng X và cùng câu hướng dẫn trong trường prompt của biến thể. H-C2 lấy vocal HTDemucs của cả clip X, qua cùng encoder Oobleck đóng băng và một Fusion riêng tại năm tầng. Công thức hiệu chỉnh là w nhân tổng g lần residual từ X và residual từ vocal. Bản bỏ vocal dùng tensor bằng 0 cùng chiều dài. Hai phép bỏ nhánh giữ cùng số tham số. Smoke native đã kiểm support, gradient và đường w = 0 trên hai nguồn TRAIN và hai nguồn DEV_FIT. Ba cấu hình có cùng 459.812 tham số học. Trong lưới DEV_FIT32 có 88/224 biến thể mang tổ hợp nhãn chưa xuất hiện trong release TRAIN của adapter. [Độ phủ nhãn](learn/prompt_gate.md) · [Output smoke](../../../outputs/lanes/c2/jobs/c2-v34-round2-smoke-r1/collected/iad-round2-smoke/result.json) Quyết định huấn luyện vòng 2 dùng số E3, đối chứng và baseline theo FOCUS đã khóa.

Khi kiểm tra một decoder có thêm nhánh vocal bằng phép hoán vị X, cả đường waveform và đường stem phải nhận cùng bài cho. Prompt vẫn mô tả nhiệm vụ của bài đích. Unit test ghép một đích mang nhãn dark với một nguồn cho mang nhãn volume và kiểm riêng nhãn đưa vào cổng cùng file đầu vào của bộ tách.

Packager dùng cùng release 147 nguồn, seed 20333 và 2.000 bước cho ba cấu hình đã smoke. Lệnh `package_v34.py <job> --task train-round2 --variant <cấu hình> --account <account> --timeout <giây>` nhận `prompt-vocal`, `no-prompt` hoặc `no-vocal`. Một job tiếp tục qua `--resume-job` giữ recipe và checkpoint của cùng cấu hình. Sau khi có checkpoint đủ bước, `--task render --x-source x --training-job <job hoàn tất>` lấy đủ tám nhóm DEV_FIT32. Hai cấu hình dùng stem nạp các wheel và weight HTDemucs đã pin như trong smoke. Cấu hình vocal null đưa tín hiệu bằng 0 qua nhánh encoder. Kiểm thử packager chạy trên metadata tạm của cả ba cấu hình. [Packager](../../../scripts/lanes/c2/package_v34.py) · [Kiểm thử TRAIN và render](../../../tests/lanes/c2/test_round2_packaging_v34.py)

Nếu cần vòng hai, C2 ưu tiên thử cổng theo loại lỗi H-C1 với loss tái tạo E3. Trên các biến thể xband đơn ở DEV_FIT, cùng w = 0,25, E3 nhận X tăng cả hai thước đo fidelity và sai số cosin so với IAD-S. Cặp `prompt-vocal` và `no-prompt` giữ cùng stem, kiến trúc và lịch huấn luyện để đo tác dụng của nhãn. Cặp `prompt-vocal` và `no-vocal` giữ cùng cổng theo nhãn để đọc endpoint vocal riêng cho từng separator. Đối chiếu E3 của vòng một với blend đủ 32 nguồn vẫn là căn cứ quyết định có chạy thí nghiệm đầy đủ. [Hiệu theo loại lỗi và căn cứ chọn phép thử](DECISIONS.md)

Đầu vào vocal chính của H-C2 dùng HTDemucs, model `955717e8`, với cache stem toàn clip đã được smoke. C4-v34-002 cung cấp đối chiếu thời gian trên hai clip X TRAIN. SCNet-small là lựa chọn dự phòng nếu cần một cấu hình dùng bộ tách này từ huấn luyện tới render. Phép đánh giá của C3 giữ HTDemucs, SCNet-small và Mel-Band RoFormer riêng rẽ cho cùng bản phối. [Ghi chú separator của C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b1b851777e888d74a0c8c237def62cbbb6fe394e/docs/lanes/c4/SEPARATOR_NOTE_v34.md) · [Lý do chọn đầu vào](learn/vocal_features.md)

Nếu dùng vòng hai cho H-C1, đánh giá cặp có nhãn/bỏ nhãn trên cả mask xband đơn và các biến thể FOCUS còn lại. Với E3 hiện tại ở w = 0,25 và IAD-S tại cùng PQ, phần ngoài xband đơn đóng góp +0,02766 Mel-SSIM và +0,51823 dB Multi-Mel-SNR vào hiệu FOCUS tính trên 28 nguồn/140 biến thể. Chín biến thể xband đơn cũng đóng góp +0,00528 Mel và +0,04279 dB, đồng thời có sai số cosin E3 cao hơn ở phép so cùng w. Giữ cùng loss và nhánh stem giữa hai arm để đo liệu cổng học được có giảm sai số phổ và giữ được các lợi ích này hay không. [Phân rã ghép theo nguồn và CI95](../../../outputs/lanes/c2/v34_xband_panel_contribution.csv)

Quyết định vòng hai đã chốt sau lưới 11 mức đủ cả DEV_FIT32 và FOCUS ở C3-v34-074. Ba arm dùng HTDemucs hoặc nhánh vocal bằng 0 và cùng recipe 2.000 bước. Điểm vận hành cuối sẽ được chọn từ các sweep thực dụng trên DEV_FIT32. [Đối chiếu năm mức và lý do chọn H-C1](DECISIONS.md)

Mỗi cấu hình vòng hai có một gói chấm trên 32 nguồn ở đủ năm mức w. H-C1 ghép PLABELS/VSTEM với PNULL/VSTEM. H-C2 ghép PLABELS/VSTEM với PLABELS/VNULL. Gói của ứng viên dùng checkpoint full đã đăng ký ở C2-142, và cả ba gói dùng checkpoint E3 đã khóa ở C2-141 làm mốc. Khi PCM trùng ở cùng w, C và X, C3 có thể dùng lại điểm E3. Mỗi waveform trỏ tới shard đã render. C và X trỏ tới stage DEV_FIT32. Gói của ứng viên chỉ rõ PQ so với DFT0, còn ViSQOL, FAD-CLAP và KL thô so với S. Sai số riêng từng loại dùng mask đơn lỗi đã khóa. [Kế hoạch chọn w](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/97e0f0f5fa4bf9607c1dc6bce6d465d942d2f4d2/docs/v33/STATS_PLAN.md) · [Các đối chứng và biên](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/97e0f0f5fa4bf9607c1dc6bce6d465d942d2f4d2/docs/v33/G1_RULE.md) · [Bộ ghép yêu cầu chấm](../../../scripts/lanes/c2/request_devfit32.py)

Để phân tích H-C1 khi C3 giao điểm theo biến thể, dùng cùng hai họ arm trong bảng PQ/fidelity và bảng xband đơn của C3. Với H-C1 chọn `IAD_PLABELS_VSTEM_SONIC` và `IAD_PNULL_VSTEM_SONIC`. Với H-C2 thay đối chứng bằng `IAD_PLABELS_VNULL_SONIC`. Cờ `--families` và `--scores` của hai công cụ nhận những tên này và bảng xband. Khi phân rã fidelity, PQ đích tính trên toàn panel đang xét. Khi đo sai số cosin của chín biến thể xband đơn, PQ đích tính trên tám nguồn của panel xband. [Phân rã fidelity theo panel](../../../scripts/lanes/c2/xband_panel_contribution.py) · [Sai số tại mọi nghiệm PQ của xband](../../../scripts/lanes/c2/xband_matched_error.py)

Khi C3 giao khoảng cách stem của một đối chứng, C2 dùng yêu cầu DEV_FIT32 của vòng hai với `--target-w 0.50` và `--controls H-C1` cho đối chứng bỏ nhãn hoặc `--controls H-C2` cho đối chứng bỏ stem. Trên các nguồn đủ điểm ở năm mức của đối chứng và cả ba separator, bảng báo hai phép so. Ở cùng w, mỗi hệ dùng mức 0,50 và bảng ghi PQ thực đo của từng hệ. Ở cùng PQ của bản phối, mỗi separator dùng khoảng cách đối chứng nhỏ nhất trong các nghiệm. Hiệu khoảng cách bằng d(đối chứng) trừ d(bản đầy đủ), nên số dương cho biết stem của bản đầy đủ gần giọng sạch hơn. Hiệu tỷ lệ phục hồi chia cho khoảng cách từ S đến giọng sạch sau khi trừ sàn của separator trên cùng lượt lấy mẫu. [Bộ ghép khoảng cách stem](../../../scripts/lanes/c2/compare_vocal_matched_pq.py)

Khi cả hai đối chứng có điểm, `--controls H-C1 H-C2` trả thêm kết quả trên các lượt ghép được cả hai. Thêm `blend` và `--blend-request` để xét giao đồng thời của ba đường. Bảng ba đối chứng báo đủ tám tổ hợp có hoặc thiếu giao PQ.

Tác vụ CPU Kaggle `round2-stem` nhận điểm PQ bản phối từ C3 và ghép khoảng cách stem theo nguồn, biến thể, cấu hình và separator. Khi chỉ một số nguồn có đủ năm mức w của đối chứng, bảng ghi hiệu cùng w trên mọi nguồn đủ cặp ở 0,50. Với các nguồn đã đủ lưới, bảng ghi cả hiệu cùng w và hiệu tại PQ khớp trên chính nhóm nguồn đó. Mỗi hàng ghi mẫu số tương ứng. Khi chưa có nguồn đủ lưới, kết quả chỉ có phép so cùng w, cùng số nguồn đủ lưới bằng 0. [Tác vụ ghép điểm stem](../../../scripts/lanes/c2/round2_stem_worker.py)

Ở w=0, hai gói ablation đã đăng ký E3 làm tham chiếu cho cùng biến thể khi mẫu PCM trùng nhau. Nếu còn thiếu phép đo trực tiếp ở nút này, bộ đóng gói ghép khoảng cách E3 theo nguồn, biến thể, tệp E3, bản sạch và bộ tách. Cấu hình bộ tách phải khớp với phép đo S trên cùng biến thể. Chương trình ưu tiên phép đo trực tiếp. Khi hai bản xuất E3 cho khoảng cách khác nhau ở cùng ô, ô đó vẫn có trạng thái thiếu. Trường `w0_reuse` ghi số khoảng cách dùng lại và số ô bất đồng. Bản phát hành C3 của ứng viên chứa 357 khoảng cách E3 ở w=0, đủ cho 119 biến thể của 17 nguồn theo ba bộ tách. Các mức w dương dùng khoảng cách riêng của từng ablation. [Gói bỏ stem](../../../outputs/lanes/c2/requests/v34_r2_no_vocal_devfit32_full.json) · [Gói bỏ nhãn](../../../outputs/lanes/c2/requests/v34_r2_no_prompt_devfit32_full.json) · [Khoảng cách nguồn của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7160e132b43e01a426c344dde7de5407abf9fe51/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-hc1-prompt32-r1/distances.jsonl)

Tác vụ `round2-stem --control e3` dùng đường E3 vòng một đã đăng ký trong yêu cầu chấm của cấu hình đầy đủ. Hai hệ được so tại cùng w=0,50 và tại PQ bản phối của ứng viên đã khóa trên các nguồn có đủ năm điểm E3. Ở mỗi lượt có giao, mỗi bộ tách dùng điểm E3 cho khoảng cách stem đến giọng sạch nhỏ nhất. Báo hiệu phục hồi và CI95 theo nguồn, số lượt thiếu giao và số lượt stem của ứng viên gần sạch hơn E3 ở cả ba bộ tách. Hai ablation giữ nguyên vai trò quy đóng góp riêng cho nhãn và stem. [Yêu cầu chấm đã khóa](../../../outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json)
