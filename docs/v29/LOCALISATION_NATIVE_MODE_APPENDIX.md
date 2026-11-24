# Localisation v29 — không đủ separator qua TRAIN

Đã kiểm 2026-11-18T06:17:02.053925+00:00. Verdict **SEPARATOR_FLOOR_TOO_HIGH**, subreason **TRAIN_SELECTION_INSUFFICIENT**. Đây là thiếu điều kiện định vị theo prereg, không phải phép đo xác nhận rằng sàn lỗi trên test cao hoặc rằng VAE/transformer là nguyên nhân. Chỉ Mel-Band RoFormer qua screen; cần ít nhất hai. `test_launch_allowed=false`; không có thí nghiệm localisation trên test60.

## TRAIN: dữ liệu, cấu hình và sàn empirical

TRAIN24 gồm 12 vocal và 12 no-vocal, hai mỗi loại trong sáu nhóm; dùng cùng danh sách cho cả ba model. Nhãn tự động kế thừa HTDemucs không phải true-stem ground truth. Mỗi model hoàn tất 24 nguồn × 5 inputs C/X/H/C_gain/C_shift, không bỏ nguồn khó. FP32, seed 20261118, batch 1, shifts 0, không TTA/TF32/cudnn benchmark; hai worker T4 độc lập. Source/weights/config hashes và mọi setting runtime có trong result từng screen và selection receipt.

| Separator | Native resum median / max d | Consistency p95 | Leakage C median / p90 (dB) | Median inference (s/input) | Kết quả |
|---|---:|---:|---:|---:|---|
| htdemucs | 0.024806660 / 0.650959497 | 0.092594811 | -51.260122 / -33.382175 | 1.613129 | FAIL: native_resum |
| scnet_small | 0.018609768 / 0.637129091 | 0.117530619 | -43.669733 / -21.199478 | 1.369936 | FAIL: native_resum |
| melband_kj | N/A: residual identity | 0.022754826 | -37.747323 / -22.707576 | 14.459035 | PASS |

Hai native separators chỉ FAIL max resum > 0,30; median đều qua 0,10. Coverage, consistency, no-vocal leakage, monotonicity, cost và hardware đều PASS ở cả ba. Mel accompaniment là mixture−vocal, nên native-resum là NOT_APPLICABLE_IDENTITY, không được hiểu là đo accuracy bằng 0. Calibration Mel f_s = 0.022754826010401602 là percentile95 sensitivity trên TRAIN vocal12; không là upper bound đã chứng minh cho sai số true stem.

HTDemucs dùng Demucs 4.0.1, segment 7,8 s, overlap 0,25 và sum native non-vocal. SCNet-small dùng native4, segment 20 s, overlap 0,5. Mel dùng config đã pin, chunk 352800, step 176400, fade 35280, reflect border 176400, residual accompaniment. Không đổi checkpoint, threshold, precision hoặc mixture projection sau outcome.

## Coverage và contrasts chưa được thực thi

| Tập / bảng bắt buộc | Trạng thái |
|---|---|
| TRAIN24, ba screen, mọi nhóm và vocal/no-vocal | Đủ 24 records/model; không thiếu source/input; 31 metadata hashes/model đã kiểm lại |
| Test60: 48 vocal + 12 no-vocal, sáu nhóm | Chỉ khóa metadata; 0 separator calls, 0 metric calls mới |
| Vocal/accompaniment, raw/aligned: Sep(Cv)−Sep(C), Sep(S)−Sep(Cv) | NOT_RUN_TRAIN_SELECTION_INSUFFICIENT |
| Input controls Sep(X)−Sep(C), Sep(V)−Sep(X) và cross-separator contrasts trên test | NOT_RUN_TRAIN_SELECTION_INSUFFICIENT |
| ViSQOL, PQ, Mel-SSIM, KL, SI-SDR, pitch/flatness và CI theo nhóm trên test | NOT_RUN; không điền 0, không suy kết quả từ TRAIN screens |
| Bootstrap localisation 10.000 nguồn-draws, seed 20261118 | NOT_RUN; không có contrast đủ điều kiện |

Raw/aligned, vùng, stem và subgroup không có số vì gate đã khóa không cho mở test. Đây không phải metric missingness sau execution; không tạo subset verdict từ model duy nhất qua screen. W1 S vẫn EXACT FP32 single chunk/SkipChunk, Euler10/guidance1/seed0/mode-VAE/clamp với support 1320960; không gọi đó là official-loop baseline.

## Provenance và hai trạng thái Mel

Mel platform vẫn `CANCEL_ACKNOWLEDGED`; worker `COMPLETE_V29_TRAIN_SCREEN` có đủ 24 records và hashes. Không đổi manifest thành COMPLETE hoặc rerun model. Timeout/quota giải thích cancellation là giả định, chưa được API xác nhận nguyên nhân. Selection r1 bị từ chối mount đúng owner, không runtime; r2 dùng hai COMPLETE mounts và đúng ba file metadata Mel trong package code private có sẵn. Không audio/weights/embedding transport hoặc đổi sharing. [Ruling trước remedy](TRAIN_COMPLETION_RULING.md).

Selection r2 `lquangnhtt/sc203-v29-train-selection-r2` COMPLETE, submission commit `7f74e94716175dbd6b89ff17c460bd96af6d17f1`. Result SHA256 `277128fdfbbc71a4184db1be91c4bb771a1c179d7932efb301d52a96e00c8999`; một output selection và 93 screen output hashes PASS. Aggregate selection chỉ kiểm metadata, model_calls=metric_calls=0. [Receipt độc lập](../../outputs/v29/provenance/train_selection_verified.json), [result trên Kaggle đã thu](../../outputs/v25/jobs/v29-train-selection-r2/collected/v29-train-selection/result.json).

| Bằng chứng | SHA256 |
|---|---|
| TRAIN24 | `8d55f33fc3fdbb6c81e2bc63fed8b2cb7739a3362317babb443d982af562c0b0` |
| Test60 | `3b81e33b3b50da96c8635e70d02bfdae260d9e9f7d6d82c66e1d9e8beb6a36ba` |
| Prereg | `106845e7e7b92f283aa6a974bbf868910e9f911daedd7933cae6d2651c5a9df7` |
| htdemucs result | `f88f529a852a674ea8223c8c9434a6d3c92db064a2252fe26ef74cb8f4f4de65` |
| scnet_small result | `1013d79df60b4963065798776d63291d673bcf2e1e863506d21979568e1e884b` |
| melband_kj result | `3ea742da5db25f573fa6dc8f7c1b7112f8ee0a9d12ffdfff42884184e09980c3` |

Cohort bytes và prereg đã commit trước screens; selection kiểm lại chúng tại submission commit. TRAIN/test không trùng ID. Không chạy lock_cohorts lại. [Prereg](PREREG_LOCALISATION.md), [ruling test](TEST_SUBSET_RULING.md), [metadata audit](../../outputs/v29/provenance/cohort_metadata_audit.json).

## Bước tiếp đề xuất, chưa chạy

Không có cơ sở chọn can thiệp VAE hay transformer từ vòng này. Giữ test60 đóng và báo giới hạn phương pháp định vị. Nếu nghiên cứu sau có thiết kế TRAIN/fresh độc lập phân biệt được hai tầng, hướng VAE là xử lý vocal riêng qua codec, hướng restoration là điều kiện stem-aware; cả hai cần prereg và kiểm trên TRAIN/fresh trước mọi đánh giá test. Không mở lại V0, không search thêm separator/ngưỡng trong vòng v29, không dùng E1 hoặc nghe bằng tai để gắn nhãn robotic. K-track tiếp tục theo các gate riêng; F8 vẫn trống.
