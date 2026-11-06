# Tiền đăng ký SC203 v5 Phase C

Ngày 2026-11-06. Đăng ký trước khi tính kết quả B0. Tệp SHA256 đi kèm khóa nguyên văn tài liệu này. Mọi sửa đổi sau khóa cần một amendment riêng, ghi thời điểm và dữ liệu đã xem. Nhánh `research-v5-panel` kế thừa commit `0e376ce`.

## Phạm vi và checkpoint

Nghiên cứu SonicMaster frozen, chỉ inference. Kết quả phase refiner là dữ liệu lịch sử. Final lock lịch sử có SHA256 `6daaf44d54f8b66a8c3387ce18cfdc2530362d4bf237b9b5eded1d7889ecb774`. Giữ nguyên các ngưỡng H1 0.03 và H2 0.02 của phase đó.

B0 kết thúc bằng CP1 và chờ `CP1: OK`. B1 kết thúc bằng CP2 và chờ `CP2: OK`. B2 kết thúc bằng CP3 và chờ `CP3: OK`. B3 chỉ chạy sau CP3 được duyệt. Mỗi checkpoint ghi vào `docs/v5/CHECKPOINTS.md`. Mã, cấu hình, tài liệu nằm trong nhánh riêng. Audio, cache, registry, receipt và kết quả mới nằm dưới `outputs/v5_panel_<timestamp>/`.

Người dùng đã cho phép chạy Kaggle riêng tư. Chỉ dùng tài khoản đã xác minh và input private hiện có. Các quyền chia sẻ mới và xuất bản công khai cần chỉ thị riêng.

## Pin và dữ liệu

- Dataset thực tế của phase trước là `amaai-lab/SonicMasterDataset`, revision `04cc0dd51ff748b41373308d9ee152796c840233`. Tên `amaai-lab/SonicMaster` trong yêu cầu trỏ tới model. Dùng tên dataset đã xác minh từ manifest lịch sử.
- Model revision `93c7fa73c4dd446c9e656af34524b5f6a416afda`, checkpoint SHA256 `d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4`.
- Upstream commit `ab32b2d456e461b6bbc188d666caf2eabefa2f31`. VAE revision `f21265c1e2710b3bd2386596943f0007f55f802e`, T5 revision `0613663d0d48ea86ba8cb3d7a44f0f65dc596a2a`.
- Manifest nghiên cứu lịch sử `configs/kaggle/manifest_research.jsonl`, SHA256 `5017da47d5bd939930e8fa29b2b8dc26b2b3189119ee8739b724ffa9173cc201`.
- Validation gồm các nguồn official val trong manifest trên. Trong mỗi nhóm EQ và Dynamics, xếp tăng dần SHA256 của JSON canonical `[5203,"validation",group,source_id]`. B0 lấy 16 nguồn mỗi nhóm. B1/B2 lấy 32 nguồn mỗi nhóm. Một variant đã khóa cho mỗi nguồn. Chọn bằng metadata trước khi xem điểm v5.
- Held-out ở B1 dùng official test, loại toàn bộ source ID từng dùng ở các manifest train/validation/test, calibration và mọi receipt dữ liệu lịch sử. Đối chiếu hash audio để phát hiện bản sao giữa các ID. Chỉ xuất ID và hash ở CP2. Trước CP3 chỉ được kiểm dữ liệu và tính hash, khóa chấm điểm held-out.
- Mục tiêu held-out 128 nguồn mới, ưu tiên đủ 12 thuộc tính EQ/Dynamics, ít nhất 8 nguồn mỗi thuộc tính. Xếp hash với seed 6203, chọn thuộc tính ít nguồn trước, một variant mỗi nguồn rồi điền tới 128 bằng hash. Nếu thuộc tính thiếu 8 nguồn, báo nhóm gộp EQ/Dynamics và số nguồn thực tế. Nếu tổng nguồn disjoint dưới 128, dừng để báo. Mở rộng thuộc tính ngoài EQ/Dynamics chỉ bằng amendment đã duyệt trước khi xem kết quả của các nguồn mới.

## B0 và noise floor

32 nguồn, 6 lần inference mỗi nguồn. Ba lần cùng generation seed 0 có run ID `same_0`, `same_1`, `same_2`. Ba lần dùng seed 203, 1203, 2203 có run ID `seed_203`, `seed_1203`, `seed_2203`. Seed generation khác seed huấn luyện refiner của lịch sử dù có thể cùng số.

Dùng nguyên adapter frozen của phase trước, Euler 10, guidance 1, audio stereo 44.1 kHz đủ 30 giây. Transformer autocast FP16, T5 và VAE FP32, VAE latent mode, TF32 tắt. Mỗi lượt thực sự gọi inference, kể cả khi output trùng bit. Đo trên cùng thiết bị, theo thứ tự nguồn đã khóa, model eval, bỏ warmup khỏi thống kê bằng cách báo riêng chi phí khởi tạo. Thời gian inference gồm encode, model, decode và roundtrip như adapter lịch sử. RTF chia cho 30 giây. Ghi cả wall time xử lý clip.

Tính mean mel-SSIM trên 32 nguồn cho mỗi lượt. Noise CUDA là SD mẫu, ddof=1, của 3 mean cùng seed. Noise generation là SD mẫu của 3 mean khác seed, bao gồm phần nhiễu tính toán còn tồn tại. Báo thêm SD theo nguồn và tỷ lệ output trùng SHA256. Ba lần lặp chỉ cho ước lượng noise floor sơ bộ. So sánh hai SD với 0.0000125 và 0.00063 bằng chênh lệch, tỷ số khi mẫu số dương. Nếu SD bằng 0, báo đúng 0 ở độ chính xác đã đo.

Quan sát mã trước chạy cho thấy VAE dùng mode và câu lệnh khởi tạo latent ngẫu nhiên trong inference_flow được comment. Đây là lý do cần kiểm thực nghiệm tác động của generation seed. Số đo noise vẫn đang chờ GPU tại thời điểm khóa.

Tham chiếu dùng output `same_0` mới chạy. Copy-input, target tự so với target, baseline và blend `input + alpha * (baseline - input)` với alpha 0, 0.25, 0.5, 0.75, 1, 1.25. Blend giữ giá trị vượt [-1,1] để bảo toàn công thức lịch sử, báo tỷ lệ sample vượt biên. Mọi phương án chấm cùng prefix 1,320,960 sample. Target sanity yêu cầu mel-SSIM bằng 1 với sai số tối đa 1e-12. Nếu copy-input >= baseline, ghi kết luận metric này không đo được sự cải thiện của model trên tập đã khảo sát.

## B1 và định nghĩa metric

Lưu metric theo nguồn, seed, cấu hình, input hash, output hash và recipe hash. Trừ FAD-CLAP là thống kê của tập, các metric có giá trị theo nguồn. FAD lưu embedding theo nguồn để tái tính theo bootstrap.

| Metric | Recipe cố định | Tốt hơn | Tham chiếu lý tưởng |
|---|---|---|---|
| mel-SSIM | Nguyên `sonic_refine.metrics.mel_ssim`, mono mean, FFT 2048, hop 512, 128 mel, power dB ref max, min-max riêng, epsilon 1e-8 | Tăng | 1 |
| MR-STFT loss | Mỗi kênh, FFT/window 512, 1024, 2048, hop bằng 1/4 window, Hann periodic, center reflect. Trung bình spectral convergence và mean absolute log magnitude, magnitude floor 1e-7, rồi trung bình 3 resolution và 2 kênh | Giảm | 0 |
| LSD | FFT/window 2048, hop 512, Hann periodic, center reflect. RMS theo frequency của chênh lệch 10 log10 power với floor 1e-10, trung bình frame và kênh | Giảm | 0 dB |
| SI-SDR | Trừ mean từng kênh, ghép hai kênh thành vector, phép chiếu scale-invariant. Dùng float64, epsilon 1e-12. Perfect-match ghi +infinity bằng trạng thái riêng, giá trị hữu hạn cap 100 dB để bootstrap. Tín hiệu target năng lượng dưới 1e-12 ghi undefined và số lượng thiếu | Tăng | +infinity, cap báo cáo 100 dB |
| FAD-CLAP | LAION CLAP HTSAT-base, checkpoint `music_audioset_epoch_15_esc_90.14.pt`, 48 kHz, mono, crop 10 giây tại các mốc 0/10/20 giây, zero-pad đuôi từ prefix chung, chuẩn hóa L2 embedding, mean ba embedding mỗi nguồn. Fréchet distance giữa mean/covariance sample ddof=1 của output và target. Tính PSD square root float64 | Giảm | 0 trên target tự so |
| Audiobox Aesthetics PQ | Checkpoint chính thức, mono resample 48 kHz, toàn prefix chung. Ghim revision, SHA256 và phiên bản trong manifest capability trước lần chấm đầu. Chỉ chạy khi weights và dependencies dùng offline được | Tăng | PQ(target) là tham chiếu nội bộ, trần chất lượng chưa xác định |

Tại B1 kiểm wheelhouse và model assets ở Kaggle với Internet tắt, ghi phiên bản và hash trước chấm. Thiếu FAD-CLAP là blocker cho bảng đầy đủ. Thiếu PQ được ghi unavailable theo yêu cầu. Tuyệt đối tránh thay metric bằng proxy mà vẫn giữ tên cũ. Khoảng cách target − baseline cho metric tăng và baseline − target cho metric giảm. Báo song song copy-input. PQ có thể cao hơn target, nên chỉ gọi chênh lệch với target là chênh lệch tham chiếu.

## Lưới B2 và sai khác với upstream

| Tham số | Giá trị |
|---|---|
| steps | 5, 10, 20, 50 |
| guidance | 1, 2, 3, 5 |
| solver | Euler, rk4 |
| prompt | Gốc, rút gọn, rỗng |
| segment_seconds | 10, 20, 30 |

CLI `vendor/sonicmaster/infer_single.py` mặc định Euler 10, guidance 1, seed 0, chunk 30 giây, overlap 10 giây. Hàm `inference_flow` mặc định 50 bước, guidance 3, duration 10. Baseline cũ theo số bước/guidance/solver của CLI. DEVIATION đã có ở baseline là một snippet, common-prefix, precision FP16/FP32 và TF32 tắt so với đường CLI full-song. B2 giữ những adaptation đó.

Độ dài latent upstream cố định 645. Với segment 10/20 giây, cắt theo mốc bắt đầu, zero-pad mỗi segment tới 30 giây, truyền duration của segment, lấy đúng số sample cần, ghép hard-concat. Segment cuối dùng độ dài còn lại, giới hạn bởi common-prefix. Segment 30 gọi đúng adapter một snippet. Quy tắc này phải được ghi DEVIATION cho factor độ dài. Kiểm smoke hỗ trợ trước B2, nếu shape/carry không dùng được thì dừng và đề xuất amendment trước sweep.

Prompt rút gọn lấy mệnh đề đầu theo dấu chấm/chấm phẩy/dòng mới, rồi tối đa 12 token tách bằng khoảng trắng. Giữ nguyên case. Prompt rỗng là chuỗi rỗng.

Thiết kế random sampling không hoàn lại, NumPy PCG64 seed 7203, lấy 47 điểm từ Cartesian grid trừ baseline, thêm baseline làm điểm thứ 48. Thứ tự shuffle bằng cùng RNG, cố định trước chạy. Baseline là Euler 10, guidance 1, prompt gốc, segment 30. Lặp lại baseline thêm 3 lượt ở vị trí phân bổ sau điểm 16, 32, 48, generation seed 0. Tổng 51 lượt cấu hình × 64 nguồn. Registry append-only gồm run_id, parent_run_id, commit, tham số, thiết bị, UTC, wall time, RTF, trạng thái, mọi metric và artifact hash. Hoàn thành clip nào ghi progress clip đó.

## Ngưỡng và quy tắc chọn đã khóa

Các ngưỡng dưới đây là tiêu chuẩn vận hành cho v5, cần được diễn giải cùng CI. Các ngưỡng cũ vẫn thuộc nghiên cứu refiner lịch sử.

| Metric | Hiệu ứng tối thiểu so với baseline |
|---|---|
| mel-SSIM | Tăng 0.02 |
| MR-STFT | Giảm tuyệt đối 0.05 |
| LSD | Giảm 0.5 dB |
| SI-SDR | Tăng 1.0 dB |
| FAD-CLAP | Giảm ít nhất max(0.01, 10% baseline) |
| PQ nếu có | Tăng 0.10 điểm |

Sau B0/B2, ngưỡng noise dùng 3 × max(SD cùng seed, SD khác seed) cho mel-SSIM. Với các metric khác, dùng 3 × SD mean của các lượt baseline lặp trên cùng 64 nguồn tại B2. Ngưỡng thực tiễn ở bảng và noise là hai điều kiện riêng. Thiếu ước lượng noise thì ghi chưa kiểm.

Chỉ xét cấu hình hợp lệ có đủ 64 nguồn và tất cả metric bắt buộc. Gọi một metric cải thiện thực tiễn khi vượt cả ngưỡng bảng và noise. Loại cấu hình làm xấu bất kỳ metric nào quá ngưỡng bảng. Xếp theo số metric cải thiện thực tiễn giảm dần, rồi mean(delta có hướng/ngưỡng thực tiễn) giảm dần, RTF tăng dần, cuối cùng config hash tăng dần. Chọn tối đa 2 cấu hình có ít nhất một metric cải thiện thực tiễn. Nếu cả hai đều cải thiện cùng metric và các metric khác trong noise, vẫn báo tính tương tự. Nếu không có cấu hình đạt, đề xuất dừng tại CP3, tránh chọn winner bằng nhiễu.

## Importance và thống kê cuối

Với từng metric dùng fANOVA qua random forest của Optuna 4.2.1, n_trees 128, max_depth 16, seed 8203. PED-ANOVA baseline_quantile 0.25. Các factor là categorical. Giữ 48 điểm duy nhất, dùng mean của các lượt repeat cho baseline, báo rõ sensitivity khi chỉ dùng lần đầu. Báo CV R² năm fold cho surrogate, bootstrap trial 1000 lần cho độ ổn định thứ hạng. Khi surrogate kém hoặc metric hằng, ghi giới hạn tương ứng. Mỗi bảng importance đi cùng min/max/biên độ metric, noise SD và ngưỡng thực tiễn. Biên độ <= 3 SD được ghi “không có ý nghĩa”.

B3 chấm baseline cũ và tối đa hai cấu hình đã khóa trên held-out mới, generation seeds 203, 1203, 2203. Trung bình metric theo seed trong từng nguồn, bootstrap paired theo nguồn 10000 lần, seed 9203, CI percentile 95%. Wilcoxon hai phía với zero_method wilcox cho metric theo nguồn, p=1 nếu tất cả delta bằng 0. Holm áp dụng toàn bộ so sánh cấu hình × metric có phép kiểm hợp lệ. FAD là metric của tập, bootstrap lấy lại toàn bộ embedding của nguồn và tính lại FAD ở mỗi lần. Báo CI và paired bootstrap p bằng null-centered distribution, ghi rõ Wilcoxon theo nguồn N/A cho FAD. PQ thiếu được loại khỏi family với lý do đã khóa. Báo riêng mọi xung đột hướng giữa metric. Chỉ kết luận đáng đi tiếp khi có hiệu ứng thực tiễn vượt noise, CI có hướng đúng và Holm p<0.05, đồng thời báo mọi trade-off.

## Ngân sách và khả năng tiếp tục

Tổng tối đa 12 T4-giờ, tính bảo thủ theo số GPU được cấp nhân thời gian session, kể cả setup và export, đồng thời theo dõi quota API. Mỗi shard tối đa 2 giờ wall, có soft stop và timeout cứng. B0 dùng tối đa 1 giờ wall trên T4×2, dự phòng 2 T4-giờ. Dự trù B1 1, B2 6, B3 3 T4-giờ. Phân bổ chỉ là dự trù, tổng 12 là hard cap. Nếu projection từ timing thực vượt số còn lại, dừng và báo thiết kế chưa hoàn thành. Giữ 48 điểm và 64 nguồn đã đăng ký cho sweep đầy đủ.

Mỗi clip có output hash và receipt immutable, progress atomic, writer lock và kiểm hash khi resume. Registry chỉ append. Mỗi lần retry có attempt ID mới, dẫn tới receipt parent. Giữ kết quả chạy dở và nguyên nhân lỗi. Báo cáo tách quan sát đã kiểm, giả định, thiếu capability và phần đang chờ checkpoint.
