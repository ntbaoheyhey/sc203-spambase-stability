# H3 — generality trên ba implementation đã khóa

H3 full16 đã COMPLETE/verified: **POLICY_CLASS_OBSERVED_QUALITY_MIXED**. AudioSR và Resemble đều **NULL** raw/aligned; Apollo là **NULL_STRUCTURAL_IDENTICAL_PLAN**. Cả hai ứng viên giảm runtime nhưng không đạt quality WIN; Resemble còn FAIL whole ViSQOL NI. Không có replication quality benefit trong hai configured implementations đã thử. [Prereg](prereg/H3.md) và [pins](../../outputs/v30/provenance/h3_source_pins.json) giữ nguyên.

| Model / vai trò | Source commit | Geometry cấu hình | Bằng chứng hiện tại |
|---|---|---|---|
| AudioSR basic / positive | `d312fbab9f0e94087d9f2802d03cf184353cc805` | 28s input;15s chunk/2s overlap; starts0/13/26→0/13s | Full16 aggregate verified: NULL raw/aligned, tail ViSQOL âm; năm whole NI PASS; paired runtime giảm |
| Resemble Enhance / positive | `8e978149bfe8abab3eb77d965d579a111afdb0ff` | Cùng geometry; low-level API khác wrapper mặc định | Full16 aggregate verified: NULL raw/aligned; tail CIs cắt0, whole ViSQOL NI FAIL; paired runtime giảm |
| Apollo / negative control | `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6` | Hai plans đều0/13s | Full aggregate16 COMPLETE/verified; NULL_STRUCTURAL_IDENTICAL_PLAN; S_on alias waveform/record S_off |

## Verdict H3 tổng — 2026-11-19T19:33:53.153736+00:00

H3 full16 đã COMPLETE/verified: **POLICY_CLASS_OBSERVED_QUALITY_MIXED**. AudioSR và Resemble đều **NULL** raw/aligned; Apollo là **NULL_STRUCTURAL_IDENTICAL_PLAN**. Cả hai ứng viên giảm runtime nhưng không đạt quality WIN; Resemble còn FAIL whole ViSQOL NI. Không có replication quality benefit trong hai configured implementations đã thử.

`MIXED` là tên nhánh đã prereg cho trường hợp ít nhất một positive candidate NULL; ở dữ liệu này **cả hai đều NULL**, không ngầm có một model WIN. Vai trò “positive candidate” chỉ là lựa chọn trước outcome từ code pattern. Input coverage được quan sát ở nhiều implementation; tác động quality của stopping policy cần evidence riêng cho từng cấu hình. Không đổi model hoặc endpoint để cứu claim sau kết quả.

| Model | Verdict raw / aligned | Whole NI | Paired runtime Δ s/source [CI95] |
|---|---|---|---|
| AudioSR | NULL / NULL; tail ViSQOL âm | 5/5 PASS | −20.204687523 [−29.746861938; −10.557538510] |
| Resemble | NULL / NULL; cả hai tail CIs cắt0 | ViSQOL FAIL; 4/5 PASS | −16.539453023 [−17.053510330; −16.181563997] |
| Apollo | Structural identity | Flags do alias, không quality replication | 0 [0;0], cùng timing record |

Summary `hoangan269/sc203-v30-h3-summary-r1` được chạy trên Kaggle sau ba aggregate proofs đã commit; result SHA `191ca1b0324704c5332b50f03cc2d707737089bafb9c1c65448f3097b7078d15`. Nó chỉ áp rule đã khóa và giữ nguyên ba result, không model/metric/bootstrap mới hoặc audio access. [Bảng đầy đủ](results/H3_AGGREGATE.md), [proof](../../outputs/v30/provenance/v30-h3-summary-r1_verified.json), [đối chiếu ba result hashes](../../outputs/v31/provenance/h3_summary_full_readback_20261119T193353Z.json). CI pointwise, TRAIN16 tái dùng, FAD16 bias, speech→music/context của Resemble và order gắn worker vẫn áp dụng. H3 hoàn tất không mở F8 hoặc Method B; localisation test60 còn ưu tiên1.

## Resemble Enhance đủ16 nguồn — 2026-11-19T19:16:10.934824+00:00

Verdict **NULL** raw và aligned. Cả hai tail superiority endpoints đều có CI cắt0. Whole ViSQOL không đạt NI margin−0.02: raw lowerCI−0.090095305, aligned lowerCI−0.090536299; bốn gate whole còn lại PASS. Whole ViSQOL mean âm với CI loại0, nên không diễn giải NULL thành không có tác động hoặc equivalence.

| Vùng / metric | Raw mean [CI95] | Aligned mean [CI95] |
|---|---|---|
| tail / pq | +0.064807147 [-0.006067438; +0.146603892] | +0.053379029 [-0.030098404; +0.154976783] |
| tail / visqol | -0.085185422 [-0.255901368; +0.004825628] | -0.085745835 [-0.255447153; +0.003254411] |
| whole / pq | +0.017973632 [-0.006072537; +0.049719612] | +0.015587032 [-0.009599102; +0.047877008] |
| whole / visqol | -0.031072097 [-0.090095305; -0.000096797] | -0.031312452 [-0.090536299; -0.000244301] |
| whole / mel_ssim | -0.000500543 [-0.001840647; +0.000566435] | -0.001135405 [-0.002215326; -0.000287781] |
| whole / kl | +0.000043005 [-0.000096108; +0.000239002] | +0.000039788 [-0.000105073; +0.000237529] |
| whole / FAD | +0.004003090 [-0.009943415; +0.017638099] | +0.002869477 [-0.012189536; +0.018534802] |

Runtime S_off 57.466195017 → S_on 40.926741994 s/source; paired Δ -16.539453023 [-17.053510330; -16.181563997] s/source. Mean thay đổi tương đối từng nguồn -0.287671101 [-0.294078403; -0.282677931] (tỷ lệ, không ratio của hai mean). Worker speedup_confirmed=true/hardware_valid=true, calls3→2; giữ timing gồm export và order gắn worker. Tiết kiệm thời gian không đáp ứng quality gate.

Ref `gianghuongtruong/sc203-v30-h3-resemble-aggregate-r1`, result SHA `89d754b43d09f7decb97b80fcfa28b06bcc1e3ad852a62585bbd9b1986bb5829`;5 output hashes/10000 FAD draw IDs/đủ16 nguồn/missing=[] đã kiểm. [Bảng đầy đủ](results/H3-RESEMBLE_AGGREGATE.md), [proof](../../outputs/v30/provenance/v30-h3-resemble-aggregate-r1_verified.json), [readback](../../outputs/v31/provenance/h3_resemble_full_readback_20261119T191610Z.json). Giữ speech→music shift, context low-level khác defaults, TRAIN tái dùng/CI pointwise/FAD16 bias/no listening. Không thay config hoặc chọn endpoint theo PQ point estimate dương.

## AudioSR đủ16 nguồn — 2026-11-19T19:04:35.940586+00:00

Verdict **NULL** cho S_on−S_off, raw primary và aligned sensitivity. Không endpoint tail PQ/ViSQOL nào đạt superiority; tail ViSQOL có CI hoàn toàn âm. Cả năm whole NI gates PASS, nhưng NI không có nghĩa quality bằng nhau hoặc tốt hơn. Đây là kết quả âm cho giả thuyết cải thiện chất lượng ở cấu hình AudioSR đã khóa.

| Vùng / metric | Raw mean [CI95] | Aligned mean [CI95] |
|---|---|---|
| tail / pq | -0.024562091 [-0.073108828; +0.004172044] | -0.025169849 [-0.073444982; +0.003397503] |
| tail / visqol | -0.033969703 [-0.050476961; -0.018129849] | -0.033953470 [-0.050468760; -0.018106444] |
| whole / pq | -0.008148581 [-0.024249420; +0.001728160] | -0.008490980 [-0.024403444; +0.001149100] |
| whole / visqol | -0.006634981 [-0.010071045; -0.003180514] | -0.006634005 [-0.010074139; -0.003186241] |
| whole / mel_ssim | -0.001600854 [-0.002818720; -0.000657209] | -0.001600228 [-0.002817324; -0.000654970] |
| whole / kl | +0.000059395 [-0.000002202; +0.000119288] | +0.000059005 [-0.000002262; +0.000118741] |
| whole / FAD | +0.002238534 [-0.001309282; +0.007290652] | -0.000295843 [-0.005948978; +0.005490131] |

Mean runtime S_off 64.887553468 → S_on 44.682865945 s/source; paired Δ -20.204687523 [-29.746861938; -10.557538510] s/source. Mean của thay đổi tương đối theo từng source -0.295035680 [-0.384115150; -0.171271613] (đơn vị tỷ lệ, không ratio của hai mean). Worker ghi hardware_valid=true và speedup_confirmed=true; calls3→2, hai worker T4/FP32. Timing gồm native inference/stitch/export, setup riêng. Order gắn với worker như giới hạn bên dưới; đây không phải quality gain hoặc benchmark mọi phần cứng.

Result SHA `6747dcca489ac0c5ccc32fed2803ca7cab984de7c5da7226309b48fd161cb292`, ref `mnhcutephoomaique/sc203-v30-h3-audiosr-aggregate-r1`; đủ16 nguồn,5 output hashes,10000 FAD draw IDs raw/aligned và missing=[] đã kiểm. [Bảng đầy đủ](results/H3-AUDIOSR_AGGREGATE.md), [proof](../../outputs/v30/provenance/v30-h3-audiosr-aggregate-r1_verified.json), [readback](../../outputs/v31/provenance/h3_audiosr_full_readback_20261119T190435Z.json). Mac chỉ kiểm metadata/hash và render số có sẵn, không tính lại metric/CI/verdict. TRAIN tái dùng, CI pointwise/FAD16 bias và no-listening giữ nguyên. Resemble đã full16 NULL; summary H3 đã verified; không đổi model, gate, endpoint hoặc chạy thêm để cứu quality claim.

## Đối chứng Apollo đủ16 nguồn — 2026-11-19T18:35:56.705769+00:00

Aggregate `khanhvyk/sc203-v30-h3-apollo-aggregate-r1` có result SHA `943ac9ebddba7dfb499cfc5b52232d70994ebfc7d224c584ef0c345d482f5c32`; proof và toàn bộ5 output hashes đã kiểm, không missing records. [Bảng đầy đủ](results/H3-APOLLO_AGGREGATE.md), [proof](../../outputs/v30/provenance/v30-h3-apollo-aggregate-r1_verified.json), [exact-ref readback](../../outputs/v31/provenance/h3_apollo_full_readback_20261119T183520Z.json). Bootstrap10000/seed20261119 giữ nguyên worker, không tính lại tại Mac.

Worker ghi tail PQ/ViSQOL và mọi scalar contrast head/tail/whole raw/aligned bằng0, CI[0;0]; cohort FAD delta và runtime delta cũng0. Đây là hệ quả của **cùng một waveform và timing record được alias**, không hai lần inference độc lập, không phép thử equivalence hoặc bằng chứng không có nhiễu. Native chunk option đã có cùng starts0/13s cho cả hai plans. Năm whole NI flags trong worker không biến identity thành quality replication; `speedup_confirmed=false` giữ nguyên.

Mean runtime4.192669470562521s/source, CI[3.9553972541328375;4.53723751113436], mô tả một execution có export; hai arm trong bảng là cùng record. Hai worker dùng T4/FP32. Control này chỉ kiểm đúng policy adapter của Apollo ở28s/15s/2s, không chứng minh estimator có type-I error đã hiệu chuẩn hoặc mọi chunk implementation an toàn. AudioSR đã có full16 NULL; Resemble đã full16 NULL và full H3 summary đã verified theo rule khóa trước.

Apollo result SHA `bd9717ca8e4fd0df5fab5a8549abaddf3c0f84f0a9c16a9d6f2b4fa308a4797c`, submission commit `7c2c55137d4cabf45d642051f9ca63d717e21071`. [Proof](../../outputs/v30/provenance/v30-h3-apollo-infer-r1_verified.json) kiểm source IDs, pins, plans, native output frames và alias; chưa thay cho đủ ba aggregate. Không tạo noise bootstrap hoặc fake replicate cho structural control.

Cohort là16 TRAIN tái dùng,8vocal/8no-vocal, prefix28s/common1234800; không fresh confirmation hoặc test60. Hai positive giữ native preprocessing/stitch và chỉ đổi start list. Scoring decision raw/aligned, primary tail18–28s; whole năm NI gates; paired source-bootstrap10000/seed20261119. Chỉ đọc các CI/verdict sau đủ16 nguồn và mọi required outputs; không numerical execution tại Mac.

Bảng aggregate đầy đủ đã trình bày từng model: tail PQ/ViSQOL raw và aligned, cả năm whole NI, runtime paired CI/hardware scope, missingness và call counts. H3 summary chỉ dùng ba aggregate đã verified, giữ `REPLICATED_PAIRED_BENEFIT`, `POLICY_CLASS_OBSERVED_QUALITY_MIXED` hoặc `INCOMPLETE_GENERALITY` đúng prereg. Không xếp hạng absolute quality giữa ba model.

Giới hạn cố định: hai configured implementations không đo prevalence toàn hệ sinh thái; Resemble speech→music và context không mặc định; Apollo chỉ kiểm option chunk; TRAIN đã xem, CI pointwise/FAD16 bias; metric không thay người nghe. AudioSR study cũ vẫn parked theo14GiB; actual-device gate của H3 không biến fit thành cheap hoặc thay kết quả cũ. Không mở MethodB/F8 hoặc gọi hồ sơ ready từ tiến độ này.

AudioSR result SHA `dc14c2a8e49f447cdfc2d9f99db310b973067c07610104d85a6e270ccd160320`, verified17:06:18UTC ngày19/11. [Proof](../../outputs/v30/provenance/v30-h3-audiosr-infer-r1_verified.json), [bốn score packages](../../outputs/v30/provenance/h3_audiosr_score_packages_verified.json). D11-C1 đóng với exclusions không thay model/pin/config.

Resemble result SHA `53564438a5b0a2d7724e299c0cb7f9d28616882e0fb00fd4e951679e4e019a73`; [inference proof](../../outputs/v30/provenance/v30-h3-resemble-infer-r1_verified.json) và [bốn score packages](../../outputs/v30/provenance/h3_resemble_score_packages_verified.json). Mỗi package đã kiểm 12 input hashes, 21 source hashes và thứ tự đủ16 nguồn không trùng. Apollo p1 là score proof đầu tiên (39 output hashes), không là verdict mô hình; chỉ mở aggregate khi đủ bốn proof/model. [Snapshot trước proof Apollo p1](../../outputs/v31/provenance/progress_20261119T172124Z.json), [proof Apollo p1](../../outputs/v30/provenance/v30-h3-apollo-score-p1-r1_verified.json), [audit exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T171914Z.json).

Timing scope đã kiểm từ metadata cả ba inference: hai worker dùng hai T4, mỗi worker xử lý tám nguồn rời nhau. Với hai positive, worker0 luôn S_off→S_on, worker1 luôn S_on→S_off, theo parity của cohort index; mỗi source pair ở cùng worker/GPU. Đây là counterbalance giữa nguồn nhưng thứ tự không được randomize trong worker, nên order và worker identity không tách riêng. CI runtime chỉ mô tả các cặp trong setup đã khóa, gồm export; không trừ warmup/I/O hoặc nhận bất biến phần cứng. Seed42 cố định; source bootstrap không ước lượng variation qua seed/model. [Readback metadata và source](../../outputs/v31/provenance/h3_runtime_design_readback.json). Không thay execution, estimator hoặc gate.

Tiến độ 2026-11-19T17:35:14.129586+00:00: Apollo đủ bốn score proofs, mỗi proof39output hashes; aggregate package b8118bb44c đã admit, exact ref RUNNING. Chưa đủ ba aggregate để kết luận H3. [Snapshot](../../outputs/v31/provenance/progress_20261119T173550Z.json), [audit 34 exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T173319Z.json), [GitHub/PR4 readback](../../outputs/v31/provenance/pr4_body_readback_1734.json).

Tiến độ 2026-11-19T17:57:15.242512+00:00: AudioSR đủ4/4score proofs, mỗi proof39output hashes; aggregate16nguồn đãcommit91bc56864b và exact refRUNNING. [Snapshot](../../outputs/v31/provenance/progress_20261119T175715Z.json), [AudioSR exact ref](../../outputs/v31/provenance/admission_audiosr_20261119T175715Z.json), [GitHub/PR4 readback](../../outputs/v31/provenance/pr4_body_readback_1754.json).

Cập nhật2026-11-19T18:07:07.703294+00:00: Resemble đủ4/4score proofs; aggregate package3f77548292 đãpush, trạng tháiRUNNING. Không rerun inference hoặc score. [Snapshot](../../outputs/v31/provenance/progress_20261119T180707Z.json).
