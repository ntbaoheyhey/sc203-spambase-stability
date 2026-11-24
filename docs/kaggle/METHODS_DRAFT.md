# Bản nháp phương pháp · SC203

**Trạng thái: phương pháp đã lập trình, chưa có kết quả mô hình trên GPU.** Dùng bản này làm phần phương pháp/bố cục báo cáo; không nộp như một nghiên cứu đã hoàn tất. Các đoạn kết quả phải lấy từ `report/REPORT.md` sau khi chạy. Protocol hiện hành là `AMENDMENT.md` và cấu hình trong bundle này, thay cho phần MUSDB của proposal cũ.

## Tên đề tài và câu hỏi

**Selective Residual Refinement for Content-Preserving Music Restoration with Frozen SonicMaster** — Tinh chỉnh phần dư có chọn lọc để bảo toàn nội dung khi phục hồi nhạc bằng SonicMaster đóng băng.

Nghiên cứu kiểm tra liệu một mô-đun nhỏ học trên output của SonicMaster có tăng độ giống tín hiệu tham chiếu mà vẫn giữ phần lớn hiệu quả phục hồi hay không. H1 yêu cầu gain mel-SSIM so với frozen baseline ≥0,03; H2 yêu cầu gain so với scalar blend đã chọn trên validation ≥0,02. H3 kiểm tra đóng góp của identity/no-op loss bằng head đối chứng bỏ riêng loss này. Các ngưỡng là mục tiêu định trước, chưa phải hiệu ứng quan sát được.

## Dữ liệu và đơn vị phân tích

Dùng `amaai-lab/SonicMasterDataset`, revision `04cc0dd51ff748b41373308d9ee152796c840233`. Metadata chính thức có 175.000 hàng của 25.000 source; `meta.split` phân 23.500 train, 500 validation và 1.000 test. HF outer split `train` là cách lưu trữ, không phải cách chia thí nghiệm. Audit source ID không phát hiện giao nhau giữa các split; đây chưa phải bằng chứng độc lập bằng fingerprint audio hoặc bảo đảm không có trong pretraining VAE.

Chọn subset EQ/Dynamics, single degradation, stereo 44,1 kHz, đúng 30 giây, bỏ hidden clipping. Mỗi source chọn một variant theo hash seed 203; cân bằng hai group, giữ split của tác giả. Profile `starter` là 64/16/32 nguồn để thử khả năng chạy; `research` là 128/128/128 nguồn. Thống kê và SHA256 từng manifest trong `data_audit/audit.json`. Starter thiếu một số attribute ở validation, nên không khuyến nghị làm nghiên cứu chính. Việc đủ metadata coverage ở research không thay thế power analysis.

Mỗi cặp gồm input bị suy giảm, target của dataset và prompt restoration. Head chỉ học trên train; lựa chọn cấu hình/alpha dựa trên validation. Test chỉ được mở sau final lock. Không trộn dữ liệu hoặc scores của các nghiên cứu v2/v3/v4 trước đây.

## Frozen baseline và support tín hiệu

Pin SonicMaster checkpoint, code upstream, Flan-T5 và Stable Audio Open VAE; xem `THIRD_PARTY.md`. Dùng Euler 10 bước, guidance 1, generation seed 0; snippet stereo 30 giây. Transformer dùng FP16 autocast trên T4, T5/VAE FP32. Đây là adaptation về precision cần calibration, chưa phải tái lập bit-exact kết quả paper.

VAE encode 1.323.000 samples thành 645 latent và decode 1.320.960 samples. Mọi method/reference được chấm trên cùng prefix 1.320.960 samples (khoảng 29,954 giây). Bỏ chung 2.040 samples cuối; không căn chỉnh theo target hoặc thêm tín hiệu để bù đuôi. Cache chứa output frozen, VAE roundtrip, embedding prompt, output clean/no-op và embedding no-op; file có checksum và settings identity.

## Residual refiner

Ký hiệu input là x, frozen output là y và embedding prompt là p. Head tạo tín hiệu z = y + rθ(x,y,p). Head chuẩn hóa theo RMS của input, lấy STFT hai kênh với FFT 512/hop 128; ghép real/imag của x, y, y−x cùng coherence thành 14 feature channels. Các convolution 2D qua SiLU và prompt FiLM sinh residual phức cùng sigmoid gate. Gate được làm mượt theo thời gian; ISTFT trả residual về miền waveform.

Residual được giới hạn RMS theo `bound × RMS(input)` ở từng crop. Output layer khởi tạo zero để output ban đầu bằng y. Suy luận chia chunk với overlap 50% và Hann overlap-add. RMS cap được kiểm ở crop; không suy rộng thành một bảo đảm RMS toàn bài sau overlap-add. Không dùng target khi suy luận.

Cấu hình đầu: width 32, depth 2, bound 0,1, smoothing 3, prompt dimension 1.024; 79.110 tham số trainable. Backbone và text/VAE đều đóng băng. Các điểm width/depth khác có thể thay đổi số tham số, nhưng head phải ≤2 triệu.

## Huấn luyện và đối chứng

Loss L = λSTFT LMRSTFT(z,target) + λattr Lattr(z,target) + λid L1(zclean,clean). MRSTFT lấy trung bình trên FFT 512/1024/2048, gồm spectral convergence và L1 log magnitude. Attribute loss là surrogate khả vi: EQ dùng normalized multiband energy; Dynamics dùng độ phân tán frame RMS. Surrogate huấn luyện không đồng nhất với toàn bộ các attribute metric chính thức, đặc biệt onset/punch.

Identity loss dùng clean target làm input và frozen output dưới prompt quy ước “Keep the audio unchanged.”; không phải identity label được tác giả dataset cung cấp. Head `no_preservation` chỉ bỏ λid, giữ các loss khác. `no_prompt` bỏ FiLM. Nếu winner đã tắt conditioning thì no_prompt là đối chứng suy biến; không diễn giải thành bằng chứng về tác dụng prompt.

AdamW, weight decay 0,001, gradient clip 1; 1.000 optimizer updates, batch 2, crop 2 hoặc 4 giây. Lấy mẫu source/crop có seed; 1.000 updates không được gọi là 1.000 epochs. Checkpoint lưu weights, optimizer, trạng thái RNG và identity. CPU fixture kiểm resume bit-exact; CUDA determinism chưa kiểm chứng.

## Tìm tham số và confirmation

32 trial cố định: Sobol scrambled cho learning rate và ba loss weights trên log scale; categorical cân bằng độc lập cho width, depth, bound, smoothing, conditioning và chunk. Seed search 203; không pruning, không thay draw lỗi. Giữ traceback và chỉ resume cùng cấu hình. Search cần ≥26 trial hoàn thành và ít nhất một candidate feasible.

Chọn SSIM validation cao nhất trong các trial giữ ≥95% restoration benefit cho từng attribute. Nếu cách điểm tốt nhất ≤0,005, chọn ít tham số hơn, rồi head RTF thấp hơn, rồi trial ID. RTF là thời gian head gồm copy thiết bị, không phải end-to-end SonicMaster. Confirmation gồm winner, bỏ identity loss và bỏ prompt, mỗi loại với seed 203/1203/2203. Seed là replicate, không tối ưu seed.

Optuna fANOVA và PED-ANOVA báo main effects, 200 bootstrap theo trial, OOF R²/MAE, category counts và feasibility. Fit riêng EQ/Dynamics để đọc độ ổn định; correlation và top-3 overlap chỉ mô tả. Khi <26 trial, category <5, OOF R²<0,3 hoặc bootstrap thiếu quá nhiều thì báo inconclusive.

Pairwise dùng **xấp xỉ variance của partial dependence được double-center**, triển khai trong `interactions.py`; đây là amendment so với exact tree fANOVA/ConfigSpace của proposal. Grid categorical đều và 6 log mid-quantiles/biến số; 64 background draws độc lập, 1.024 draws ước lượng tổng variance, seed 5203. Bootstrap 200 lần theo trial, báo CI và top-3 selection frequency cho 45 cặp. CI không bao gồm sai số tích phân grid/Monte Carlo; không khẳng định nhân quả. Không dùng phân tích này để chọn thêm ablation hoặc retune test.

## Metrics và suy luận thống kê

Metric chính: source-level mel-SSIM với recipe 128-bin mel, FFT 2048/hop 512, mono power→dB/ref-max, min-max từng spectrogram, SSIM data_range=1. Báo wave MAE phụ trợ; attribute errors giữ riêng từng đơn vị. Mel-SSIM không đủ chứng minh bảo toàn stereo/transient hoặc chất lượng cảm nhận.

Retained benefit cho attribute a: (Einput,a − Ehead,a)/(Einput,a − Efrozen,a). Denominator ≤1e−8 được ghi undefined và gate không đạt; không bỏ attribute khó để vượt gate. Control scalar gồm α∈{0;0,25;0,5;0,75;1}, zα=x+α(y−x), chọn trên validation dưới cùng constraint. Khi sang test, giữ nguyên α dù test không đạt constraint.

So sánh chính là head−frozen, head−scalar và head−no-identity, Wilcoxon hai phía, zeros loại khỏi signed ranks, ties dùng average ranks; Holm family 3, α=0,05. Bootstrap nguồn 10.000 lần, seed 3203, báo mean/median delta, CI95 và rank-biserial. All-zero: p=1, rank-biserial undefined. Multi-seed lấy trung bình metric mỗi source trước bootstrap; đây không phải audio ensemble, N không nhân ba. Báo thêm SD/range theo seed; CI có điều kiện trên ba seed, không ước lượng đầy đủ bất định training.

Để tuyên bố hỗ trợ một giả thuyết, cần đạt effect threshold, CI dương, p Holm<0,05 và restoration constraint. Không đạt/CI chứa 0 là chưa đủ bằng chứng, không phải equivalence. No-op/group/failure analyses là thăm dò; không dùng p chưa hiệu chỉnh của các slice làm kết luận chính.

## Tái lập và tài nguyên

Luồng notebook: 01 → 02 → 04 → 03. Hai T4 có VRAM 16 GB riêng mỗi GPU. Baseline cache và campaign dùng hai tiến trình; không cộng VRAM thành một GPU 32 GB. Phải đo calibration VRAM/RTF thực trước khi chạy dài. Search/confirmation envelopes 24/18 GPU-giờ là giới hạn lập kế hoạch, chưa phải thời gian đã đo; một job đang chạy có thể vượt mốc.

Final lock lưu code/manifest/metric/model settings/checkpoint hashes, validation summary và alpha. Receipt tiêu thụ test được ghi trước tải audio test. Resume cùng lock; không mở campaign mới để sửa lựa chọn sau test. Bundle code không chứa token, weights hoặc audio. Export run có hash; cần lưu ZIP trước khi phiên Kaggle bị xóa.

## Bố cục kết quả cần điền sau chạy

1. Calibration và tỷ lệ job hoàn thành: đọc `calibration.json`, `campaign/*-status.json` và log lỗi.
2. Bảng phương pháp/attribute/no-op: xuất từ `report/*-metrics.csv`, `*-attributes.csv`, diagnostics.
3. Bảng 3 so sánh chính: `primary-comparisons.csv`; kết luận H1–H3 theo `hypotheses.json`.
4. Importance và tính ổn định: `importance.json`, `importance-by-group.json`, `pairwise-surrogate.json`.
5. Phân tích thất bại: danh sách `*-worst10.csv` chỉ xác định ca; nhóm nghe/xem phổ để lý giải, không suy đoán nguyên nhân từ SSIM đơn lẻ.
6. Giới hạn: subset nhỏ, không power guarantee, precision adaptation, pretrained contamination chưa loại trừ, chưa subjective listening/FAD/PQ, chưa full benchmark hoặc long-form.

Nguồn anchor: [SonicMaster, PMLR](https://proceedings.mlr.press/v306/melechovsky26a.html), [model](https://huggingface.co/amaai-lab/SonicMaster), [dataset](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset). Revision/license và các nguồn triển khai cụ thể nằm trong `THIRD_PARTY.md`. Không tự nhận novelty hoặc chất lượng vượt baseline trước khi có kết quả.
