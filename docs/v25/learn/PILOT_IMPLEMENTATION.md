# Học triển khai pilot bằng tài sản TRAIN đã có — 16/11/2026

Đã kiểm bằng đọc mã và metadata; chưa render, chấm điểm, fit, chạy test hay submit. Đây là đề xuất triển khai, không khóa split/tham số.

## Nguồn đã đọc và bài học

- `scripts/v25/prepare_t0.py:16` giải nén bundle JSON/base64/zlib bằng AST; Mac chỉ dùng để đóng gói. Bundle `outputs/v16_20261108T162135Z/v20b/baseline-score-dev-pilot/run.py` chứa manifest fgd-dev đủ 64 nguồn × 7 biến thể, mọi dòng `official_split=train`, dataset revision `04cc0dd51ff748b41373308d9ee152796c840233`, manifest SHA `ac4b7cfc214bab1418bad011d4a5a958f9fecc09f9120dc8a8c1c8843227daf4`.
- `.qa/v25i-reference/fgd_baseline_generate_worker.py:125–188`: S là single-pass Euler10, guidance1, seed0, FP32; V/Cv FP32; exports PCM16, 1320960 frames, stereo44100Hz. TF32 enabled trên T4 được ghi trong run-lock. Không đổi rendering/evaluator rồi gọi là tái sử dụng.
- `.qa/v25i-reference/train_dev_baseline_score_worker.py:133–182`: mỗi output `fgd-baseline-scored/<source>/C.wav` và `<sample>/{input,vae,sonicmaster,M1,B1-0}.wav`; result chứa audio hashes, clean hash và scores. Cv chỉ được tham chiếu từ generation mount, **không được copy vào score output**. Vì vậy có thể dùng score mounts để tránh đọc lại parquet; M05 cần thêm generation mounts cho Cv.
- `outputs/v16_20261108T162135Z/v21/baseline-final-v1/analysis.json`: 10 result owners, 448 hàng, 64 clean-source records; result hashes/run-lock hashes đã ghi trong evidence. Binding `5084447f83e7c298bac97d0e425b90513f1f8c03c2bede18cc7315d7f4b62690`. Scores có `ssim`, `kl_x1000`, `pq`, `clap`, `visqol.value`. Reuse S/X/M1/C scores sau khi kiểm SHA + binding + attrs; không chấm lại.
- `.qa/v25i-reference/metric_runtime.py:20–160`, `ablation_metrics.py:64–136`: `Metrics(spec)` + `Extras(engine,spec)`, `all_metrics` là singleton CPU FP32 pinned. ViSQOL 3 crops resampled48kHz/PCM16; FRAMES1320960. Không dùng đường W3 FLOAT để so với baseline PCM16.
- `scripts/v25/prepare_w3_score.py:40–85`: mẫu bootstrap offline + stage exact model-cache bytes + bundle immutable. Sao chép nguyên 14 runtime source files từ prior bundle, đổi worker; giữ metric_sources không đổi. Wheels dataset đã bao gồm cache; tránh mount cache thứ hai vì `stage_metric_cache` đòi đúng một file mỗi checkpoint name.
- `src/v25/engine/runlog.py:18–49`, `src/v25/toolkit/registry.py`: append từng render/score/fit/aggregate; CPU phải sửa `gpu_h=0` vì helper mặc định wall_s/3600; import chỉ COMPLETE và manifest output hashes khớp. Chọn code_commit trước đóng gói và giữ giống manifest.

## Mounts cụ thể

Mười score output kernels (đọc từ **submission.json**):

```
sirvesta128/sc203-v20-baseline-score-dev-pilot-20261110
mnhcutephoomaique/sc203-v20-baseline-score-dev1-part1-20261110
sirvesta128/sc203-v20-baseline-score-dev1-part2-20261110
tietietie/sc203-v20-baseline-score-dev2-part1-20261110
lquangnhtt/sc203-v20-baseline-score-dev2-part2-20261110
vientaifjs/sc203-v20-baseline-score-dev3-part1-20261110
sirvesta128/sc203-v20-baseline-score-dev3-part2-20261110
lquangnhtt/sc203-v20-baseline-score-dev3-part3-20261110
aajayagh/sc203-v20-baseline-score-dev4-part1-20261110
lquangnhtt/sc203-v20-baseline-score-dev4-part2-20261110
```

Generation mounts cho Cv (slug thực từ submission.json khác spec/submission-result ở dev1–4):

```
lquangnhtt/sc203-v20-baseline-gen-dev-pilot-20261110
mnhcutephoomaique/sc203-baseline-dev1-assets-20261110
tietietie/sc203-baseline-dev2-assets-20261110
vientaifjs/sc203-baseline-dev3-assets-20261110
aajayagh/sc203-baseline-dev4-assets-20261110
```

Evaluator: dataset `lquangnhtt/sc203-v21-pinned-metric-wheels-20261110`; kernel `lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110`. Aaj có receipt đọc private hai refs ở `outputs/v25/provenance/w3_metric_inputs_aajayagh.json`; lịch sử score chứng minh lquang/mnh/tiet/vienta từng dùng wheels+ViSQOL. **Quyền mount toàn bộ 15 refs trên từng account chưa kiểm mới**: trước package/submit dùng `kaggle_access.authenticate` + GetKernel để kiểm private và khả năng đọc, không thay sharing; không suy ra available GPU hours đồng nghĩa free slots.

## Thiết kế đóng gói đề xuất

1. Parent khóa metadata-only split: rank64 nguồn bằng SHA256 với chuỗi seed mới ghi rõ;16fit,24dev,24reserve. Chọn một variant/dev bằng hash metadata, không dựa score. Lưu IDs, toàn metadata, hash của manifest/split, mô tả prior exposure: fgd-dev đã có kết quả aggregate, nên pilot exploratory chứ không pristine external validation.
2. Common comparator job CPU: mount score owners đã chọn + wheels + ViSQOL; hash-verify baseline records, audio, binding; render cố định X/S blends alpha `{.05,.10,.20,.40,.60,.80}` (đề xuất, parent phải khóa) với PCM16. S và X là endpoints có sẵn; M1 reuse. Chấm mỗi blend mới đúng một lần; lưu CLAP embeddings và scores để mọi method dùng chung. Frontier xác định trong phân tích như comparator set đã khóa; không điều chỉnh alpha sau thấy dev.
3. M02/M03 job CPU mỗi method: cùng input hashes và split, chỉ `method(X,V,S)` không clean argument; shape/finiteness/zero-residual/identity fixtures trên Kaggle trước audio. Render rồi chấm24 outputs. M05 thêm Cv generation mounts: fit complex correction chỉ16 C/Cv, freeze coefficient hash trước dev; apply chỉ S. Ghi learn note/giả thuyết/falsifier/tolerance trong spec trước commit.
4. Analysis CPU job sau comparator+method: reuse scores, source-bootstrap (24 sources, một variant/source), paired deltas vs S/M1/frontier. Khóa trước endpoint/family correction và noninferiority tolerances cho cả PQ,KL,Mel-SSIM,FAD. Không dùng E1 chưa validated. Không WIN nếu thiếu bất kỳ mentor metric nào hoặc chỉ point estimate qua tolerance.
5. FAD bootstrap 10000 lần sqrtm512×512 có thể vượt CPU budget. Nếu dùng low-rank covariance/Bures nuclear-norm implementation, cần parity fixture trên Kaggle so với pinned implementation trước áp dụng, với tolerance khóa; small-n24 hạn chế vẫn phải ghi. Không bỏ FAD để nhận WIN.

## Chi phí và điểm dễ sai

Đã kiểm historical score worker wall time: 7 items/1source/5arms+2clean =1345.15s; các batch lớn35–56items khoảng7268.94–13551.54s, gồm renderM1. Đây chỉ evidence timing, không đo runtime mới. **Giả định** mỗi new branch24items ≤1 CPU session-hour, common6alpha ≤6 giờ + bootstrap/setup; timeout10h/job và total≤30h phải được parent phân bổ trước launch, kể cả phần comparator dùng chung. CPU không tiêu GPU quota nhưng vẫn báo CPU wall giờ, không dùng điều này để bỏ budget cap.

- `validate_generated` và `validate_support` cũ yêu cầu7variants/source; khi pilot chọn1variant, giữ full verified owner manifest để validate hoặc viết verifier subset có SHA/meta checks tương đương, không tắt assert tùy tiện.
- `stage_metric_cache` exact-one mount: duplicate cache sẽ fail.
- Extras đòi đúng1 ViSQOL build; không mount lặp build từ nhiều kernels.
- M1 fixed40steps/.1/.1 đã chấm; không refit rồi đếm là baseline khác.
- S/X/M1 có clean SHA/attributes riêng; reuse chỉ khi toàn request identity khớp.
- Old `write()` dùng mode x; checkpoint/retry phải owner mới, không overwrite evidence.
- Spec slug generation dev1–4 sai so với submission.ref; dùng actual ref và kiểm result SHA, không đoán.
