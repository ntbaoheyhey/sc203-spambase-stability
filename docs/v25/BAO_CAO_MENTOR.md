---
title: "SC203 — Chẩn đoán SonicMaster trước khi đề xuất cải tiến"
subtitle: "R1 — bản nháp đang bổ sung bằng chứng, chưa đóng M3"
date: "16/11/2026 · giờ Việt Nam"
lang: vi
fontsize: 10pt
geometry: margin=19mm
mainfont: Arial
sansfont: Arial
monofont: Menlo
colorlinks: true
---

# 1. Checklist yêu cầu mentor và TA

**Đã kiểm:** đây là bản nháp tiến độ. M1, M2 và M3 chưa hoàn tất. Hạn R1 cuối: **20/11/2026, 23:59 VN**, tối đa 14 trang. Tất cả nhãn lỗi của nghiên cứu này là **nhãn tự động từ machine ears đã qua validation**; hiện chưa có cặp tai được chấp nhận nên chưa phát nhãn confirmed. **Không có human listening.**

| Yêu cầu | Trạng thái đã kiểm | Bằng chứng / phần còn thiếu |
|---|---|---|
| Minh Quân: robotic/autotune và hai lỗi phổ biến khác | Chưa đủ | [M1](MACHINE_LISTENING_VALIDATION.md); chưa xác nhận ba nhóm |
| Mẫu ngẫu nhiên 150–200, cân bằng degradation/vocal | Hoàn tất W1 | [192 nguồn, 12 ô × 16](W1_AUDIO.md), cộng 16 repeats |
| Sheet lỗi input so với output, attribution | Chờ M1 | W2 chưa phát; không điền absence thay NA |
| Bốn metric theo từng nhóm lỗi | Chờ nhóm hợp lệ | W3 full đang chạy; FAD phải tính ở mức tập |
| SonicMaster so với VAE-only | Đủ audio, chưa đủ bảng | W1 có C/X/V/Cv/S; đối chiếu S−V chờ W3 |
| Đọc SonicMaster/OpenReview, hạn chế giọng robot | Một phần | A.10 đã đọc; OpenReview còn browser challenge |
| TA: log mọi run và tham số | Có registry và manifest | [16.737 hàng tại checkpoint](../../outputs/v25/RUN_REGISTRY.index.json); T7 có hai hàng backfilled rõ nguồn |
| TA: hyperparameter importance | Đang thực hiện | [Phase A](HYPERPARAM_IMPORTANCE.md), chưa đủ OFAT/seed/fANOVA |
| TA: venue CORE A/A* và deadline | Đã kiểm lịch/rank | [ICML 2027 A*](VENUE_CHECK.md); fit khoa học chưa xác nhận |

Các trạng thái có thể thay đổi khi job hoàn tất; bản cuối sẽ khóa dữ liệu và commit nguồn. Không dùng bản nháp này như bằng chứng M3 DONE.

\newpage

# 2. Câu hỏi và thiết kế

**Câu hỏi:** lỗi nào có sẵn trong input, lỗi nào đến từ codec hoặc generator, và nút inference nào ảnh hưởng nhiều hơn biến thiên seed? Một phương pháp mới chỉ được thử sau khi cơ chế và dụng cụ đo đủ tin cậy.

**Đã kiểm:** dữ liệu duy nhất là `amaai-lab/SonicMasterDataset`, revision `04cc0dd5`. Mọi fitting, threshold và lựa chọn phương pháp dùng official TRAIN, chia theo nguồn. Panel 192 là TEST **chỉ mô tả**; không dùng để chọn tai, ngưỡng hoặc phương pháp. Tất cả phiên bản cùng nguồn ở cùng split. Chi tiết khóa mẫu ở [W1](W1_AUDIO.md) và [protocol v2](MACHINE_LISTENING_PROTOCOL_v2.md).

| Ký hiệu | Ý nghĩa |
|---|---|
| C | Clean reference từ dataset |
| X | Input có degradation được ghi trong metadata |
| Cv | Codec reconstruction của C |
| V | VAE-only của X |
| S | SonicMaster EXACT: FP32, persistent, hai GPU, single pass |
| S_off | Wrapper official, chỉ dùng ở K1 để tách attribution |

Scorer có thẩm quyền là pinned CPU FP32; T8 không được adopted. Common support là **1.320.960 frames**, bỏ **2.040 frames padding** ở đuôi. Mel-SSIM/KL/PQ/ViSQOL đo các khía cạnh khác nhau; CLAP embeddings dùng cho FAD mức tập. Không dùng Mel-SSIM đơn độc làm mục tiêu tối ưu.

**Giả định còn kiểm:** detector nhạy với injection trên TRAIN có thể áp dụng cho output model nếu coverage và agreement phù hợp. Điều này không tương đương xác nhận bởi người nghe. Vocal cohort không tự bảo đảm validity trên no-vocal; cohort no-vocal riêng đã khóa trước đo.

\newpage

# 3. M1 — học và kiểm tai máy

**Đã kiểm:** injection có ba strengths, matched sham, identical pairs, năm harmless controls, đảo thứ tự và cross-artifact confusion. Mỗi tai phải đạt AUC medium ≥0,85, swap ≥0,90, identical FA ≤10%, với đủ 40 paired sources trên cả C và Cv. Threshold lấy percentile 95 của C harmless controls; không fit trên TEST.

| Nhánh | Kết quả đã kiểm | Diễn giải |
|---|---|---|
| E1 pitch, pilot 4 nguồn | AUC C 0,875; Cv 0,8125; WORLD đủ 8/8 substrates | Feasibility; chưa validation 40 |
| E9 cepstrum, 40 nguồn | AUC medium 1,0 trên C/Cv; swap 1,0; self FA 0 | Harmless FA C 5%, Cv 29,5%; chưa có pair độc lập |
| Qwen2-Audio pilot | 80 calls, 0 JSON hợp lệ | Schema FAIL; đóng nhánh full, không sửa prompt để cứu |
| Full DSP + ViSQOL v2 | E1–E9 đang chạy trên 40 nguồn; chưa collect verdict | Chưa có verdict full hoặc adopted pair |
| ASR intelligibility | Corrected pilot164/200CERvalid;36capped;4/4fixturesPASS | Chưa đủ feasibility full40; pseudo-reference, không phải human intelligibility |
| E2m instrument attenuation | Pilot r2 COMPLETE280keys/4 nguồn, giữ113+167mới | Chưa adopted; sáu shard cho36nguồn còn lại đang chạy, giữ280pilot records |

Chi tiết AUC CI, n valid và controls ở [bảng validation](MACHINE_LISTENING_VALIDATION.md); không lấy số pilot để điền full gate. ViSQOL thuộc quality family và có thể thiếu đặc hiệu; pYIN/CREPE cùng pitch family không tạo pair độc lập. E7 không ghép ViSQOL mono làm tai spatial thứ hai.

**Quy tắc Cv:** so injection-on-Cv với Cv sham cùng C reference. Cv-only firing chỉ được gọi codec presence khi hai tai đã validated cùng đồng ý; bất đồng → NA. Không tăng threshold bằng Cv để xóa false alarms.

M1 freeze ngày **17/11 23:59**: pair đạt gate → W2 confirmed; chỉ một tai → descriptive single-family, `present=NA`; không tai → chưa đo được. Giữ nguyên gates dù thiếu ba nhóm.

\newpage

# 4. K0/K1 — wrapper là đóng góp phụ

**Đã kiểm:** K0 fingerprint xác nhận **20/20 items, 40/40 vùng** khớp EXACT. Bộ 5.600 output đã tìm là S_on; sửa SkipChunk không phải gain mới so baseline này. Liên kết đầy đủ giữa các bộ cũ được mô tả cùng giới hạn trong [K0](K0_PROVENANCE.md).

K1 dùng **12 TRAIN sources, 24 variants**, pinned evaluator, cùng seed/FP32. Wrapper official tạo chunk dư ở clip 30s; overlap dùng decoded support thiếu 2.040 samples. Kết quả dưới từ [K1 synthesis](K1_SKIPCHUNK.md), CI95% source-bootstrap mô tả, chưa hiệu chỉnh đa so sánh.

| Contrast/vùng | Mean [CI95%] | Kết luận giới hạn |
|---|---|---|
| S_off−S_on, tail PQ | −0,2931 [−0,4689; −0,1402] | Tổn thất metric ở cuối clip |
| S_off−S_on, tail ViSQOL | −0,1660 [−0,2269; −0,1127] | Cùng chiều với PQ |
| S_fix−S_on, tail SI-SDR | −0,2928 [−1,0672; 0,4212] dB | Point-mean gate qua; không equivalence |
| S_fix−S_on, tail Mel-SSIM | −0,00990 [−0,01961; −0,00161] | CI không nằm trọn trong margin |

H-K1a PASS; H-K1c chỉ PASS theo point mean đã khóa. H-K1b/full H-K1d còn INCONCLUSIVE vì E9 adoption/fire-rate chưa đủ. Long proxy bốn nguồn có lag span quanh **8.160 samples**, phù hợp hình học bốn lần 2.040; không phải bằng chứng chất lượng full-song.

**Giả định không được biến thành claim:** sửa overlap có thể giúp trường hợp dài khác. Chưa chứng minh trên nhạc dài liên tục. Patch chỉ ở repo nội bộ; không gửi upstream.

\newpage

# 5. Phase A — importance còn chờ coverage

**Đã kiểm:** khóa **62 configs × 64 TRAIN sources** (22 OFAT kể cả reference, 40 joint), cùng projection SHA. Reservation hiện **31,186251956944446/32 quota-hours**, gồm thất bại và repair/retry; đây là cận cap bảo thủ, không phải thời gian thực đã dùng. [Manifests và phân tích](HYPERPARAM_IMPORTANCE.md).

J02/J09/J11/J16/J20/J39 đã có analysis đủ 64 nguồn mỗi config: **6/40 joint**. Chưa đủ O00, seed noise floor hoặc OFAT; không xếp hạng knob hay chọn method từ các joint configs chưa đầy đủ. **fANOVA pending, n joint=6/40.**

Runtime snapshot2 đã kiểm **3.968 timing rows, 62/62 configs đủ64 nguồn**, gồm O00; bảng62 configs và CI nằm trong HYPERPARAM_IMPORTANCE, paired runtime contrasts trong result.json. Raw inference wall giữ cả lazy VAE load; export/load báo riêng. CI có điều kiện trên các phiên đã chạy; không kết luận speedup nhân quả hoặc chọn fastest config. Scoring quality và seed noise floor vẫn chưa đủ.

| Config | PQ [CI95%] | ViSQOL [CI95%] |
|---|---|---|
| J02 | 7,3195 [7,1272; 7,4971] | 3,3418 [3,1789; 3,4954] |
| J11 | 7,7425 [7,5988; 7,8705] | 3,8181 [3,7593; 3,8747] |

Đây là CI mô tả, không kiểm định hai config thắng nhau. O00 là reference config; **allocation p00 là J20**, không được nhầm tên. O00 cần 60 outputs p10 và bốn waveform timing-pilot đã khóa; các reuse phải ghép đúng source/hash, không inference lại.

Khi đủ coverage: paired-source bootstrap 10.000 scalar/2.000 FAD; seed 0–4 làm noise floor. Effect nhỏ hơn seed spread → “no effect” theo quy tắc khóa. fANOVA chỉ khi đủ 40 joint, báo predictive error theo config; không coi 64 nguồn/config thành 64 trials độc lập.

H-A1–H-A7 chưa có verdict cuối. Giả thuyết cần E1/E5/E6 chưa được kết luận khi tai chưa validated. Cutoff cho R1: **19/11 18:00 VN**; shard muộn vào addendum, không sửa âm thầm bản khóa.

\newpage

# 6. W2/W3/W4 — taxonomy và đối chiếu S với V

**Đã kiểm:** W3 pilot có 25 whole records, 150 segments, năm independent arm repeats identical. Full192+16 đang chấm, chưa có full aggregate. Bảy shard W3 đã collect và hash-verify, p5 còn chạy; tổng hợp full vẫn chờ đủ tám shard. Bộ tổng hợp đã qua **6/6 fixtures trên Kaggle**: coverage, duplicate, missing arm, repeat drift, NA denominator và pairing. W4 binding đã PASS14/14fixtures; test logic PASS không phải kết quả metric full panel.

| Sản phẩm cần cho mentor | Hiện có | Điều kiện hoàn thiện |
|---|---|---|
| Presence X/V/Cv/S theo code | Chưa phát | TRAIN adopted pair, threshold và domain coverage |
| Input-vs-output sheet | Chưa phát | Presence đủ điều kiện, attribution khóa |
| Prevalence + Wilson CI | Chưa có | 192 originals; repeats loại khỏi mẫu số |
| Hai tai agreement | Chưa có | Cohen κ≥0,40 hoặc Spearman≥0,50; báo n/CI |
| Metrics per group + S−V | Chưa có | W3 đủ và nhóm được xác nhận |
| TRAIN replication W5 | Domain labels: Phase R 100/100, fgd 54/54 đã kiểm | Chưa chạy ears; 10 reserve còn khóa, subset fgd không phải full64 |

Attribution dự kiến: pre-existing / not-fixed / codec / codec×degradation / generator. **Wrapper=NA** trên panel vì không có S_off đúng items. Đây là quy tắc, chưa phải tỷ lệ đã đo.

Ba nhóm được chọn theo luật đã khóa: E1 và hai code có S-prevalence cao nhất ≥15% sau validation+agreement, ít nhất một code ≥15% trên no-vocal. Nếu thiếu xét 10% với cờ relaxed; vẫn thiếu thì báo ít hơn ba, không lấy code chưa validated. Nếu E1 fail, ghi “not confirmed by machine ears”.

W5 đã phân loại domain 100/100 Phase R và toàn bộ subset fgd54, cùng T6 checkpoint/settings và bốn fixtures. Input acceptance mới đạt13/13fixtures trên Kaggle; chưa phải detector scoring. Chưa chạy detector replication; fgd-dev thiếu 10 reserve còn khóa nên không báo đủ64. [Inventory](W5_REPLICATION.md).

M2 freeze **19/11 23:59 VN**. FAD là set-level, báo sample size và bias hữu hạn n; bootstrap CI không bỏ bias. W3 metric dùng để mô tả panel cân bằng, không đại diện mặc nhiên phân bố tự nhiên toàn TEST và không chọn phương pháp.

\newpage

# 7. Ba negative pilots và bài học

**Đã kiểm:** M02/M03/M05 đều **KILL** dưới full frontier đã khóa: S, M1 DSP, X và bốn X/S blends. Fit16/dev24 theo TRAIN sources; 10 reserve vẫn đóng. Không chạy lại phiên bản với tuning trên dev cũ. [Bằng chứng pilot](PILOTS.md).

| Method | ΔFAD so S [CI95%] | Lý do KILL |
|---|---|---|
| M02 | +0,04438 [0,02550; 0,06687] | Vượt NI margin +0,02; không thắng full frontier |
| M03 | +0,03898 [0,01534; 0,06852] | Necessary gain fail, full frontier cũng fail |
| M05 | +0,05113 [0,03249; 0,07280] | ViSQOL giảm, full frontier fail |

M02 có ΔViSQOL so S **+0,0009305**, CI99,1667% **[+0,0002766; +0,0018009]**, nhưng signal nhỏ này không đủ để scale. FAD cohort24 có bias/phương sai; KILL là quyết định cho phiên bản theo protocol, không phủ định toàn họ residual methods.

Diagnostic post-hoc cho RMS(Y−S)/RMS(S): M02 **0,01026**, M03 **0,05213**; paired difference **−0,04187 [−0,05157; −0,03202]**. Điều này mô tả mức can thiệp khác nhau, không chứng minh nhân quả hoặc sửa verdict.

**Bài học:** điểm fidelity tăng không đủ để gọi cải tiến. Cần detector xác nhận lỗi phổ biến, attribution tới pipeline stage, rồi giả thuyết cơ chế có phép bác bỏ rẻ. Candidates v2 chỉ được chốt sau M2/M3 evidence; bảng hiện tại là [v1](METHOD_CANDIDATES.md).

\newpage

# 8. Ví dụ và timestamp — chưa có nhãn lỗi

Sáu ví dụ được khóa bằng metadata trước W2, một từ mỗi input group, vocal/no-vocal luân phiên. Không chọn bằng metric gain hoặc detector score. [Manifest chọn mẫu](../../outputs/v25/cohorts/r1_examples6.json).

| Item ID | Input group | Domain | Timestamp cho hình |
|---|---|---|---|
| 1202963_deg3 | Amplitude-single | vocal | 0–10 / 10–20 / 20–29,954s |
| 1487888_deg1 | Dynamics-single | no_vocal | như trên |
| 110188_deg2 | EQ-single | vocal | như trên |
| 2011212_deg6 | Multi | no_vocal | như trên |
| 1907222_deg4 | Reverb-single | vocal | như trên |
| 1990977_deg3 | Stereo-single | no_vocal | như trên |

**Đã kiểm:** sáu spectrogram đã chạy trên Kaggle, collect/hash/register; đủ C/X/V/Cv/S với cùng thang và common support. Hình không tự là detector; không gán robotic/reverb/muted bằng quan sát phổ. Bản PDF dùng JPEG để giới hạn dung lượng; PNG gốc và SHA nằm trong manifest r1-examples-r1. Nhận xét lỗi và localization chỉ thêm khi tai hợp lệ cho kết quả.

Script: `scripts/v25/r1_examples_worker.py`; Hann2048/hop512, power trung bình hai kênh, fixed color range −100..0dB re1.0, 0..16kHz. Các mốc thời gian là vùng xem trước đã khóa, chưa phải thời điểm lỗi được xác nhận. Audio giữ private trên Kaggle; không có lượt nghe của nghiên cứu này.

\newpage

## Spectrogram examples 1–2

![1202963_deg3 · Amplitude-single · vocal; descriptive, no artifact label.](figures/r1_examples/1202963_deg3.jpg){width=100%}

![1487888_deg1 · Dynamics-single · no_vocal; descriptive, no artifact label.](figures/r1_examples/1487888_deg1.jpg){width=100%}


\newpage

## Spectrogram examples 3–4

![110188_deg2 · EQ-single · vocal; descriptive, no artifact label.](figures/r1_examples/110188_deg2.jpg){width=100%}

![2011212_deg6 · Multi · no_vocal; descriptive, no artifact label.](figures/r1_examples/2011212_deg6.jpg){width=100%}


\newpage

## Spectrogram examples 5–6

![1907222_deg4 · Reverb-single · vocal; descriptive, no artifact label.](figures/r1_examples/1907222_deg4.jpg){width=100%}

![1990977_deg3 · Stereo-single · no_vocal; descriptive, no artifact label.](figures/r1_examples/1990977_deg3.jpg){width=100%}

\newpage

# 9. Kế hoạch paper sau M3

**Giả định kế hoạch, chưa thực thi:** chọn ba candidate mới từ lỗi/model stage đã được xác nhận trên TRAIN. Cần ≥12 candidates, ≥4 ý tưởng mới, ≥3 families và ba prior-art searches/candidate. Không lấy prevalence của 192 TEST để chọn phương pháp.

| Gate | Công việc và điều kiện |
|---|---|
| G1 / Phase P | Fresh TRAIN fit/dev; thắng cùng endpoint trên full frontier, giữ NI margins; ≤10 quota-h/pilot |
| G2 / Phase Q | Replicate exact winner trên nguồn mới và seed/config thứ hai, power calculation khóa trước |
| G3 / Phase S | Full-train split/holdout khóa; timing forecast ≤60% weekly quota còn lại; holdout xác nhận; commit FREEZE |
| G4 / Phase T | Chỉ một lần official-test khi G3+FREEZE+**F8** đầy đủ |
| G5 / Phase D | Baselines/ablations, limitations và reproducibility, manuscript tiếng Anh build được |

Hiện chưa G1/G2/G3 và **F8 trống**. Nếu chưa có F8, hoàn tất TRAIN analyses và bản thảo với test tables “pending”; không tự chạy Phase T. Một vòng ba pilots không WIN → học lại và lập candidates; hai vòng không WIN → DIRECTION_NOTE để team quyết định, không tự chuyển hướng.

Venue fallback theo lịch đã kiểm: **ICML2027, A***; abstract14/01, full22/01/2027 AoE, 8 trang main text. Đây là lựa chọn planning khi F9 trống, chưa khẳng định đủ novelty/gain. [Bảng venues](VENUE_CHECK.md). Không submit hoặc công bố ở bất kỳ nơi nào.

\newpage

# 10. Giới hạn, nguồn và việc còn thiếu

**Đã kiểm:** một dataset, degradation tổng hợp, panel cân bằng, chưa có human listening. Injected artifacts không bao trùm mọi biểu hiện tự nhiên; separator có leakage; ASR pseudo-reference có thể sai; generic quality ear có thể thiếu đặc hiệu. Metric không chứng minh human preference. FAD hữu hạn n có bias. K1 long proxy không phải full-song liên tục. Clip-metric gap kế thừa vẫn chưa giải quyết.

**Đã đọc:** [SonicMaster v5 §6 và A.10](https://arxiv.org/html/2508.03448v5#A10) nêu hạn chế latent space, robotic voice/intelligibility và chaining. [OpenReview T0HjpdCPxU](https://openreview.net/forum?id=T0HjpdCPxU) forum và API2 vẫn yêu cầu browser verification ngày16/11 (API403); điểm3/3/4, accept và các weakness trong REQUEST là **thông tin kế thừa từ reviewer**, chưa được xác minh mới ở lần này. Không ghi yêu cầu đọc review là hoàn tất.

Nguồn cách báo cáo: [SAMPL](https://equator-network.org/reporting-guidelines/sampl/SAMPL-Guidelines-6-27-13.pdf); [FAD và sample-size bias](https://arxiv.org/abs/2311.01616). Learn notes và implementation links nằm trong [R1](learn/R1.md), [W3](learn/W3.md), [W4](learn/W4.md), [A](learn/A.md). Mọi compute/test khoa học chạy Kaggle; Mac chỉ chỉnh sửa, packaging và orchestration.

| Phần còn thiếu | Mốc xử lý / fallback đã khóa |
|---|---|
| Full M1, independent pairs, no-vocal transport | 17/11 23:59; freeze ADOPTED/FAILED/UNVALIDATED |
| W2 sheet, W3 full, W4 taxonomy | 19/11 23:59; báo ít hơn ba nhóm nếu gate không đủ |
| A OFAT/seed/importance và H-A verdicts | cutoff19/11 18:00; shard muộn vào addendum |
| Sáu hình đã có; PDF build kiểm trang/font; candidates v2 còn thiếu | R1hard20/11 23:59; gaps phải có ngày và lý do |
| W5 nếu chưa kịp | Việc đầu sau R1, trước method selection |
| Human listening | Kế hoạch future/camera-ready cho team; không thực hiện ở đây |

Bản nháp này không đóng M3. Bản cuối sẽ thay các phần PENDING bằng kết quả có hash hoặc gap đã freeze, rồi mới bắt đầu paper track.
