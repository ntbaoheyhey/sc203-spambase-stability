# H3 — generality trên ba implementation đã khóa

Trạng thái ngày19/11/2026: **chưa có verdict quality hoặc verdict H3 tổng**. Cả ba inference và 12/12 score proofs đã verified. Apollo aggregate đủ16 nguồn đã COMPLETE/verified: **NULL_STRUCTURAL_IDENTICAL_PLAN**. AudioSR và Resemble aggregates còn RUNNING; H3 tổng chưa có verdict. Không đọc subset để chọn model, độ dài hoặc endpoint. [Prereg](prereg/H3.md) và [pins](../../outputs/v30/provenance/h3_source_pins.json) khóa trước outcome.

| Model / vai trò | Source commit | Geometry cấu hình | Bằng chứng hiện tại |
|---|---|---|---|
| AudioSR basic / positive | `d312fbab9f0e94087d9f2802d03cf184353cc805` | 28s input;15s chunk/2s overlap; starts0/13/26→0/13s | Inference16/16,24metadata hashes verified; 4/4score proofs verified, aggregate RUNNING; chưa paired verdict |
| Resemble Enhance / positive | `8e978149bfe8abab3eb77d965d579a111afdb0ff` | Cùng geometry; low-level API khác wrapper mặc định | Inference16/16,24metadata hashes verified; 4/4scores verified; aggregateRUNNING; chưa paired quality verdict |
| Apollo / negative control | `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6` | Hai plans đều0/13s | Full aggregate16 COMPLETE/verified; NULL_STRUCTURAL_IDENTICAL_PLAN; S_on alias waveform/record S_off |

## Đối chứng Apollo đủ16 nguồn — 2026-11-19T18:35:56.705769+00:00

Aggregate `khanhvyk/sc203-v30-h3-apollo-aggregate-r1` có result SHA `943ac9ebddba7dfb499cfc5b52232d70994ebfc7d224c584ef0c345d482f5c32`; proof và toàn bộ5 output hashes đã kiểm, không missing records. [Bảng đầy đủ](results/H3-APOLLO_AGGREGATE.md), [proof](../../outputs/v30/provenance/v30-h3-apollo-aggregate-r1_verified.json), [exact-ref readback](../../outputs/v31/provenance/h3_apollo_full_readback_20261119T183520Z.json). Bootstrap10000/seed20261119 giữ nguyên worker, không tính lại tại Mac.

Worker ghi tail PQ/ViSQOL và mọi scalar contrast head/tail/whole raw/aligned bằng0, CI[0;0]; cohort FAD delta và runtime delta cũng0. Đây là hệ quả của **cùng một waveform và timing record được alias**, không hai lần inference độc lập, không phép thử equivalence hoặc bằng chứng không có nhiễu. Native chunk option đã có cùng starts0/13s cho cả hai plans. Năm whole NI flags trong worker không biến identity thành quality replication; `speedup_confirmed=false` giữ nguyên.

Mean runtime4.192669470562521s/source, CI[3.9553972541328375;4.53723751113436], mô tả một execution có export; hai arm trong bảng là cùng record. Hai worker dùng T4/FP32. Control này chỉ kiểm đúng policy adapter của Apollo ở28s/15s/2s, không chứng minh estimator có type-I error đã hiệu chuẩn hoặc mọi chunk implementation an toàn. Hai positive model và full H3 summary vẫn cần hoàn tất trước claim generality.

Apollo result SHA `bd9717ca8e4fd0df5fab5a8549abaddf3c0f84f0a9c16a9d6f2b4fa308a4797c`, submission commit `7c2c55137d4cabf45d642051f9ca63d717e21071`. [Proof](../../outputs/v30/provenance/v30-h3-apollo-infer-r1_verified.json) kiểm source IDs, pins, plans, native output frames và alias; chưa thay cho đủ ba aggregate. Không tạo noise bootstrap hoặc fake replicate cho structural control.

Cohort là16 TRAIN tái dùng,8vocal/8no-vocal, prefix28s/common1234800; không fresh confirmation hoặc test60. Hai positive giữ native preprocessing/stitch và chỉ đổi start list. Scoring decision raw/aligned, primary tail18–28s; whole năm NI gates; paired source-bootstrap10000/seed20261119. Chỉ đọc các CI/verdict sau đủ16 nguồn và mọi required outputs; không numerical execution tại Mac.

Bảng cuối cần trình bày từng model: tail PQ/ViSQOL raw và aligned, cả năm whole NI, runtime paired CI/hardware scope, missingness và call counts. H3 summary chỉ dùng ba aggregate đã verified, giữ `REPLICATED_PAIRED_BENEFIT`, `POLICY_CLASS_OBSERVED_QUALITY_MIXED` hoặc `INCOMPLETE_GENERALITY` đúng prereg. Không xếp hạng absolute quality giữa ba model.

Giới hạn cố định: hai configured implementations không đo prevalence toàn hệ sinh thái; Resemble speech→music và context không mặc định; Apollo chỉ kiểm option chunk; TRAIN đã xem, CI pointwise/FAD16 bias; metric không thay người nghe. AudioSR study cũ vẫn parked theo14GiB; actual-device gate của H3 không biến fit thành cheap hoặc thay kết quả cũ. Không mở MethodB/F8 hoặc gọi hồ sơ ready từ tiến độ này.

AudioSR result SHA `dc14c2a8e49f447cdfc2d9f99db310b973067c07610104d85a6e270ccd160320`, verified17:06:18UTC ngày19/11. [Proof](../../outputs/v30/provenance/v30-h3-audiosr-infer-r1_verified.json), [bốn score packages](../../outputs/v30/provenance/h3_audiosr_score_packages_verified.json). D11-C1 đóng với exclusions không thay model/pin/config.

Resemble result SHA `53564438a5b0a2d7724e299c0cb7f9d28616882e0fb00fd4e951679e4e019a73`; [inference proof](../../outputs/v30/provenance/v30-h3-resemble-infer-r1_verified.json) và [bốn score packages](../../outputs/v30/provenance/h3_resemble_score_packages_verified.json). Mỗi package đã kiểm 12 input hashes, 21 source hashes và thứ tự đủ16 nguồn không trùng. Apollo p1 là score proof đầu tiên (39 output hashes), không là verdict mô hình; chỉ mở aggregate khi đủ bốn proof/model. [Snapshot trước proof Apollo p1](../../outputs/v31/provenance/progress_20261119T172124Z.json), [proof Apollo p1](../../outputs/v30/provenance/v30-h3-apollo-score-p1-r1_verified.json), [audit exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T171914Z.json).

Timing scope đã kiểm từ metadata cả ba inference: hai worker dùng hai T4, mỗi worker xử lý tám nguồn rời nhau. Với hai positive, worker0 luôn S_off→S_on, worker1 luôn S_on→S_off, theo parity của cohort index; mỗi source pair ở cùng worker/GPU. Đây là counterbalance giữa nguồn nhưng thứ tự không được randomize trong worker, nên order và worker identity không tách riêng. CI runtime chỉ mô tả các cặp trong setup đã khóa, gồm export; không trừ warmup/I/O hoặc nhận bất biến phần cứng. Seed42 cố định; source bootstrap không ước lượng variation qua seed/model. [Readback metadata và source](../../outputs/v31/provenance/h3_runtime_design_readback.json). Không thay execution, estimator hoặc gate.

Tiến độ 2026-11-19T17:35:14.129586+00:00: Apollo đủ bốn score proofs, mỗi proof39output hashes; aggregate package b8118bb44c đã admit, exact ref RUNNING. Chưa đủ ba aggregate để kết luận H3. [Snapshot](../../outputs/v31/provenance/progress_20261119T173550Z.json), [audit 34 exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T173319Z.json), [GitHub/PR4 readback](../../outputs/v31/provenance/pr4_body_readback_1734.json).

Tiến độ 2026-11-19T17:57:15.242512+00:00: AudioSR đủ4/4score proofs, mỗi proof39output hashes; aggregate16nguồn đãcommit91bc56864b và exact refRUNNING. [Snapshot](../../outputs/v31/provenance/progress_20261119T175715Z.json), [AudioSR exact ref](../../outputs/v31/provenance/admission_audiosr_20261119T175715Z.json), [GitHub/PR4 readback](../../outputs/v31/provenance/pr4_body_readback_1754.json).

Cập nhật2026-11-19T18:07:07.703294+00:00: Resemble đủ4/4score proofs; aggregate package3f77548292 đãpush, trạng tháiRUNNING. Không rerun inference hoặc score. [Snapshot](../../outputs/v31/provenance/progress_20261119T180707Z.json).
