# Prereg v29 — định vị có điều kiện, khóa trước outcome

Ngày lập 18/11/2026. Authority: REQUEST_v29, TEST_SUBSET_RULING và LEARNING_v29. Đây là thiết kế mới cho localisation, không là V1 hoặc mở lại V0. Các ngưỡng bên dưới là lựa chọn thiết kế bảo thủ của Codex trước TRAIN/test v29, không phải ngưỡng perceptual đã validated. K-track giữ nguyên prereg, bootstrap10000/seed20261117. v29 dùng seed20261118.

## 1. Cohort và phạm vi bất biến

TRAIN24: `outputs/v29/cohorts/train24.json`, SHA256 `8d55f33fc3fdbb6c81e2bc63fed8b2cb7739a3362317babb443d982af562c0b0`; 2 vocal và 2 no-vocal trong mỗi nhóm Amplitude/Dynamics/EQ/Multi/Reverb/Stereo. Một variant/source, metadata SHA-rank, không score selection. Dùng lại TRAIN198 đã chạm, không gọi fresh confirmation. HTDemucs-derived labels có bias; no-vocal chưa là ground truth. Không đổi nguồn hoặc nhãn sau outcome.

Test60: `outputs/v29/cohorts/test60.json`, SHA256 `3b81e33b3b50da96c8635e70d02bfdae260d9e9f7d6d82c66e1d9e8beb6a36ba`; 48 vocal + 12 no-vocal, 8 / 2 mỗi nhóm. Rank là SHA256 của UTF-8 `20261118` nối ngay source_id thập phân, không delimiter/newline, lấy nhỏ nhất từng ô; tie theo source_id. Danh sách lưu theo global hash-rank, list digest dùng từng ID+LF kể cả LF cuối. Phải commit cohort và prereg trước separator. Không chọn separator/arm/ngưỡng hoặc WIN trên test60. Ngoài 60 ID không mở waveform; F8 trống, không final test.

Đã audit metadata cả192 nguồn / 960 version records, không đọc waveform hoặc score: `outputs/v29/provenance/cohort_metadata_audit.json`. W1 S là EXACT FP32, mode-VAE, single chunk, SkipChunk=true, Euler10, guidance1, seed0, prompt given, clamp=true. Không gọi S là official-loop baseline. C/X valid1323000, Cv/V/S valid1320960 ở44.1kHz stereo. Mọi separation/evaluation dùng cùng prefix1320960 trước tách, không pad tail thành dữ liệu. Hash waveform thật kiểm lại trên Kaggle, metadata audit không thay việc này.

## 2. Screen separator chỉ trên TRAIN

Shortlist trước số: HTDemucs4.0.1/htdemucs, SCNet-small/starrytong, Kimberley Mel-Band RoFormer. Licence/config/checkpoint/source revision/wheels phải đủ pin trước chạy. BS-RoFormer và MDX23C chưa đủ quyền weights/cấu hình đã kiểm cho candidate cụ thể, không chạy chỉ do leaderboard. Giữ mọi thất bại, không đổi checkpoint sau score. Chỉ chọn những model qua tất cả screen; dùng tất cả model qua (2 hoặc3). Dưới2: không mở test, ghi `SEPARATOR_FLOOR_TOO_HIGH`, subreason TRAIN_SELECTION_INSUFFICIENT. Không có thêm separator/threshold search vòng này.

Settings: FP32, batch1, seed20261118, shifts0, không test-time augmentation/ensemble. HTDemucs normalization mono mean/std, overlap0.25, default pretrained segment của4.0.1 được ghi runtime. SCNet-small native4, normalization upstream, segment20s/overlap0.5, shifts0; giữ native output, không CLI rescale/clamp. Mel config tác giả được pin trước package; một vocal, accompaniment=mixture−vocal, ghi residual. Không tính identity residual làm evidence quality. Runtime package có thể giữ hardware/math flags riêng; mọi model có cùng config giữa TRAIN và test.

Mỗi nguồn TRAIN chạy C, X, H=C+0.5(X−C), C_gain=0.5C và C_shift: pad trái4410 samples, sep rồi bỏ pad về cùng support. Gain/shift được inverse đúng trước so với Sep(C); shift output crop về C clock. Đây là consistency probes, không là true-stem fixture hoặc tune. Không chạy Cv/V/S trên TRAIN ở giai đoạn chọn separator vì criterion không cần chúng. Sau khi chọn, khóa selection receipt và các calibration constants trước test.

Định nghĩa distance hình học chính, tính float64 sau xuất FP32:

`d(a,b)=sqrt(mean((a-b)^2)/(0.5*(mean(a^2)+mean(b^2))+1e-12))`.

Stereo gộp channel/time; không gain-fit. Silence khi cả hai RMS<1e-5: d=NA (không0), leakage energy vẫn có. d cùng đơn vị cho contrasts/floor, không SI-SDR và không phụ thuộc PQ. Điểm screen:

- Đủ24 nguồn×5 inputs, finite/đúng length/hash/source; không bỏ nguồn khó. Model gặp OOM/setup có tối đa3 infrastructure remedies, không giảm context hay đổi precision để cứu score sau số. Runtime/feasibility FAIL giữ trong report.
- Native resum(C) median d≤0.10 và max≤0.30 cho model native. Residual model ghi NOT_APPLICABLE_IDENTITY, không thưởng0.
- Inverse gain/shift consistency trên vocal TRAIN: median d≤0.10 và empirical percentile95≤0.30, lấy max hai probe/source. Phải đủ12 vocal; reference silent gây FAIL_COVERAGE.
- Với12 no-vocal, median10log10((energy vocal+1e-12)/(energy mixture+1e-12))≤−20dB và percentile90≤−10dB trên C; báo X riêng, không sửa nhãn bằng chính separator đang xét.
- Monotonicity trên12 vocal: d(Sep(H),Sep(C))≤d(Sep(X),Sep(C))+0.02 ở≥9/12 nguồn. Lưu từng nhóm; không gọi ladder này là mức cảm nhận đã validated. Chỉ là screen stability, không chọn model ít phản ứng nhất hoặc sắp xếp SDR.
- Chi phí: median inference cho input30s≤120s và peak allocated VRAM≤14GiB trên một T4/P100; gồm tách, không gồm tải model. Cùng loại GPU cho so cost trong một đợt. Không dùng CPU performance để suy T4. Nếu chưa có cùng hardware thì báo chưa so được cost, chưa mở test.

Ngưỡng không đổi sau nhìn TRAIN. Calibration sau screen không là threshold search: `f_s` bằng percentile95 của max gain/shift distance trên12 vocal TRAIN của separator s, tính theo định nghĩa cố định. Ghi value và hash receipt; test dùng đúng value này. Percentile dùng numpy linear, không chọn robust estimator sau số.

## 3. Contrast và empirical separator envelope

Với source i, separator s, stem t (vocal/accompaniment), viết z(W)=Sep_s(W).t. Native accompaniment là tổng3 native non-vocal; residual accompaniment ghi rõ. Contrast chính trên vocal:

| Ký hiệu | Distance | Diễn giải giới hạn |
|---|---|---|
| A | d(z(Cv),z(C)) | clean reconstruction path qua codec, bao gồm separator đáp ứng với codec artifact |
| B | d(z(S),z(Cv)) | deviation restoration path khỏi codec-clean target, không can thiệp riêng transformer |
| I | d(z(X),z(C)) | input degradation trong pseudo-stem |
| J | d(z(V),z(X)) | codec trên degraded input |

Tính cùng bốn contrasts trên accompaniment và mixture làm controls; không pooling stems thành nguồn. `Cv` là matched reference qua codec, không trần toán học tuyệt đối.

Floor operational F_i,s = max(f_s, mọi d(z_s(C),z_r(C)) với r khác trong tập đã chọn, native resum(C) distance của những model native). Max native lấy trên mixture, được dùng như screen bảo thủ cùng thang dimensionless; không diễn giải thành bound stem error. Đây là **empirical sensitivity envelope**, không upper bound sai số separator. Không dùng Cv/S outcomes để chọn floor. Với no-vocal, báo leakage/RMS/NA và cross-model variation, không đưa vào verdict vocal.

Đồng thuận không phải causal identification; hai model có thể cùng bias. Nếu câu hỏi yêu cầu nguyên nhân nhân quả hoặc nhãn robotic perceptual, dataset này không đủ. Report phải giữ hạn chế này dù operational verdict được xác định.

## 4. Metrics và missingness

Bộ pinned hiện hành: ViSQOL audio-mode, Audiobox Aesthetics PQ, Mel-SSIM, KL, cùng evaluator binding trong `outputs/v28/provenance/decision_parity_v28b_ruling.json`. Whole/head/tail (0–10s,20s–support), raw và aligned; không positional1s/block2048. Không sửa implementations/weights. CLAP embeddings có thể giữ cho FAD theo profile decision; FAD ở test60 chỉ descriptive và aggregate cùng owner, không transport hoặc threshold mới.

PQ là no-reference: lưu Q(W) và ΔPQ(candidate−reference), **không** PQ distance. ViSQOL/Mel-SSIM/KL tính đúng candidate/reference cho từng A/B/I/J; lưu self-reference quality để dựng loss Q(ref,ref)−Q(candidate,ref), KL(candidate,ref) theo hướng hiện hành. Không gộp đơn vị khác nhau thành composite score. SI-SDR zero-mean, projection scalar, epsilon1e-12, raw/aligned, reference RMS<1e-5 là NA, identity vô hạn lưu flag và finite cap100dB chỉ cho file representation, không dùng cap làm gate. Không dùng SI-SDR để chọn separator.

Hai vocal features khóa: (1) pYIN/librosa0.10.2, mono L/R mean resample22050Hz, fmin65Hz/fmax2093Hz, frame2048, hop256, center=false, default remaining parameters của0.10.2, voiced_prob≥0.8 ở cả hai; median absolute cents1200|log2(fA/fB)| và voiced disagreement. Nếu dưới100 jointly voiced frames/source/contrast thì pitch=NA; luôn báo coverage. (2) absolute difference của framewise spectral flatness, Hann2048/hop256, center=false, power2/amin1e-10, trên cùng jointly voiced reference grid; không gọi HNR/formant/robotic detector. Các feature bổ trợ, không chọn/tune threshold theo outcome.

Raw là primary. Aligned: lag xcorr trong±4410 samples, cùng một C clock và common intersection cho tất cả5 versions của source/separator/stem, không gain fit, không chọn xcorr/gcc tốt hơn sau số. Không đủ support3s: ViSQOL=NA; log reason, không pad. Cần đủ48 vocal cho d/A/B/F và Mel-SSIM/ViSQOL whole primary trên mọi separator đã chọn; thiếu thì không LOCALISED. Pitch hoặc metric trên no-vocal có NA dự kiến, không tự loại source.

## 5. Estimator, bootstrap và verdict

Đơn vị nguồn. Primary là trung bình nguồn trên48 vocal; giữ equal group weighting vì8 mỗi nhóm. Paired source-bootstrap10000, seed20261118, resample **trong mỗi ô**8 vocal/nhóm rồi gộp; cùng index draws cho mọi model/contrast/metric. No-vocal resample2/nhóm và báo CI rất ít nguồn. Group tables dùng chính source draws trong nhóm; percentile95, không windows-as-n, không thay seed hay estimator K.

Với mỗi s cần CI95 của mean(A−F), mean(B−F), mean(A−B), mean(B−A). Chỉ kết luận một tầng khi ít nhất2 separators cho cùng verdict và không separator được giữ nào cho hướng trái với CI loại0:

- `LOCALISED_VAE`: CI lower(A−F)>0 và CI lower(A−B)>0 ở≥2 s, cùng hướng sau alignment; trong cùng≥2 s, loss Mel-SSIM và loss ViSQOL A>B có CI lower>0. Cần A không chỉ khác vì raw lag. Báo B−F nếu cả hai path vượt floor; không nói tầng còn lại vô lỗi.
- `LOCALISED_TRANSFORMER`: đối xứng, CI lower(B−F)>0 và CI lower(B−A)>0, aligned cùng hướng, loss Mel-SSIM/ViSQOL B>A CI lower>0. Tên này là operational restoration-path dominance, không proof transformer-only causality.
- Các trường hợp khác: `SEPARATOR_FLOOR_TOO_HIGH`, subreason trong {TRAIN_SELECTION_INSUFFICIENT, MISSING_PRIMARY, BELOW_ENVELOPE, NO_DOMINANT_STAGE, SEPARATOR_DISAGREEMENT, ALIGNMENT_SENSITIVE, METRIC_DISAGREEMENT}. Tên umbrella theo yêu cầu v29; subreason bắt buộc để không quy mọi inconclusive cho separator thật sự kém.

CI pointwise cho từng metric/model, không xác nhận mọi subgroup. Chỉ primary whole48 quyết định verdict; các6 nhóm, no-vocal, head/tail, PQ/KL/SI-SDR/features là mô tả kiểm phạm vi, không chọn subgroup đẹp để đổi overall. Kiểm≥2 model là consistency rule, không tuyên bố kiểm soát FWER hoặc CI bao trùm model bias. Không dùng từ WIN.

## 6. Thực thi và deliverable

Mọi model/audio/metric/bootstrap trên Kaggle. Mac chỉ metadata/AST/hash/render. Stage TRAIN trên lquangnhtt mount clean TRAIN cùng owner; test trên aajayagh mount W1 cùng owner. Không tạo transport hay dataset/sharing mới trước thử mount cùng owner. Check quota thật ngay trước GPU; cap2GPU/5CPU gồm QUEUED. Exact-ref guard, commit package trước submit, một CPU dispatcher/caffeinate. Stage chỉ thu audio/weights; chưa mở test inference khi thiếu TRAIN selection receipt.

Report `LOCALISATION_REPORT.md`: actual selected models/config/hashes, cohort/list/commit, full missingness, raw/aligned tables by stem/class/group, floor/calibration, CI/verdict/subreason, không causal/robotic claim quá bằng chứng. Đề xuất VAE xử lý vocal riêng hoặc transformer stem-aware chỉ viết, chưa chạy; phải kiểm trên TRAIN/fresh trong prereg sau, không tune test60. Không mở lại V0 do kết quả v29.


## Phụ lục deviation — reviewer ruling v29a/v29b, trước test

Khóa 2026-11-19T05:53:02.406548+00:00, theo REQUEST_v29b §3 và mục "v29a reviewer ruling: residual mode, trước test" trong docs/v28/DECISIONS.md. Toàn bộ nội dung prereg phía trên là bản gốc, native FAIL giữ nguyên. Ruling được ban hành sau TRAIN, trước mọi outcome test60.

Cả HTDemucs, SCNet-small và Mel-Band dùng native vocal nguyên trạng và accompaniment=mixture−vocal. Native resum screen không áp dụng cho residual: NOT_APPLICABLE_IDENTITY, không phải accuracy PASS bằng0. Receipt mới train_selection_residual_v29b.json dùng lại mọi screen khác và f_s=consistency_p95 đã lưu, không chạy lại TRAIN hoặc thay calibration. Ba model được giữ; không ranking. F_i,s=max(f_s,mọi d(z_s(C),z_r(C))) ở chế độ residual. Phần native resum được giữ trong phụ lục native FAIL, không trộn vào residual floor.

Các contrast vocal, thresholds khác, cohort60, support1320960, metrics/raw-aligned/missingness, estimator, stratified bootstrap10000/seed20261118, cùng draws và luật≥2/3/veto/metric agreement ở §5 giữ nguyên. Test chỉ localisation, không tune/chọn/WIN; không loại nguồn dựa diagnostic1592523; F8 trống. Việc đổi accompaniment được gắn nhãn deviation và controls phải báo đúng residual. Chẩn đoán TRAIN chỉ đọc output sẵn trên Kaggle; không rerun model.
