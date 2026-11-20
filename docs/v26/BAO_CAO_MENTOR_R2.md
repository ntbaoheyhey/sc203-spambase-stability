---
title: "SonicMaster — kiểm toán và sửa pipeline suy luận"
subtitle: "K1+ WIN · K2/K5/K7a gain nhỏ · K3/K7b NULL · test60 NO_DOMINANT_STAGE"
date: "20/11/2026 · giờ Việt Nam"
lang: vi
fontsize: 11pt
papersize: a4
geometry: margin=19mm
mainfont: Arial
sansfont: Arial
monofont: Menlo
colorlinks: true
---

## 2026-11-20T04:34:28.414804+00:00 — tiếp nhận replay H5, ledger và C4 source parity

[H5 source-snapshot replay](../v32/C3_REPRODUCTION_INTAKE.md) của C3 tại `bb7cd2b05afc` đã được C1 kiểm 5 input pins, 3 output hashes và 20 trường khoa học. Table/source-deltas khớp nguyên bytes. [Hướng dẫn tái lập Paper A](../v32/PAPER_A_REPRODUCTION.md) được liên kết từ README, khóa source/reference/input/runtime; lệnh mới chỉ được kiểm metadata/cú pháp, chưa chứng nhận private GitHub/README route. Đây không là estimator độc lập mới hoặc full-paper reproduction.

[C4 FAD/CLI/SEP](../v32/C4_FAD_CLI_INTAKE.md) tại `b6799dd33cad`: saved-vector TRAIN64 FAD khớp 12 points/contrasts và 7 controls theo pinned implementation C1; C1 kiểm bundle 19 source hashes và hai function ASTs. SM5 nguyên CLI PR5 xuất PCM_16 đúng 1323000 frames trên hai nguồn cố định; SEP r3 đủ support 1320960, không metric/training. Giữ r1/r2 failures, SM0 length khác và các gap author-score/environment/adapter parity. Không full harness/FREEZE hoặc quyền C2 dev/confirm.

[Ledger C3](../v32/C3_MANUSCRIPT_INTAKE.md) tại `55ba3bf0fd6c`: 5268 numeric occurrences/32 docs; C1 kiểm vị trí token, 13 evidence hashes và 814 saved-value bindings, gồm 128 manuscript bindings chọn trước khi intake. Labels là 771 MATCH_INDEPENDENT, 12 MATCH_WITHIN_MC, 5 lần lặp FAD MISMATCH, 26 PROVENANCE_OK và 4454 NOT_TRACEABLE. NOT_TRACEABLE gồm ngày/cấu hình, không là kết luận số sai. Snapshot không chứng nhận prose mới, toàn manuscript hoặc peer review chính thức; ba FAD discrepancies vẫn giữ.

C2-026 giữ pin `13cb5d1b4b`, không merge trước05:02:08UTC; C4-013 pin `6718d1a841e8`, không trước05:14:01UTC ngày20/11. Chưa merge lane mới. [Đối soát mới](../../outputs/v32/provenance/resume_integrator_20261120T042647Z.json): sáu aggregate COMPLETE, W5 authenticated-absent,0active C1; không submit/cancel. Đĩa 51.440GB, chỉ file nhỏ; automation15phút cùngID, dispatcher25688/caffeinate25690, leasesv2/c1_residual=[] giữ nguyên. N/no V/T/confirm và F8 trống; PDF/report/legacy bất biến.

## 2026-11-20T04:11:23.596066+00:00 — thêm kiểm chứng có phạm vi, giữ disposition N

C3 tại `b4586170bac3`: tám tail vectors K1/H1 giữ cận dưới dương sau LOO và loại1/2/4/8 effect lớn nhất; chỉ độ nhạy sau outcome, chưa full NI/compound WIN hoặc perceptual validation. Raw C4 có30Mel-SSIM/30KL MATCH_INDEPENDENT ở tolerance đãkhóa; loại PQ/ViSQOL/aligned/FAD/vocal/full harness. [Intake](../v32/C3_ROBUSTNESS_INTAKE.md).

C4 tại `7218953a381a`: hai fixed TRAIN sources mỗi nguồn48VALID records/sáu raw C/X scalar parity rows,0restoration/separation calls mới; SM0 CLI khả thi nhưng output PCM_16 dài2200920frames và chưa author-score/environment/adapter-parity reproduction. Quyền đọc17H1kernels+metricwheels đãkiểm, không C1 IAM mutation. [Phạm vi](../v32/C4_FOLLOWUP_INTAKE.md).

H6 có một khác biệt export contract trong cached source: PCM_16 so với candidate snapshot FLOAT. Chưa live runtime/output-byte proof, không whole-cohort ruling hoặc quyền reuse/recompute; F8 trống. [Audit nguồn](../v32/H6_EXPORT_COMPATIBILITY.md).

C2-026 pin13cb5d1b4b vẫn NONBLOCKING tới05:02:08UTC; chưa merge lane mới. N là disposition của prereg, không empirical failure của phương pháp đãfit. Report/PDF/legacy giữ nguyên. [Exact-ref và GitHub/PR4](../../outputs/v32/provenance/resume_integrator_20261120T040719Z.json) xác nhận sáu aggregate COMPLETE, W5 authenticated-absent,0active C1; không submit/cancel.


Cập nhật v32b 2026-11-20T02:21:23.343330+00:00: full localisation test60 COMPLETE/verified; core30/30, supplement60/60, bundles6/6. Report đã pushcbbefac055: **SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE**. Primary48 đủ ở ba model/raw-aligned; A−F/B−F CI dưới>0 nhưng mọi paired A−B CI chứa0. Không equivalence/causal attribution; tên umbrella không quy nguyên nhân cho separator. [Report](../v29/LOCALISATION_REPORT.md), [diễn giải](../v32/LOCALISATION_INTERPRETATION.md), [review metadata C1](../../outputs/v32/provenance/localisation_full_reviewed.json), [resume/API](../../outputs/v32/provenance/resume_v32b.json). H2-Q WIN_SHORT_GRID; H1/H3/H4/H5/H7 giữ verdict. H6 metadata798nguồn/5586item, F8 trống. PDF R2 và bản đọc16trang giữ snapshot lịch sử.

Người dùng quyết B do C2 là paper chính hướng ISMIR2027; A là audit có đối chứng và kết quả âm. PR5 đã có lợi ích; K1+ không thêm trênPR5 ở30s, H3 hai quality NULL và H4 unresolved. C3 nhận result/proof đã commit để tái tính. F8 vẫn trống. PDF R2 hiện giữ snapshot lịch sử, chưa phải bản phản ánh cập nhật này.

Cập nhật kiểm bản đọc 2026-11-20T02:40:24.082407+00:00: [Bản đọc v32 PDF](../v32/PAPER_READING_COPY.pdf) / [Markdown](../v32/PAPER_READING_COPY.md) đã kiểm đủ14 trang,119 khối văn bản và82 URL; [review](../../outputs/v32/provenance/reading_copy_reviewed.json) ghim prose7cf11c6344 và renderer dc6e472fef. Các report khoa học, PDF16trang lịch sử và PDF R2 giữ nguyên. [C3 tiếp nhận](../v32/C3_PRIMARY_INTAKE.md) xác nhận scalar K1+/H1, runtime theo tolerance đã khóa, H1 cấu trúc, H2-G và H5; FAD độc lập/V3/V4 và kiểm manuscript chưa đủ, không gọi full five-gate WIN đã kiểm độc lập.

Bổ sung H6: [identity metadata đầy đủ](../v32/H6_IDENTITY_ADDENDUM.md) đã đối chiếu1.000source/7.000item tại revision đãpin và1.894shard hashes. Inventory cache798source/5.586item khớp toàn bộ;202source/1.414item chưa có trong17cặp cache không đồng nghĩa thiếu trên Kaggle. Chưa waveform/reference bytes, exact-config reuse, final protocol/FREEZE/F8; không official package. PDF v32 giữ snapshot prose trước bổ sung này.

Cập nhật tiếp nhận 2026-11-20T03:08:19.434814+00:00: [C3 kiểm test60 primary](../v32/C3_TEST60_INTAKE.md) tại `5332cfc7a1`: 60 identities, 66 comparisons, 288 floor checks và 576 loss checks khớp; gates/verdict/subreason khớp. Waveform và bảng subgroup/no-vocal/head-tail của test60 chưa được xác minh độc lập. C1 chỉ đối chiếu hash/flags, arithmetic do C3 chạy Kaggle.

[FAD intake C3](../v32/C3_FAD_INTAKE.md): tại `ca4be529ae`, ba point MISMATCH (K1 raw, H1 raw/aligned) vẫn được phép tính thứ ba xác nhận; K1 aligned MATCH_INDEPENDENT. Bốn CI MATCH_WITHIN_MC và NI upper PASS theo tolerance đã khóa. Cả ba diagnostic dùng cutoff gốc đều tái lập point C1; đây là kiểm implementation sau quan sát, không là evidence thống kê độc lập. Giữ số C1 gốc có nhãn pinned estimator và số C3 riêng; không đổi estimator, tolerance, verdict hoặc chứng nhận full five-gate WIN. [Receipt cập nhật](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json), [deviation](../v32/DEVIATIONS.md).

[Báo cáo N của C2](../v32/C2_N_DISPOSITION.md) đã hoàn tất tại `c65619341a` (report commit `96786d3168`), C1 đã kiểm SHA/timing/copied primary và gates. Blind prereg `3e92262967` có trước VERDICT C1-012 và ánh xạ SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE sang **N / no V/T search**. Không method fit, scientific GPU hay confirm; đây là disposition của gate, không là thất bại thực nghiệm của một phương pháp đã đánh giá. Mục tiêu paper có phương pháp mới chưa đạt. Cohort144/240 giữ nguyên; checkpoint exposure UNKNOWN, artist/album independence UNPROVED, waveform hashes pending. Bản final N chưa merge vào C1; C2-026 pin `13cb5d1b4b` trong cùng batch NONBLOCKING không merge trước `2026-11-20T05:02:08+00:00`. F8 vẫn trống.

C3 đã kiểm báo cáo N tại `ca4be529ae`: 18 contrasts/54 số hiển thị khớp primary được kiểm độc lập; prereg/cohort/timeline ghi nhận không có sai khác cụ thể trong scope đó. Records không loại trừ unlogged prior reads/jobs; artist/waveform/checkpoint independence và synthetic-power numerical audit còn ngoài chứng nhận. [Receipt tiếp nhận C1](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). N/no V/T/confirm giữ nguyên.

[C4 scalar harness](../v32/C4_SCALAR_INTAKE.md) đã merge tại `07ee6d87fb` từ lane pin `8c0027edf4`: 189 path đúng prefix, 19 source bundled trùng từng byte với package H1 gốc. Hai nguồn TRAIN cố định, năm arm × sáu hàng mỗi nguồn = 60 scalar rows; receipts Kaggle ghi sai khác tối đa 0 cho PQ/ViSQOL/Mel-SSIM/directional KL và exact support/lag/evaluator binding. C3 đã nhận pin C1 để kiểm độc lập. FAD distribution, vocal scoring, full harness admission và FREEZE còn mở; không C2 dev/confirm theo nhánh N.

# 1. Kết quả đã có và câu hỏi đang kiểm

Theo chỉ thị mentor ngày 18/11, ưu tiên số 1 là định vị lỗi vocal giữa separator, Oobleck VAE và restoration transformer; K-track chạy nền. v29 là thí nghiệm localisation mới, V0 KILL giữ nguyên. Đã khóa TRAIN 24 để chọn 2–3 separator và test 60 từ panel192 đã chạm (48 vocal + 12 no-vocal); chỉ ngoại lệ localisation này được duyệt. Không tune/chọn phương pháp trên test, không WIN; F8 vẫn trống. [Prereg và giới hạn attribution](../v29/PREREG_LOCALISATION.md).

**TRAIN native selection lịch sử:** HTDemucs/SCNet chỉ FAIL native-resum, nên bản native có verdict **SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT**; giữ nguyên trong phụ lục. Ruling v29b trước test chuyển cả ba separator sang native vocal và residual accompaniment, giữ các screen khác/floor calibration, và đã mở test60. Full test60 residual đã COMPLETE/verified: SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE; A/B đều vượt envelope nhưng CI paired A−B chứa0, chưa quy lỗi VAE/transformer. Mel TRAIN worker COMPLETE dù platform CANCEL_ACKNOWLEDGED; không rerun. [Báo cáo và phụ lục native](../v29/LOCALISATION_REPORT.md).

**Đã kiểm:** pipeline chính thức tiếp tục chia chunk khi chunk đầu đã phủ đủ clip 30 s. Chunk thứ hai chỉ có 10 s dữ liệu thật và 20 s zero padding. Trong phép thử TRAIN 12 nguồn trước đây, chênh lệch official loop trừ single pass ở vùng đuôi là PQ−0,2931, CI95[−0,4689;−0,1402], và ViSQOL−0,1660, CI95[−0,2269;−0,1127]. Đây là kết quả kế thừa, không phải replication v26 và không phải cải thiện mới trên baseline nghiên cứu vốn đã dùng single pass. [Bằng chứng K1](../v25/K1_SKIPCHUNK.md).

**Đã kiểm mới:** K1+ WIN trên đủ 64 nguồn, cả quality ở đuôi và runtime; K5 R10 WIN nhỏ trên confirmation 56 với FAD tăng trong NI. K2 peak và K7a carry OFF WIN nhỏ trên confirmation 56; K3 Z646 và K7b latent NULL trên confirmation 56. K6 oracle và V0 KILL trong phạm vi đã thử; không mở input/self-ref hoặc V1. K4 và long-proxy giữ phạm vi khám phá, không suy natural full-song.

# 2. SkipChunk ở quy mô lớn và long-form

Cohort mới được tuyển từ official TRAIN cùng revision ghim. Pool 200 cũ không còn đủ nguồn mới có nhãn cân bằng; người dùng đã duyệt bổ sung sampling frame 512 nguồn, chọn bằng SHA256 với seed 20261117. Nhãn vocal/no-vocal dùng quy tắc T6 cố định trên Kaggle trước khi khóa cohort và trước metric phục hồi. K1+ và pooled-reference dùng nguồn riêng. Batch2 đã có510 nhãn T6; K5 khóa64 nguồn mới32/32 vocal/no-vocal, pilot 16 cân bằng8/8; không chọn bằng metric phục hồi. [Phương án đã duyệt](prereg/TRAIN_POOL_EXTENSION.md).

K1+ **WIN** trên đủ 64 nguồn TRAIN đã khóa: raw tail S_on−S_off ΔPQ +0,307054 [+0,229557; +0,395787], ΔViSQOL +0,220620 [+0,184964; +0,257675]. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN. FAD theo pinned estimator C1 -0,005218 [-0,013908; +0,002060]: NI theo margin +0,02; CI cắt 0 nên chưa có superiority. Runtime giảm -5,233744 [-5,668052; -4,732741] s/source theo chiều fix−baseline. [Verdict và bảng đầy đủ](../v28/K1PLUS_SCALE_VERDICT.md).

So single pass, official loop và restitch cùng chunks theo input start thật. S_on là fix chính khóa trước outcome; S_fix chỉ contrast cơ chế, không chọn lại. Common support 1320960 samples, tail từ 20 s; source-bootstrap 10.000 draws, seed 20261117. Cohort64 gồm pilot16 +48 nguồn bổ sung, mọi nguồn đủ primary/whole. Pilot đã mở scale theo gate point, scale nay đủ whole NI/FAD CI; không dùng selection/confirmation8 của K5 để diễn giải K1+. Runtime gồm policy/export và first-call warmup, model setup tách riêng. [Receipt independent](../../outputs/v28/provenance/k1plus_scale_verdict_verified.json).

Metadata ghim có 23.500 nguồn TRAIN, mỗi nguồn chỉ một interval 30 s. Vì vậy các đoạn sẵn có không ghép thành 60–120 s nhạc liên tục thật. Proxy mới 16 nguồn đã chấm: lag span S_off−S_fix theo xcorr là 8160.0625 samples, CI95 [8159.6250; 8160.4375]; GCC-PHAT cho 8.160 samples. Hai estimator khác nhau ở contrast S_corrected−S_fix, nên giữ cả hai. Đây là hình học trên đoạn lặp, không phải quality full-song tự nhiên; worker ghi INCONCLUSIVE_FULLSONG_GENERALITY. K7 đủ prerequisite, cohort64 khóa; latent pilot đủ16, INCONCLUSIVE_PILOT / SCALE_TO_64 theo point gate; waveform pilot chọn N10 và cũng mở scale theo point gate. [Báo cáo proxy](../v28/K1PLUS_LONG_PROXY_REPORT.md). [Audit metadata](../../outputs/v25/provenance/longform_metadata_audit.json).

# 3. Bảng audit pipeline

[Bảng audit đầy đủ](PIPELINE_AUDIT.md) giữ cả kết quả âm và thiếu bằng chứng. Hiện có K5 WIN nhỏ, K2 WIN nhỏ, K1+ WIN, K6 oracle KILL, V0 KILL tuyến đã thử và K4 INCONCLUSIVE khám phá. Ruling v28b chấp nhận PASS_NUMERICAL: scalar atol1e−5, CLAP component atol1e−6, các field nhận dạng/count/support vẫn exact. Giữ exact FAIL lịch sử; không chạy comparator mới. K1+/K5/K2/K3/K7a/K7b đã hoàn tất primary scale; gate khoa học giữ nguyên. [Ruling](../../outputs/v28/provenance/decision_parity_v28b_ruling.json).

| Mục | Câu hỏi | Trạng thái đã kiểm |
|---|---|---|
| Microscope vị trí | Lỗi tập trung ở biên clip hoặc chu kỳ2048 samples? | Archived TRAIN 16 aggregate COMPLETE; INCONCLUSIVE khám phá; heatmaps và CI đã có |
| SkipChunk quy mô lớn | Hiệu ứng đuôi có lặp lại trên nguồn mới? | WIN trên64, cả hai tail metrics và năm whole NI gates PASS; runtime giảm. Proxy vẫn không chứng minh full-song tự nhiên |
| Pooled reference | Oracle có headroom, self-ref có thu hồi được phần nào? | Oracle KILL trên confirm 8 ở cả guidance; không mở input/self-ref; aggregate đã thu/hash PASS |
| Clamp và decode length | Over-range/carry và shortfall 2040 samples có ảnh hưởng đo được? | K2 peak WIN nhỏ trên confirmation56; K3 Z646 NULL trên confirmation 56; common pooled INCOMPLETE |
| Lưới bước Euler/stitching | Phân bố 10 NFE hoặc xử lý overlap có cải thiện được không? | K5 R10 WIN nhỏ trên confirm 56; FAD tăng trong NI, runtime tăng. K7b scale NULL: cả hai primary CIs âm. K7a scale WIN qua PQ nhỏ; ViSQOL/runtime CI cắt 0 |

K6 confirm 8, oracle_g1−zero_g1 raw whole: ΔViSQOL +0,004671 [−0,001977; +0,012879], ΔPQ −0,003978 [−0,012743; +0,002190]. Oracle_g2 cũng dưới ngưỡng headroom; **KILL**, không chạy input/self-ref. Runtime oracle_g1 tăng +0,5930 s/source [+0,5568; +0,6243]. Clean first10s encoded riêng là điều kiện tham chiếu cụ thể đã thử, chưa chứng minh là upper bound của mọi reference conditioning. [Verdict K6](../v28/K6_PILOT_VERDICT.md).

K5 R10−U10, xác nhận 56 nguồn ngoài selection 8: raw whole ΔViSQOL +0,003278766 [+0,001168030; +0,005522116], ΔPQ +0,000511323 [−0,001978128; +0,003138721]. **WIN theo prereg**, cả năm CI-bound NI gates PASS. FAD tăng +0,003457225 [+0,000042735; +0,006936562], xấu đi nhưng vẫn trong margin +0,02; gain ViSQOL rất nhỏ, không có claim cảm nhận/robotic. Runtime tăng +0,039770706 s/source [+0,028565042; +0,050153054], cùng 10 NFE; aligned cũng WIN. [Verdict và evidence](../v28/K5_SCALE_VERDICT.md).

K2 **WIN trên confirmation56**, peak−hard: raw whole ΔPQ +0.008421821 [+0.004246652; +0.012658242], ΔViSQOL +0.003301656 [+0.001601818; +0.005266608]. Cả năm whole CI-bound NI gates PASS; aligned sensitivity cũng WIN. FAD +0.000005069 [-0.004776638; +0.005459695] chỉ NI, không superiority. Runtime tăng +0.025690855 [+0.012568213; +0.039273866] s/source. Selection8 đã loại khỏi xác nhận; gain nhỏ, không claim cảm nhận/robotic hoặc generality. [Verdict và hashes](../v29/K2_SCALE_VERDICT.md).

K3 **NULL trên confirmation 56**, Z646−B645, primary raw full/last3: ΔPQ +0.015462543 [-0.013532146; +0.045534429], ΔViSQOL -0.003309075 [-0.006048500; -0.000541434]. PQ chưa có superiority, ViSQOL giảm nhẹ; cả năm whole NI gates PASS. Aligned sensitivity INCONCLUSIVE vì last3 ViSQOL chỉ có 37/56 nguồn; 19 cửa sổ dưới 3 s giữ NA. NULL nghĩa là không đạt WIN theo gate, không chứng minh effect bằng 0. Target 3 s chưa có validation cảm nhận riêng; [giới hạn độ dài](../v29/LEARNING_v29.md). Pooled common vẫn INCOMPLETE_COMMON_AGGREGATION; p0 bất biến, không recompute hoặc transport. [Verdict, runtime và hashes](../v29/K3_SCALE_VERDICT.md).

K7a **WIN trên confirmation 56**, N10−L10 (carry OFF−ON), primary raw blend_mean: ΔPQ +0.010451608 [+0.001462799; +0.021424768], ΔViSQOL +0.001846464 [-0.002020856; +0.006082729]. Chỉ PQ đạt superiority; CI ViSQOL cắt 0. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN, không required missingness. Whole raw FAD +0.000547174 [-0.002094088; +0.002226215] chỉ NI. Runtime -0.046233640 [-0.132388239; +0.051280342] s/source, CI cắt 0, chưa xác nhận speedup. Delta gồm chênh I/O khi L10 ghi chunks còn N10 không ghi, không tách chi phí conditioning. Gain PQ nhỏ trên proxy ghép variants, không là cải thiện cảm nhận/robotic hoặc natural-song generality. [Verdict và evidence](../v29/K7A_SCALE_VERDICT.md).

K7b **NULL trên confirmation 56**, L_grid−W_grid, primary raw blend_mean: ΔPQ -0.019908603 [-0.038256978; -0.001890174], ΔViSQOL -0.021316428 [-0.039906314; -0.005152602]. Cả hai primary CIs dưới 0, không có superiority; cả năm whole NI gates PASS. Aligned sensitivity cũng NULL, required missingness rỗng. Whole raw FAD -0.002543418 [-0.005481187; +0.000668698] chỉ NI, chưa superiority. Runtime tăng +0.120248493 [+0.041072072; +0.200472280] s/source. NULL không là equivalence hoặc effect bằng 0. [Verdict và evidence](../v29/K7B_SCALE_VERDICT.md).

K4 giữ INCONCLUSIVE khám phá: CI phase2048 cắt0, không biến1.086 candidate rows thành phát hiện độc lập. ViSQOL<3s và Mel-SSIM block2048 không đủ support đều NA; metric có padding/context phải ghi đúng miền hiệu lực. [Bảng số, heatmaps và giới hạn](../v27/K4_POSITION_REPORT.md).

# 4. Related work đã kiểm

**Prior art trực tiếp:** [SonicMaster PR #5](https://github.com/AMAAI-Lab/SonicMaster/pull/5) do `zonnart17-collab` mở ngày 24/08/2026 đã mô tả shortfall 2040 samples và đề xuất VAE-native chunk/carry geometry để sửa clock drift và trim tail. Tại lần đọc 17/11, PR còn open, chưa merged. Đã kiểm diff/helper ở head `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`: vòng lặp vẫn theo `start < total`, chưa dừng khi chunk đã phủ đủ tín hiệu. Do đó SC203 phải dẫn nguồn clock fix đã có trước, phân biệt với bỏ chunk dư và phép đo chất lượng ghép cặp; không tuyên bố phát hiện đầu tiên của shortfall/clock drift. Validation tác giả PR không phải measurement đã chạy của SC203. [Đối chiếu mã](../v27/UPSTREAM_PRIOR_ART.md).

[Stable Audio Open](https://arxiv.org/abs/2407.14358) cung cấp bối cảnh mô hình mở cho stereo 44,1 kHz; đã đọc §2.1/4.1/5.2 cho v29: reconstruction VAE được đánh giá riêng, music subset no-singing; chưa chứng minh vocal artifact của SC203. [Classifier-Free Diffusion Guidance](https://arxiv.org/abs/2207.12598) giải thích việc phối hợp nhánh conditional/unconditional; điều đó không chứng minh guidance cao hơn sẽ cải thiện restoration. [MultiDiffusion](https://arxiv.org/abs/2302.08113) đề xuất gắn nhiều quá trình diffusion bằng ràng buộc chung cho ảnh; hiệu quả adaptation trên latent SonicMaster được kiểm riêng ở K7b, không kế thừa gain từ paper.

**Prior art gần K7:** [A²SB v2](https://arxiv.org/html/2501.11311v2), §3.6, đã dùng MultiDiffusion cho phục hồi audio với averaging overlap mỗi sampling step. K7b là adaptation có matched controls trên latent SonicMaster; không nhận ý tưởng consensus mỗi step cho audio là mới. [Code và giới hạn đã kiểm](learn/K7_PRIOR_ART_UPDATE.md).

[Apollo](https://arxiv.org/abs/2409.08514v2), của Kai Li và Yi Luo (ICASSP 2025), nghiên cứu phục hồi audio; implementation ghim dừng chia chunk khi đã phủ tín hiệu. Đây là đối chiếu logic hữu ích, chưa phải replication thực nghiệm SC203 trên Apollo. [Resemble Enhance](https://github.com/resemble-ai/resemble-enhance/blob/8e978149bfe8abab3eb77d965d579a111afdb0ff/resemble_enhance/inference.py#L39) ước lượng offset bằng correlation trên log-mel và dịch vị trí ghép. Cơ chế này khác phép đo lag waveform dùng trong SC203; chưa có kết quả so sánh hai cách.

[Đọc mã generality](../v29/GENERALITY_CODE_READING.md): AudioSR chunking là ứng viên gần hơn; Resemble còn khác fade/padding. AudioSR cost-r2 COMPLETE, **NOT_CHEAP_AT_LOCKED_SETTINGS**: chunk đầu mất 71,010 s, qua ngưỡng 180 s; peak reserved 14,264 GiB vượt ngưỡng 14 GiB. Output đủ mẫu, checkpoint đầy đủ, không OOM; chưa gọi metric hoặc chấm chất lượng. Đã kiểm sáu output hashes và một registry row. Study cost cũ vẫn park theo prereg, không hạ precision/steps hoặc nới gate. H3 là nghiên cứu mới đã khóa gate phần cứng trước quality và đã cho AudioSR NULL; không đồng nhất hai study. [Verdict và evidence](../v29/AUDIOSR_COST_VERDICT.md).

Antigravity hỗ trợ literature và venue crawling; các file nhập giữ SHA và kiểm ba claim mẫu. Chỉ facts đã kiểm độc lập được dùng, không nhận SELF_CHECK là chứng cứ. AGR34/35 đã đóng sau một vòng sửa; loại claim fix chưa được chứng minh và quy cách venue thiếu nguồn. [Review mới](../v28/AG34_AG35_REVIEW.md), [log kiểm các bản trước](AG_VERIFY_LOG.md).

**Prior art cho V:** [Music Source Restoration](https://arxiv.org/abs/2505.21827v1) của Zang và cộng sự đặt mục tiêu khôi phục nguồn chưa xử lý, cung cấp RawStems và U-Former baseline. [Restore, Separate, Restore](https://arxiv.org/html/2610.08284v1), §2.2, dùng mixture restoration → separation → các restoration expert theo stem, có fine-tuning trên artifact thật của separator. [Repo tác giả](https://github.com/theMoro/music_source_restoration) xác nhận ba stage được train riêng. SC203 kiểm một can thiệp không retrain lên codec đã đóng băng; không nhận ý tưởng separate/process là mới. Đích true stems của prior art cũng khác pseudo-reference Sep(C) trong V0.

# 5. Phase A cho trợ giảng

Đã hoàn tất phân tích 62 cấu hình, trong đó đủ 40 joint. Năm cấu hình cuối J26/J27/J29/J31/J35 COMPLETE; bảy file kết quả đã kiểm hash. Guard importance đã xác minh đúng 2.560 identities (40 cấu hình × 64 nguồn); lần collection cuối 17/11 07:16:13 UTC. Gói fANOVA/PED-ANOVA full40 đã COMPLETE trên cementtttt, chín file kiểm hash; cả sáu outcome vượt baseline mean39 theo MAE/MSE LOOCV đã khóa. Worker thống kê 22,961s CPU. Phase A DONE, không mở lại theo lịch cũ.

Trong surrogate fANOVA, PQ có normalized importance prompt 0,4946 / guidance 0,2853; ViSQOL prompt 0,4121 / guidance 0,3932. Runtime nổi bật solver 0,3206 / steps 0,2957 nhưng LOOCV R² chỉ 0,2947. PED-ANOVA top 25% cho thứ hạng khác; giữ cả hai, không suy nhân quả hoặc chọn cấu hình từ importance. [Bảng đủ và giới hạn](PHASE_A_IMPORTANCE.md).

Cấu hình gốc dùng VAE mode là tất định: seed floor bằng 0 không phải ước lượng noise. Độ bất định cần báo là source-bootstrap CI, không thay bằng phương sai giữa seeds. Các so sánh nhiều cấu hình có phạm vi mô tả; không chọn phương pháp bằng official test hoặc panel192.

# 6. Vocal — v29 localisation, V0 giữ KILL

v29 đã audit 192 nguồn / 960 version records và khóa 60 ID trước separator; TRAIN 24 riêng cho selection/calibration. S sẵn có là EXACT FP32 SkipChunk single chunk, không official-loop. Cv−C đo codec reconstruction; S−Cv đo phần lệch restoration path khỏi codec-clean target, không chứng minh transformer-only causality. Resum identity và agreement hai separator không bound stem bias. Prereg yêu cầu vượt empirical envelope, concordance≥2 và raw/aligned. Stage TRAIN 24 đã thu/hash PASS. Native selection lịch sử: HTDemucs/SCNet FAIL native-resum, Mel PASS. Ruling v29a/v29b trước test giữ native vocal và dựng accompaniment=mixture−vocal cho cả ba; mọi screen khác và calibration giữ nguyên, ba model được giữ. Native FAIL được bảo toàn trong phụ lục; resum identity không là evidence accuracy. Stage test60 và cả ba inference đã COMPLETE/verified; Mel r1 lỗi settings tuple/list được bảo toàn, remedy r2 đã kiểm hash. Scoring30core+60supplement và sáu bundles đã COMPLETE/verified; full aggregate đã cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE. Primary48 đủ; A/B đều vượt envelope nhưng mọi paired A−B CI chứa0 ở cả ba separator/raw-aligned. Không equivalence hoặc causal attribution. [Learning và nguồn](../v29/LEARNING_v29.md), [ruling subset](../v29/TEST_SUBSET_RULING.md).

Theo đề nghị của thầy Triết, V0 khóa scope nominal EQ/Reverb và 8 nguồn TRAIN vocal trước outcome. Trên C/X, so HTDemucs/Oobleck split-residual với codec cả mix; giữ identity, separation-only, codec-after-resum và split-native làm controls. Không diffusion hoặc huấn luyện. Mix dùng C thật; vocal dùng pseudo-reference Sep(C).vocals, không true stem hoặc nhãn robotic validated. [Scope](../v28/V_SCOPE.md), [prereg](../v28/prereg/V0_DIAGNOSTIC.md).

**Đã kiểm: KILL_V0_TESTED_ROUTE.** Aggregate đủ nguồn/primary và 1536/1536 cells; 8 output hashes PASS. Trên degraded pseudo-vocal, ΔPQ −0,2311 [−0,5141; +0,0559] vượt point-loss margin −0,05, dù ΔViSQOL +0,1701 [+0,0821; +0,3019]. Clean pseudo-vocal đạt headroom: ΔPQ +0,2145 [+0,0554; +0,3937], ΔViSQOL +0,2702 [+0,1110; +0,4598]. Mix C/X đều qua point margins; raw ΔPQ tương ứng +0,1344 và +0,1224 là mô tả, không mở lại route. CI95 paired theo nguồn, 10.000 draws, seed 20261117; PQ degraded CI cắt 0, nên không diễn giải KILL point gate thành harm có ý nghĩa thống kê.

Controls cho thấy codec trên clean làm giảm reconstruction/proxy và native separation-only cũng đổi fidelity; split-native so codec-after-resum có tăng ViSQOL nhưng không phải candidate được chọn. Các phép so này chưa xác định nguyên nhân chính của robotic. Aligned giữ cùng chiều đánh đổi; [bảng raw/aligned và tất cả nguồn](../v28/V_TRACK.md). Không mở V1, không thay split-residual bằng arm khác sau dữ liệu. Kết luận chỉ cho separator/codec/scope đã thử, chưa kiểm pipeline restoration đầy đủ hoặc chứng minh mọi separator vô ích. Bootstrap không loại bias pseudo-reference. V0 giữ kết quả âm, K đã đóng. Full residual test60 cho NO_DOMINANT_STAGE; không chọn Method B từ test. H1 có PR5−baseline WIN/incremental structural NULL, H2-Q WIN_SHORT_GRID, H3 hai quality NULL, H4 NO_RESOLVED_MECHANISM; H5/H7 đã hoàn tất trong scope phụ. B thuộc C2, baseline/harness thuộc C4; F8 trống. [Quyết định và phần còn thiếu](../v28/PAPER_DECISION.md).

# Phụ lục A. Taxonomy đóng gọn và giới hạn nhãn

Đã kiểm: M1 đã chốt DONE WITH GAPS lúc 17/11/2026 23:59:22 giờ Việt Nam, không gia hạn. Không có cặp tai adopted ở vocal hoặc no-vocal; E1–E9/E2m đã có aggregate đầy đủ TRAIN 40 nhưng không đạt điều kiện ghép hai tai. EINT chỉ pilot4, E10 chỉ fixtures và no-vocal chưa validate. [Receipt freeze bất biến](../../outputs/v25/provenance/m1_freeze.json). W4 full đã COMPLETE: 192 nguồn mô tả, 0 nhóm lỗi được xác nhận. M2 đóng DONE WITH GAPS; present=NA không có nghĩa là không có lỗi. Không mở thêm detector, ngưỡng hoặc taxonomy.

**Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.** Nghiên cứu không thực hiện nghe bằng người.

Đã xuất [bảng hiện diện](../../outputs/v25/w2_presence.csv) (16896 hàng) và [bảng input/output](../../outputs/v25/w2_input_vs_output.csv) (2112 hàng); [receipt xuất metadata](../../outputs/v25/provenance/mentor_tables_export.json) xác nhận không tính metric, fit ngưỡng hoặc chọn phương pháp. Không có mã measured; mọi giá trị thiếu giữ NA, caption giữ cảnh báo trên. Panel192 không chọn bản sửa; v29 chỉ được locality subset 60 đã khóa, phần test còn lại chờ F8. Các kết quả thiếu, âm hoặc inconclusive được giữ trong báo cáo.

# Phụ lục B. Đánh giá sau toàn bộ primary scale

Sáu primary scale đã kiểm đủ: K1+/K2/K3/K5/K7a/K7b. K3 aligned INCONCLUSIVE và pooled common INCOMPLETE giữ riêng. [Receipt K7a](../../outputs/v29/provenance/k7_scale_verdict_verified.json), [hình scale](../v29/K_SCALE_FIGURE.md).

Runtime K7a gồm chênh I/O: L10 ghi chunks, N10 không ghi; cả hai giữ carry encoding. Không tách chi phí conditioning hoặc điều chỉnh số. [Source](../../outputs/v29/provenance/k7a_runtime_scope_reading.json). [Sơ đồ K1+](../v29/CHUNK_COVERAGE_FIGURE.md) tách input coverage khỏi decoded support, giữ credit clock upstream.

**NOT_READY_FOR_TARGET_SUBMISSION**: thiếu generality, attribution và validation cảm nhận. AudioSR cũ quality park; test60 residual-mode đã cho NO_DOMINANT_STAGE theo ruling v29b; F8 trống. K7 là proxy ghép variants; target 3 s chưa được validate riêng. CI pointwise chưa hiệu chuẩn conditional/family-wise coverage; confirmation 56 vẫn gồm confirmation 8 dùng mở scale. [Readiness](../v29/PAPER_READINESS.md), [giới hạn](../v29/LEARNING_v29.md).


### Cập nhật v30 — H5 hồi cứu và gói F8 dự thảo (19/11)

[H5](../v30/H5_REPORT.md) đã hoàn tất: sau Bonferroni2 endpoint/claim và Holm6, target-superiority của K1+, K2, K5, K7a còn đạtalpha0.05; K3/K7b không đạt. Không đổi verdict prereg, effect nhỏ hoặc giới hạn cảm nhận; chưa xác lập FWER cho compound WIN gồm NI/FAD và lịch sử selection. [Gói F8](../v30/F8_REQUEST_PACKAGE.md) đã chuẩn bị candidate/pins/script metadata, còn thiếu G3/finalFREEZE/finalbudget/F8. Full localisation đã COMPLETE/verified với NO_DOMINANT_STAGE. C3 đã nhận verdict để tái tính; C2 chỉ nhận sau prereg mù đã commit/push. Không thay gói F8 DRAFT thành quyền thực thi.

C3 đã kiểm các aggregate H2-Q/H3/H4/H7 tại `c7679aaab5a`: 144/48/72/12 đối chiếu, tổng276 MATCH_INDEPENDENT. C1 kiểm669 input pins, AST/payload nguyên bytes, bốn exact refs COMPLETE/private-v1/source và output hashes. H3 giữ hai NULL và Resemble whole ViSQOL NI FAIL; H4 giữ NO_RESOLVED_MECHANISM; H7 có384channel-RMS/12sign labels khớp. Phạm vi là saved scalar aggregation/decision logic; không chứng nhận FAD/runtime/structural aliases/waveform scoring hoặc secondary test60. [Intake](../v32/C3_SECONDARY_INTAKE.md), [receipt](../../outputs/v32/provenance/c3_secondary_intake.json).
