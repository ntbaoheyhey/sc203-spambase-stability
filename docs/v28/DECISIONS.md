# Quyết định v28

## 2026-11-18T02:59:39.677062+00:00 — reviewer ruling v28b, mở gate kỹ thuật trước decision-scale outcome
Claude nhận lỗi diễn đạt “các giá trị tail/whole phải trùng pilot” trong v28a: ý reviewer là tương xứng số học, không phải bitwise; đây không phải lỗi của Codex. Giữ nguyên r4 exact FAIL lịch sử. Theo REQUEST_v28b, chấp nhận PASS_NUMERICAL bằng receipt `outputs/v28/provenance/decision_parity_v28b_ruling.json`, pin hai output SHA256 r4, request và source binding. Đọc max có sẵn trong result.json, không tính lại sai khác, không comparator/parity job mới. Scalar atol=1e-5, CLAP component atol=1e-6, rtol=0; IDs/counts/support/flags/order/NaN exact. PQ max 4.76837158203125e-07 là 1 ULP float32 tại khoảng 7.87; CLAP max 4.044255435750599e-08 được mô tả bằng atol riêng. Không khái quát “1 ULP” cho mọi embedding.
Ruling được ghi trước khi submit hoặc đọc bất kỳ scale score nào dùng profile decision. Preparer chỉ đổi acceptance, giữ source maps/worker/cohort/gates/estimator/bootstrap10000/seed20261117. Prereg có Mel-SSIM margin0.005; không lặp khẳng định margin nhỏ nhất0.05 trong prompt, nhưng lưu prompt nguyên văn.
Thứ tự release: 10 K1+ scale, 12 K5 scale, K2 p2/p3, đúng một remedy mount K3 từ COMPLETE. Giữ các scorer đã submit/COMPLETE; shared head/tail/whole raw/aligned; FAD same-owner; không transport. Registry sẽ thêm provenance profile mà không đổi incoming CSV hoặc scientific worker. A nhận hai crawl mới AGR34/35; K7 vẫn khóa tới K1+ scale verdict.

## 2026-11-17T17:14Z — v28a: khóa profile decision trước scale outcome
Đã đọc bản sửa nguyên văn `docs/v28/REQUEST_v28a.md`. Chưa mở số chất lượng scale trong phiên này. Giữ nguyên cohort, gate, estimator, bootstrap và alignment toàn bộ arms. Profile decision chỉ tính head/tail/whole raw/aligned và CLAP; riêng K3 giữ last3 trên full support vì đó là primary đã prereg. Bỏ cửa sổ vị trí, first10 và phase profile; giữ chẩn đoán E3/E5 K2 đã khóa. Chỉ thêm một fixture: một nguồn K1+ pilot đã chấm, so tail/whole với bytes lịch sử trên Kaggle. Các job đã submit giữ nguyên; 16 manifest PREPARED có explicit hold ở cả dispatcher và submit helper đến parity PASS và package mới được commit. Không mở thêm K7 trước long-proxy và verdict scale. Ưu tiên FAD CI cùng owner, không mặc định chạy transport.

Đã tái hiện lỗi collector: fixture K7 đã COMPLETE nhưng result không có wall_s, collector truy cập trực tiếp gây KeyError. Remedy1 chỉ chấp nhận runtime thiếu và ghi unknown, không bịa 0 CPU-h, không đổi science hoặc rerun fixture. Lịch v28 hiện hữu đã thêm REQUEST_v28a vào prompt; không tạo lịch trùng. Bằng chứng trạng thái: `outputs/v28/provenance/v28a_resume_refs.json`.

## Reconcile phiên đầu
- Đã kiểm HEAD mới hơn mốc prompt; giữ toàn bộ kết quả đã DONE và C1–C9 đã viết. Không chạy lại Phase A hoặc fixtures cũ.
- Bật lại automation hiện có theo lệnh resume; không thay target chat hoặc chu kỳ.
- AGR-14/15 đã tồn tại từ v27, vì vậy request mới dùng AGR-16 trở đi để tránh trùng ID. D1/D2/D3 là nhiệm vụ mặc định, không giao lại breadth crawl. Chỉ yêu cầu một vòng sửa thiếu nguồn và giao mới V-L3.
- K1+ stage đang thuộc owner có private clean mounts. Giữ owner và exact refs đã PREPARED, không migrate hoặc đổi sharing để lấp slot.
- A chỉ cung cấp breadth; câu code/metric/novelty quyết định hướng phải tự kiểm. Không công nhận SELF_CHECK thay bằng chứng.

## K1+ staging vượt nút nghẽn CPU bằng GPU session
Đã kiểm dispatcher: owner aajayagh đủ5 CPU active trong khi cả3 stage scale còn PREPARED. Giữ exact refs và private owner mounts; chỉ đổi enable_gpu cho stage chưa submit, worker/cohort/science bytes không đổi. Stage không gọi model/metric nhưng sẽ chiếm GPU session và quota thật; dùng tối đa2 session/account, job.py kiểm quota/capacity/ref trước mỗi launch. Receipt `outputs/v28/provenance/k1plus_stage_route.json`. Không migrate owner, không đổi sharing, không resubmit job active.

## V0: giữ separator đã ghim, kiểm tuyến rẻ trước
Đã đọc tuyên bố tác giả Demucs cho scientific use của weights; MIT chỉ dùng để mô tả licence code. V0 giữ checkpoint T6 đã ghim, không thử nhiều separator. Đã kiểm prior art Restore, Separate, Restore (2610.08284v1); vì thế separate/process không tự là novelty. Chưa có nguồn đã đọc chứng minh Oobleck trên mixture là nguyên nhân robotic; đây là giả thuyết V0 với controls đã khóa.
Stage V0 chỉ tải 8 diagnostic sources; pilot16 và scale48 được khóa metadata nhưng chưa inference. Owner lquangnhtt có private clean mounts; dùng CPU slot còn trống, không đổi sharing hoặc chuyển account. V0 chưa được xem là GO/WIN trước scoring.

## Queue V0 cùng dispatcher
Chỉ thêm prefix v28-v0 vào dispatcher CPU hiện có. Không thay giới hạn5 CPU/account, commit gate hoặc exact-ref guard. K GPU do Codex điều phối như trước. Kích hoạt bản sửa bằng reload một lần ở cửa sổ giữa cycles đã quan sát, kiểm process cũ thoát và lock được giải phóng trước khi khởi chạy qua caffeinate; không thêm watchdog. Receipt PID mới chỉ viết sau quan sát thực.

## Đưa scorer CPU vào GPU session còn trống
Đã kiểm metric_runtime trong bundle: PQ và CLAP dùng CPU FP32 tường minh; long-proxy chỉ dùng NumPy/SciPy. Đổi admission enable_gpu cho ba package PREPARED chưa từng submit, giữ exact ref, run.py, source_hashes, cohort, evaluator và private mounts. Đây là cách đã dùng cho stage v28; không migrate owner hoặc đổi sharing. Quota GPU session vẫn bị tính dù worker dùng CPU; đọc quota thật trước từng submit. Receipt `outputs/v28/provenance/score_session_route.json`.
CPU dispatcher bỏ qua ba package enable_gpu; Codex phải poll/collect thủ công, tối đa hai GPU sessions và năm CPU sessions mỗi account. Không tự resubmit nếu ref đã tồn tại. Khả năng lấy thêm slot được kiểm khi launch; không đổi code khoa học để sử dụng GPU.

## K7: chuẩn bị queue trước khi gate mở
Rà factory thấy allocator/staging/inference K7 đã có gate pilot và long-proxy, nhưng CPU dispatcher chưa nhận prefix v26-k7. Thêm prefix/rank cho package đã commit; không mở cohort hoặc launch K7 trước prerequisite. Helper reload lấy PID từ process thật và nay yêu cầu receipt mới, tránh ghi đè bằng chứng lần V0. Hai file chỉ AST-check trên Mac; chưa reload phiên bản mới trước commit.

Đã nạp code ở commit cabd81c32d; receipt `outputs/v28/provenance/dispatcher_k7_queue.json` xác nhận một dispatcher, chuyển trong idle window và không hủy job Kaggle.

## K7b: giữ controls trên cùng lưới trước dữ liệu
K7.md yêu cầu latent-overlap arm nhưng chưa có implementation. L_grid/W_grid dùng chung frame-aligned starts, initial consensus, zero reference và decoder/stitch; chỉ fusion sau mỗi Euler update khác nhau. Không gán chênh lệch với L10 cho riêng fusion. Addendum `docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md` khóa trước cohort/outcomes K7. Fixture mới chỉ synthetic trên Kaggle; không mở cohort hoặc inference trước K1+ pilot/long diagnostics. No-fusion GPU identity cả hai workers vẫn là gate riêng, chưa được thay bởi AST/CPU fixtures.

## Rà K7b sau resume
Đã kiểm adapter10/10 PASS trên Kaggle, cùng hashes của ba outputs. Sáu decision fixtures mới giữ confirmation8 độc lập với first8, thiếu/nonfinite primary không mở scale; package chưa chạy, chờ dispatcher sau commit. Source inference/scorer/aggregate đã đọc và AST-check, không execute model/metric trên Mac. GPU no-fusion identity vẫn bắt buộc; chưa khóa K7 hoặc tạo inference package trước long-proxy. Receipt `outputs/v28/provenance/k7_latent_review.json`.

## 17/11 16:49Z — Khôi phục K3 và ưu tiên verdict
Đã kiểm fixture workspace3/3, ba hashes output và bốn package r2. Commit trước khi dispatcher nhận; part0 tái dùng common đã COMPLETE, chỉ đo full còn thiếu. Đổi thứ tự queue: aggregate và scorer pilot K2/K3/K5 trước scale; không hủy, di chuyển hoặc submit lại exact ref đang hoạt động. Auto-wake v28 đã thuộc chat hiện tại, ACTIVE mỗi15 phút; không tạo bản trùng.

## 17/11 — Truyền whole embedding chính xác
Đã kiểm metadata pilot: các giá trị không round-trip float32; ngay cả nén float64 toàn cohort dự kiến vượt giới hạn source 1MB. Chọn hai shard raw/aligned private cho từng owner để FAD vẫn tính paired cả hai alignment trong cùng draw. Không thay estimator/bootstrap/CI hoặc nội dung scorer. Fixture mới chỉ kiểm transport và hai entrypoint trên Kaggle; chưa chạy lúc ghi. Xem `docs/v26/prereg/EMBEDDING_TRANSPORT.md`.

Đã kiểm tiếp: fixture Kaggle `sirvesta128/sc203-v26-k1plus-embedding-tests-r1` COMPLETE,6/6 PASS; ba output hashes PASS. Receipt `outputs/v28/provenance/embedding_transport_tests_verified.json`. Đây là kiểm transport, không FAD science; chưa tạo shard transport thật do scale scores còn thiếu.

## 17/11 — K7 dùng transport đã kiểm
K7 cũng có payload whole56 float64 vượt rủi ro source1MB. Đổi loader sang hai shard cùng owner; giữ nguyên k7_scale_contract/heldout_scale_contract. Fixture bổ sung chỉ một entrypoint, không chạy lại13 numerical fixtures đã DONE. W4 full đã được dispatcher submit private một lần trên tietietie.

## v28a — source binding và FAD cùng owner
Rà byte đã thấy pilot cũ thiếu nhãn metadata support_id, trong khi các package scale đã có nhãn common/full. Thân tính metric từng vùng giống hệt sau chuẩn hóa duy nhất nhãn common; bằng chứng và ba hash worker ở `outputs/v28/provenance/v28a_profile_source_bindings.json`. Giữ kiểm exact toàn bộ source map cho từng phiên bản, không bỏ assertion hash chung. Fixture một nguồn đang chạy có comparator quá chặt ở nhãn này; nếu ERROR sau scoring, remedy1 chỉ kiểm lại chính output đã chấm trên Kaggle, không chạy lại audio/model và không thêm fixture/source. Mọi giá trị metric/embedding/support số vẫn phải trùng tuyệt đối.

Đã chuẩn bị đường aggregate K1+ trên aajayagh, mount trực tiếp các score parts; FAD dùng nguyên scale_contract/pinned_fad, 10.000 paired draws/seed cũ và hàm merge/gate cũ. Không submit khi thiếu part/parity, không tạo transport. Khả thi runtime chỉ được xác nhận sau job thật; giữ output block để có evidence nếu vượt platform timeout.

## 2026-11-17T17:33:32.727376+00:00 — parity r1 terminal, remedy dùng lại score
Đã mở log r1: scorer hoàn tất một nguồn1430325, sau đó comparator dừng ở rows/C/raw/whole. Toàn bộ output đã kiểm SHA; danh sách field xác nhận pilot lịch sử thiếu support_id. Chưa kết luận số liệu parity PASS. Gói r2 dùng lại chính output r1 trên Kaggle, chỉ chuẩn hóa nhãn common đã mô tả; không inference/model/metric lại, không tăng nguồn hoặc nới dung sai số. Receipt `outputs/v28/provenance/decision_parity_r1_diagnosis.json`. Đây là remedy1 của cùng fixture, không mở fixture mới.

## 2026-11-17T17:37:19.941245+00:00 — Kaggle từ chối mount kernel ERROR
Manifest r2 có SUBMISSION_REJECTED, invalid_kernels chỉ ref r1; không có run parity thứ hai. Remedy tiếp theo dùng bản JSON đã thu/hash của chính nguồn1430325 trong source bundle hiện hữu trên cùng aajayagh, đối chiếu result/files SHA trên Kaggle trước so exact. Không dataset mới, không thay sharing, không chạy lại audio/model/metric và không dùng helper embedding transport/FAD. R3 vẫn cùng fixture một nguồn; gate của16 package còn khóa tới PASS thật. Giữ nguyên r1/r2 và bằng chứng lỗi.

## 2026-11-17T17:46:32.199474+00:00 — exact parity chưa đạt, audit cuối cùng cùng dữ liệu
Đã đọc r3 log: FAIL tại rows/S_on/raw/whole. Hai hàng gốc cho PQ lịch sử7.865871429443359 và decision7.865871906280518; các giá trị khác trong hàng đã mở trùng nhau. Đây chưa chứng minh chỉ roundoff trên toàn fixture. Giữ tolerance0 và16 holds; không đổi metric, số hoặc gate để lấy PASS. R4 chỉ xuất đầy đủ sai khác từ cùng17 file đã hash, không rerun model/metric và không tự mở profile. Đây là execution thứ3 của cùng fixture; r2 bị platform từ chối trước run, đã ghi riêng. Sau audit này park exact-parity failure nếu còn; tiếp K6/K5/V0, không thêm remedy vòng lặp.

## 2026-11-17T17:54:05.096215+00:00 — audit parity cuối đã thu: không mở profile
Đã kiểm hai output hashes của `aajayagh/sc203-v26-k1plus-decision-parity-r4`; result COMPLETE_DECISION_PROFILE_PARITY_AUDIT, all_pass=false, tolerance=0. Audit ghi 15.364 sai khác: bốn PQ (max |Δ| 4,76837158203125e−07) và 15.360 embedding components (max |Δ| 4,044255435750599e−08). Các giá trị lấy nguyên từ result, không tính lại trên Mac. Giữ decision_profile_release_allowed=false và 16 holds; không nới tolerance hoặc chạy remedy tiếp. Roundoff chỉ là giả định, chưa chứng minh. K6 oracle/V0 là nhánh độc lập; K5 đã thu, viết theo thứ tự K6 trước. Bằng chứng: `outputs/v28/provenance/decision_parity_r4_verified.json`.

## 2026-11-17T18:14:36.596999+00:00 — đóng V0 theo gate đã khóa
Đã kiểm cả 8 output hashes và đủ diagnostic8/primary. KILL_V0_TESTED_ROUTE vì degraded pseudo-vocal PQ point −0,231125 vượt −0,05; CI cắt0 không đổi screen định trước. Giữ candidate, controls, scope và estimator; không mở V1. Paper ưu tiên K tạm thời, V0 là kết quả âm. Bằng chứng `outputs/v28/provenance/v0_aggregate_verified.json` và `docs/v28/V_TRACK.md`.

## 2026-11-17T18:16:20.841171+00:00 — K6 KILL trước, rồi K5 SCALE_TO_64
Đã kiểm 31 hashes mỗi aggregate. K6 cả hai guidance thiếu oracle headroom confirm8: giữ KILL, không triển khai input/self-ref hoặc đổi guidance. K5 first8 chọn R10, confirm8 ViSQOL point dương rất nhỏ/PQ âm; giữ SCALE_TO_64 theo gate đã khóa, không tự thay bằng KILL hoặc gọi WIN. Stage/inference K5 có thể chuẩn bị riêng; scorer không được lách profile hold hoặc source binding. Verdicts `K6_PILOT_VERDICT.md`, `K5_PILOT_VERDICT.md`. Paper tạm ưu tiên K; chưa đủ scale/generality cho mục tiêu venue.

## 2026-11-17T18:19:51.181672+00:00 — bỏ default receipt r2 đã bị reject
Ba preparer profile từng mặc định parity-r2 dù ref này SUBMISSION_REJECTED. Nay bắt buộc caller chỉ định parity receipt rõ; các assert COMPLETE/PASS/tolerance0/hash còn nguyên. Đây là kiểm đối số và AST trên Mac, không fixture mới, không metric run hoặc remedy parity thứ tư. Không tự chọn r4 FAIL, không mở16 holds và không sửa source-map của pilot/scale.

## 2026-11-17T18:21:11.293607+00:00 — K5 scale chỉ đúng arms đã chọn
Stage p0 COMPLETE và hai output hashes PASS; package inference p0 dùng U10/R10,16 nguồn mới cùng owner lquangnhtt và nguyên core/adapter pilot. Stage p1/p2 do dispatcher đang chạy, không trùng refs. Inference không giải phóng profile hoặc aggregate FAD transport. Commit package trước GPU; job.py đọc quota thật/cap/exact-ref từng lần.

## 2026-11-17T18:37:46.712743+00:00 — chuẩn bị aggregate K5 cùng owner
Đã kiểm bốn scorer K5 pilot cùng source map/common support; model/core/adapter trong pilot và ba package scale giữ nguyên. Route mới mount trực tiếp score parts trên lquangnhtt và gọi nguyên heldout_scalar_worker, heldout_fad_shard, heldout_finish_worker. Giữ confirmation56 ngoài selection8, all64 chỉ mô tả, profile head/tail/whole, raw/aligned, estimator, seed và gate. Chỉ AST/hash/source review trên Mac; không numerical test hoặc fixture mới. Chưa tạo package aggregate hay submit: phải có parity PASS thật và đủ score64. Entry cũ đã chặn automatic embedding transport. Khả thi runtime chưa được chứng minh bằng job thật; không tự fallback hoặc thêm remedy parity. Chi tiết `K5_OWNER_AGGREGATE.md`; receipt `outputs/v28/provenance/k5_owner_aggregate_preparation.json`.

Registry v28b: `outputs/v28/SCORER_RUN_REGISTRY.csv` là registry dẫn xuất theo source/run, thêm cột `scorer_profile` và `source_id`, giữ nguyên mọi cột gốc/run_id và pin CSV nguồn. Incoming RUN_REGISTRY.csv và v25 schema/worker bất biến; dispatcher cập nhật registry dẫn xuất sau collection. Đây là provenance join, không gộp lại metric hoặc đổi estimator.

## 2026-11-18T03:14:36.301902+00:00 — K3 mount remedy duy nhất v28b
Đã kiểm stage/inference K3 exact refs COMPLETE. Không có output COMPLETE đã kiểm chứa common p0-r1; ERROR ref không mount được. Chọn recovery job chưa hoàn tất từ waveform COMPLETE: bỏ reuse_supports/common và ERROR dependency, giữ bytes common cũ nguyên trong Git/manifest, r2 tính common/full đồng bộ bằng decision profile. Không chọn giữa hai lần common sau dữ liệu; primary full/last3 giữ nguyên. Không transport hoặc fixture mới. Nếu mount remedy1 này lỗi thì park, không retry. Kế hoạch và giới hạn: `K3_MOUNT_REMEDY_v28b.md`; receipt `k3_mount_remedy_v28b.json`.

## 2026-11-18T03:35Z — K3: loại recompute common trước release
Bản nháp 03:14Z tính lại common chưa submit và bị bác bỏ: common support đã DONE dù outer job ERROR. Giữ nguyên bằng chứng, p0 chỉ tính full còn thiếu từ COMPLETE stage/inference; p1–3 chạy hai support chưa DONE. Không có holder COMPLETE cho common hash trong manifests đã kiểm; đóng gói nguyên byte vượt source package limit, nên không tạo transport mới. Aggregate pilot dùng full16 đúng primary; common pooled FAD/CI còn thiếu và phải báo rõ, không gọi K3 báo cáo hoàn tất hoặc đổi gate WIN. Chi tiết và giới hạn `K3_MOUNT_REMEDY_v28b.md`; quyết định này thay đoạn 03:14Z trước mọi kết quả K3 r2.

## 2026-11-18 — ưu tiên aggregate khi đủ cohort
K1+/K5 owner aggregate và K2/K3 pilot aggregate lấy slot CPU trống kế tiếp trước các scorer còn PREPARED. Không preempt/hủy job đang chạy và không thay cohort hay gate. Preparer vẫn đòi đủ source coverage; package chỉ vào queue sau commit. Đổi rank là admission scheduling, không là kết quả nghiên cứu.

## 2026-11-18T04:49:27.033145+00:00 — v29 đổi ưu tiên và duyệt subset định vị lỗi
Nguồn người dùng nguyên văn `docs/v29/REQUEST_v29.md`: mentor ưu tiên tách vocal lúc 11:39 VN; người dùng duyệt test subset lúc 11:42 VN ngày 18/11. Ghi scope ở `docs/v29/TEST_SUBSET_RULING.md` trước mọi chọn/compute mới: đề xuất panel192 vocal48/no-vocal12 chia sáu nhóm, SHA-rank seed20261118, kiểm khả thi rồi khóa ID/hash/commit trước separator. Không tune/chọn arm/separator/ngưỡng hoặc WIN trên subset. F8 vẫn trống, test ngoài subset không được chạm; lựa chọn chỉ TRAIN. V0 KILL giữ nguyên; v29 là localisation mới. K chạy nền với scientific gates cũ. AGR37/38 P0 đã giao, học/prereg trước code và dữ liệu.

## 2026-11-18T04:53:00.436652+00:00 — K5 dùng wheel dataset hiện có
Preparer dừng trước tạo package vì thiếu receipt wheels_lquangnhtt.json; đây là lỗi metadata, chưa có Kaggle attempt. Đã kiểm API dataset private hiện hữu, chính dependency của K5 pilot aggregate COMPLETE. Receipt dẫn pinned bootstrap spec/result hash; runtime vẫn assert archive byte/hash trên Kaggle. Không tạo dataset, transport, hoặc đổi worker/cohort/estimator/tolerance. Aggregate K5 đã PREPARED cùng owner cho confirmation56 từ score64.

## 2026-11-18T05:10:47.024128+00:00 — khóa cohort và prereg localisation trước outcome
Đã đọc L1–L4 độc lập và lưu LEARNING_v29 trước mã thí nghiệm. Metadata audit PASS192 nguồn/960 records; khóa test60 (48 vocal+12 no-vocal) và TRAIN24 (12+12, sáu nhóm) bằng SHA-rank, không score/audio trên Mac. Cohort/prereg phải commit trước separator. Scope S là EXACT FP32 SkipChunk single-chunk, không official-loop. PQ là no-reference; resum identity không bound stem error; đồng thuận separator không proof nhân quả. Prereg khóa TRAIN screens, empirical envelope, raw/aligned, missingness và source-bootstrap10000 seed20261118. V0 KILL/F8 trống/K gates bất biến.

Audit ban đầu gặp khác hash CSV vì W1 packager dùng read_text() đổi CRLF→LF. Đã kiểm cả raw SHA theo manifest và text nhúng đúng SHA runtime, không sửa CSV, cohort hoặc evidence cũ. Đây là serialization metadata, không numerical remedy. Authority cohort_metadata_audit.json lưu cả hai digests.

## 2026-11-18T05:15:44.258645+00:00 — stage TRAIN v29 và admission
Chuẩn bị stage24 TRAIN cùng owner lquangnhtt, mount clean stage COMPLETE; chỉ tải X đã khóa và public separator assets trên Kaggle, không load model hoặc test. Mel checkpoint ghim HF LFS SHA; release SCNet không có digest upstream nên hash stage phải được commit trước inference, không gọi đó là author checksum. CPU dispatcher nhận prefix v29 với phase=train_selection, authority đúng prereg và new_test_compute=false; chưa mở bất kỳ test job nào. v29 priority theo mentor, không preempt K; cap/exact-ref/commit guards giữ nguyên.

## 2026-11-18T05:23:06.204136+00:00 — kích hoạt staging TRAIN v29

Đã kiểm GitHub commit `696bbf1edb`, STOP W/root đều vắng và disk trên 50 GB. Review package `v29-train-stage-r1` chỉ lấy C/X của TRAIN24 đã khóa cùng owner lquangnhtt, kiểm lineage/hash và tải assets công khai có pin; không load model, tính metric hoặc mở test. Receipt `outputs/v29/provenance/train_stage_package_review.json`. SCNet chưa có author digest: hash trên Kaggle và commit digest quan sát trước inference; chưa gọi checkpoint tương thích khi chưa load.

Thêm guard v29 ở entry submit: chỉ train_selection, new_test_compute=false, authority đúng prereg và mọi input trùng bytes đã commit. Reload đúng một dispatcher tại cửa sổ idle sau commit để nhận priority v29; không hủy job hoặc thay automation. K1+/K5 aggregate đang RUNNING; K2 p3 COMPLETE cần kiểm collection. K3 giữ full-only p0, không recompute common.

## 2026-11-18T05:30:03.423385+00:00 — assets TRAIN đã thu, khóa adapter trước separator

Stage v29 COMPLETE, bốn output metadata hashes PASS và đủ TRAIN24. Đã lưu digest SCNet quan sát, không phải author checksum, tại `outputs/v29/provenance/separator_assets_observed.json`; commit receipt trước load checkpoint. `docs/v29/TRAIN_IMPLEMENTATION.md` khóa math flags, adapter chunking và phép đo screen theo prereg, chưa xem separator outcome. Các thresholds giữ nguyên. Runtime model dùng bootstrap cũ; pYIN/flatness 0.10.2 tương lai phải tách môi trường để không đổi evaluator chính. HTDemucs weights chỉ scientific use theo issue327, sửa mô tả licence chưa chính xác trong learning.

## 2026-11-18T05:32:23.843161+00:00 — sửa guard collection K3 theo contract NA đã có

Verifier collection mới gặp assertion ở p0-r2 full: 10 hàng aligned last3 có ViSQOL=None, status `NA_below_3s`, ví dụ support 132294 samples sau alignment. Mã scorer đã pin chỉ chạy ViSQOL khi frames≥132300. Đây là missingness hợp lệ theo contract, không phải hỏng output hoặc phép chấm cần chạy lại. Sửa verifier metadata hiện hữu để chỉ chấp nhận ViSQOL NA ở K3 last3 khi 0<frames<132300 và reason đúng; ghi các hàng NA vào receipt. Mọi metric khác, raw full last3 đủ 3 s, IDs/support/hash/evaluator guards giữ nguyên. Không sửa score, không pad, không chạy comparator/parity hoặc recompute common. Aggregate vẫn phải áp dụng gate prereg và báo missingness; collection PASS không là verdict khoa học. Quyết định này lập trước đọc outcome aggregate K3.

## 2026-11-18T05:36:08.628704+00:00 — HTDemucs r1 lỗi serialization metadata, remedy r2

Đã thu ERROR và giữ log/hash: `outputs/v29/provenance/train_htdemucs_r1_remedy.json`. Model load qua; `segment` là Fraction nên JSON environment lỗi trước vòng waveform, chưa có source/screen outcome. Sửa duy nhất cách ghi segment: exact rational string cộng seconds float, không đổi tham số inference. Giữ ref r1 và tạo r2 sau commit; bounded attempt 2/3. Mel r1 còn PREPARED được refresh binding của adapter, không hủy/resubmit job đã chạy. SCNet r1 giữ nguyên đang chạy.

## 2026-11-18T05:54:57.594550+00:00 — hai native TRAIN screens không qua gate

HTDemucs r2 và SCNet-small r1 đã COMPLETE đủ24 nguồn, mỗi job31 output hashes PASS. Cả hai chỉ FAIL native_resum: max d lần lượt 0.650959 và 0.637129, vượt ngưỡng0,30 đã khóa; các screen khác PASS. Mel-RoFormer r1 đang chạy. Không thể có ít nhất hai separator qua screen trong shortlist này, nên test60 giữ đóng; chưa có aggregate selection receipt hoặc localisation contrast. Không nới ngưỡng, đổi checkpoint hoặc ép mixture consistency sau outcome. Đây là kết quả khoa học theo gate đã prereg, không gate kỹ thuật để nới. Selection worker chỉ kiểm receipts cùng owner và chọn tất cả PASS, không chạy metric/model; AST-only trên Mac. Giữ test admission đóng.

## 2026-11-18T06:04:42.636911+00:00 — worker Mel hoàn tất dù platform cancellation

Nhận đúng complete worker evidence của Mel r1 để aggregate selection; giữ status platform và không rerun. Mọi hash/source/settings đã kiểm; lý do/giới hạn ở `docs/v29/TRAIN_COMPLETION_RULING.md`, lập trước submit. Không đổi scientific screens; test vẫn đóng vì chỉ một separator qua.

## 2026-11-18T06:07:57.668597+00:00 — selection r1 mount Mel bị từ chối

Giữ rejection r1; remedy r2 đóng đúng ba JSON metadata Mel vào code package private hiện có, sau khi đã thử mount cùng owner. Không audio/weights/embedding/dataset/sharing hoặc model/metric rerun. Hai COMPLETE screens tiếp tục mount. Theo TRAIN_COMPLETION_RULING.md, gate khoa học và test admission không đổi.

## 2026-11-18T06:17:02.053925+00:00 — đóng selection v29 theo gate đã khóa

Selection r2 COMPLETE, receipt train_selection_verified.json kiểm một selection output và 93 screen hashes/settings/cohort; chỉ Mel PASS, dưới tối thiểu hai. Ghi SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT, không mở test60, không đổi ngưỡng/checkpoint hoặc chạy search mới. Không có localisation contrast; không quy nguyên nhân VAE/transformer. Mel platform cancellation giữ nguyên và bằng chứng worker COMPLETE được nhận đúng ruling trước submit. K2 pilot đã chọn peak trên selection8, confirm8 qua point gate; commit ba stage scale sẵn có để dispatcher nhận, không tạo lại package. K5 WIN giữ effect nhỏ và FAD trade-off trong mọi báo cáo.

## 2026-11-18T06:26:07.635794+00:00 — K1+ WIN đủ64, mở xem xét K7

K1+ owner aggregate COMPLETE, 49 output hashes/47 result file pins PASS; cả tail PQ/ViSQOL và năm whole NI gates PASS, aligned cũng WIN. Giữ fixed S_on và cohort64; không dùng S_fix thay primary hoặc subset. Long proxy đã chấm với giới hạn INCONCLUSIVE_FULLSONG_GENERALITY, nên các prerequisite v28a cho K7 đã xong; chỉ tiếp theo prereg/fixtures hiện có và quota thực, không suy natural-song quality. Metadata exporter ci_scope/raw-label được giữ nguyên, receipt ghi diễn giải từ worker đã commit. Generality chỉ sau kiểm cùng defect pattern/weights/chi phí.

### 2026-11-18T06:43:50.046263+00:00 — K7 mở sau scale; route input cùng owner mới

K1+ scale verdict/receipt được ghim trước cohort mới. Native owner hết quota thực tế; chọn aajayagh, tái dùng đường staging Hugging Face đã pin và bắt toàn bộ16 clean hashes trùng recruitment trước inference. Không đổi cohort policy/gates/metrics, sharing hoặc transport; chưa có số K7. Chi tiết và giả định chưa kiểm tại `docs/v29/K7_OWNER_ROUTING.md`.

- 2026-11-18T06:45:04.515848+00:00: trước package/submit K7, chốt execution owner tietietie để tránh năm CPU slots aajayagh đang chạy K2/K3. Route restage/C hash giữ nguyên; recruitment owner không đổi, không job K7 nào từng được submit trên aajayagh. Quota receipt ghi tietietie8.532927155h; launch vẫn đọc lại quota.

### 2026-11-18T06:50:53.926806+00:00 — K2 FAD/CI cùng owner trước số scale

Dùng route K5 đã COMPLETE cho K2 trên aajayagh, đổi bindings item/common-wrapper, giữ nguyên mọi scalar/FAD/bootstrap/finish operations. Confirmation56 ngoài selection8; mixed profiles theo ruling v28b, source hashes giữ nguyên ngoài paired_score_worker đã duyệt. Không transport hoặc comparator mới. Chi tiết `K2_OWNER_AGGREGATE.md`; chưa đọc scale metrics.

### 2026-11-18T06:54:58.365561+00:00 — K7 stage r1 lỗi container hash, remedy metadata có giới hạn

16 FLAC hashes/header/size trùng nhưng WAV hashes khác; libsndfile ghi timestamp hiện tại vào PEAK. R2 chỉ khôi phục bốn byte timestamp trên copy, phải đạt chính whole-file SHA đã khóa, mọi byte khác bất biến. Chưa chứng minh hypothesis trên output tại thời điểm quyết định. Giữ r1 ERROR, không waveform/scorer comparator hoặc nới gate; `docs/v29/K7_STAGE_REMEDY.md`.


### 2026-11-18T07:16:47.510331+00:00 — K7 decision profile trước scorer đầu tiên

Giữ chín blend targets và whole raw/aligned, whole CLAP theo contract, bỏ microscope K4 và target embeddings không vào gate; chưa có score K7. Không numerical parity/fixture mới, không đổi scientific contracts. Source bindings/AST kiểm cục bộ; audio/metric vẫn Kaggle. Chi tiết `docs/v29/K7_DECISION_PROFILE.md`.


## 2026-11-18 — K7 collection/mount trước scoring và K3 scale
K3 full pilot đã kiểm theo receipt k3_pilot_verdict_verified.json; point gate SCALE_TO_64 chọn Z646, chỉ B645/Z646 trên48 đã khóa. Common diagnostics còn INCOMPLETE, không recompute/transport. K7 dùng audit schema riêng để kiểm chín targets/whole, source/output/registry hashes và NA theo contract; không chạy metric/comparator mới. Tietietie đã đọc được metric dataset và ViSQOL private hiện có; aggregate dùng wheels private cùng owner sẵn có, không tạo transport hay đổi sharing. Lần gọi dataset API cũ AttributeError không là access failure/launch attempt; SDK readback sau đó PASS.


## 2026-11-18T07:46:23.404301+00:00 — K3 full scale cùng owner; sửa binding wrapper K2

Trước score scale K3, dùng aggregate cùng aajayagh với full1323000/last3, confirmation56 ngoài selection8 và giữ common INCOMPLETE_COMMON_AGGREGATION. Không recompute common p0, không mount ERROR, không transport hoặc subset verdict. Scalar/FAD/finish/plan, bootstrap10000/seed20261117 và gates giữ nguyên byte.

Đọc source map phát hiện preparer K2 cũ chỉ cho khác paired_score_worker, trong khi scale đã dùng boundary wrapper sửa write-once setup/reuse từ remedy K3. Đây là lỗi guard của preparer, chưa phải lỗi Kaggle hoặc numerical parity. Chấp nhận đúng hai wrapper hashes đã có package/collection: pilot K2 cũ và wrapper hiện hành đã kiểm K3. Hai đường đều gọi paired_main với cùng support/frames/output root; wrapper mới chuyển setup receipt vào từng support và giữ common p0, không đổi metric. Ghim từng map theo phase, không bỏ assert toàn bộ source map, không comparator/fixture mới. Bổ sung source audit trước package aggregate.


## 2026-11-18T08:00:52.263944+00:00 — AudioSR CPU import feasibility có giới hạn

Không suy fit T4 từ weights hoặc AGR41 thiếu nguồn. Kiểm riêng môi trường upstream Python3.10.19, pinned PyTorch CUDA11.8 và dependencies trên CPU Kaggle mnhcutephoomaique; không audio/model weights/inference. Source/tokenizer/runtime assets pin trước package; source bất biến, chỉ local tokenizer directory để import offline. Sau khi đủ dependency/import mới lập cost probe riêng. Dispatcher thêm đúng prefix v26-generality, cùng lock/cap và commit trước admission; không thêm dispatcher/automation. [Kế hoạch](../v26/prereg/AUDIOSR_FEASIBILITY.md).


## 2026-11-18T08:43:29.845727+00:00 — AudioSR CPU import PASS, khóa cost probe

Đã kiểm11 output hashes/10 file pins, Python3.10.19 và các dependency constraints, source/archive receipts; chưa GPU/model/audio. Chỉ một chunk15s từ nguồn TRAIN1430325 đã khóa theo thứ tự, FP32/50steps/guidance3,5/seed42. Gate chi phí first-call≤180s và reserved≤14GiB trước outcome; state missing/unexpected phải rỗng. Rehash same-owner runtime trước load, pin checkpoint downloader, không metric/quality verdict hoặc auto pilot. [Prereg](../v26/prereg/AUDIOSR_COST_PROBE.md).


## 2026-11-18T08:55:25.052566+00:00 — AudioSR cost probe: logging trước submit

Package r1 còn PREPARED, chưa model call hoặc GPU outcome. Bổ sung một dòng RUN_REGISTRY.csv theo schema hiện hành cho cost probe, tách model sử dụng một GPU khỏi allocation dual-T4 và ghi chi phí toàn job; các trường SonicMaster không áp dụng giữ trống. Log partial trước generate_batch và đọc lại partial khi child timeout, không mặc định model_calls=0 khi không biết. Đây là provenance/ghi lỗi, giữ nguyên source, weights, cohort, FP32, 50steps, seed42 và gate chi phí180s/14GiB. Không thêm numerical fixture/comparator. Package cũ và receipt lưu tại .qa/v29/audiosr_cost_precommit_v1 trước repack; không xóa bằng chứng.


## 2026-11-18T09:33:31.550391+00:00 — K7 scale owner trước outcomes

Sửa routing stage có điều kiện để lấy owner của pilot thay hardcode lquangnhtt; tái dùng exact-hash/PEAK remedy r2 đã kiểm, không đổi worker hoặc gate. Chưa package/submit khi pilot chưa SCALE_TO_64. Aggregate tương lai phải cùng owner, không gọi transport tự động cũ. [Chi tiết](../v29/K7_SCALE_OWNER_ROUTING.md).

## 2026-11-18T09:49:16.364706+00:00 — AudioSR dependency remedy1

Cost r1 verified ERROR thiếu matplotlib trong construction; không generate_batch/quality. Dùng CPU same-owner archive repair, sáu wheels pinned và all config-target imports, giữ toàn bộ existing packages/source/settings. Không retry GPU trước independent PASS/commit/quota. [Phán quyết và nguồn](../v29/AUDIOSR_DEPENDENCY_REMEDY.md).

## 2026-11-18T10:02:37.604968+00:00 — K7 verifier và ảnh giữ trên Kaggle

Đọc aggregate worker và collector trước outcome: result.files chứa PNG, collector mặc định chỉ lấy metadata/text. Verifier ghi riêng uncollected_plot_pins và chỉ đếm file đã thực kiểm hash; thiếu JSON/CSV/log vẫn lỗi. Không tải audio/ảnh scientific hoặc thay package/gate/estimator. Cùng cách ghi phạm vi đã dùng cho K1+/K5/K2. Không job/parity/fixture mới.

## 2026-11-18T10:12:00+00:00 — K7b mở scale; aggregate ở owner

K7b pilot INCONCLUSIVE_PILOT / SCALE_TO_64 theo rule đã khóa: confirmation8 ViSQOL point dương nhưng CI cắt0, PQ giảm. Không thay pilot gate bằng all16 hoặc coi đây là gain. Stage48 đã commit bdf6a50f11, giữ cohort/arms/profile. Triển khai aggregate trên tietietie với mounts score64 và nguyên scalar/FAD/finish contracts; JSON float64 không ép dtype, không embedding transport. Chặn entrypoint transport cũ. [Quyết định triển khai](../v29/K7_OWNER_SCALE_AGGREGATE.md).


## 2026-11-18T10:29:25.822444+00:00 — K2 scale đã kiểm, giữ nguyên scientific rule

K2 **WIN trên confirmation56**, peak−hard: raw whole ΔPQ +0.008421821 [+0.004246652; +0.012658242], ΔViSQOL +0.003301656 [+0.001601818; +0.005266608]. Cả năm whole CI-bound NI gates PASS; aligned sensitivity cũng WIN. FAD +0.000005069 [-0.004776638; +0.005459695] chỉ NI, không superiority. Runtime tăng +0.025690855 [+0.012568213; +0.039273866] s/source. Selection8 đã loại khỏi xác nhận; gain nhỏ, không claim cảm nhận/robotic hoặc generality. [Verdict và hashes](../v29/K2_SCALE_VERDICT.md).
Không thay lựa chọn peak, cohort, bootstrap hoặc gate; báo runtime tăng và FAD NI-only. K7 owner-route/source audit đã đối chiếu bảy Python hashes/AST và14 nguồn statistical/runtime bất biến trước package scale tiếp. Stage K7 p1 đã kiểm exact hashes, chỉ prepare inference part1 từ receipt; không submit trước commit và quota/exact-ref guard.


## 2026-11-18T10:56:21.783321+00:00 — hoàn tất pilot K7 trước scale cùng owner

Đã kiểm rank dispatcher: p15 waveform pilot PREPARED bị xếp sau latent scale theo tên dù thiếu đúng shard này để mở aggregate đầy đủ. Bổ sung hai prefix pilot K7 vào ưu tiên pilot có sẵn; không đổi scientific package, cohort, gate hoặc giới hạn5 CPU/2GPU, không hủy/rerun job đã gửi. Chỉ reload controller duy nhất khi log xác nhận idle giữa hai cycle; giữ remote jobs. AST và thứ tự hai tên cụ thể đã kiểm, không thêm numerical fixture. [Receipt](../../outputs/v29/provenance/k7_pilot_queue_priority.json).


## 2026-11-18T11:10:19.411266+00:00 — áp dụng cost gate AudioSR, không mở quality

AudioSR cost-r2 COMPLETE, **NOT_CHEAP_AT_LOCKED_SETTINGS**: chunk đầu mất 71,010 s, qua ngưỡng 180 s; peak reserved 14,264 GiB vượt ngưỡng 14 GiB. Output đủ mẫu, checkpoint đầy đủ, không OOM; chưa gọi metric hoặc chấm chất lượng. Đã kiểm sáu output hashes và một registry row. Park quality theo prereg, không hạ precision/steps hoặc nới gate; chưa có generality outcome. [Verdict và evidence](../v29/AUDIOSR_COST_VERDICT.md). Đây là áp dụng ngưỡng đã khóa trước GPU; không sửa threshold, đổi reserved thành allocated, đổi settings hoặc tính như một lỗi hạ tầng mới.


## 2026-11-18T11:55:54.714558+00:00 — K7a pilot và release scale theo gate bất biến

Pilot đã đủ 16 nguồn, hashes và source bindings đã kiểm. Selection 8 chọn N10; confirmation 8 PQ point dương nên SCALE_TO_64, dù cả hai CI cắt 0. Giữ INCONCLUSIVE_PILOT; không đổi sang variant khác theo confirmation. Ba inference packages chỉ N10/L10, tái dùng stages COMPLETE cùng owner; không fixture, cohort, metric hoặc gate mới. Chỉ submit sau commit, quota mới và exact-ref/cap guard. [Verdict](../v29/K7A_PILOT_VERDICT.md).


## 2026-11-18T14:13:42.605303+00:00 — K7 same-owner mount remedy 1

HTTP400 + authenticated absence của latent aggregate r1 đã kiểm; nguyên nhân mount count chưa xác nhận. Khóa route bốn bundle16 cùng owner, copy nguyên bytes và rehash trước aggregate; nguyên worker/statistics/gates. Không resubmit r1, không transport/fixture/comparator. [Quyết định và bằng chứng](../v29/K7_MOUNT_REMEDY.md).


## 2026-11-18T14:23:08.276628+00:00 — K7 bundle import-path remedy 2

API nhận16 mounts; b0-r1 lỗi import trước worker do cwd không có trên sys.path. Sửa duy nhất wrapper path, giữ source copy/hash và scientific contracts; r1 logs bất biến, r2 refs mới. b3 chưa submit được supersede, không hủy remote. [Bằng chứng và phạm vi](../v29/K7_MOUNT_REMEDY.md).

## 2026-11-18T14:40:07.889385+00:00 — K7b route bundle-r2 hoàn tất kiểm metadata

Bốn bundle đã COMPLETE/verified; đủ64 score receipts từ spec aggregate-r1 bất biến. Chuẩn bị aggregate-r2 đúng một lần, bốn mounts,235 input pins,15 worker gốc giữ byte nguyên. Bước verify_mounts rehash trên Kaggle trước worker thống kê, không transport/fixture/score lại hoặc đổi scientific rule. [Package receipt](../../outputs/v29/provenance/k7b_owner_aggregate_r2_package_verified.json). Admission chỉ sau commit; chưa outcome aggregate. Review AGR45 chỉ sửa diễn giải paper, không normalization hoặc metric/gate mới.


## 2026-11-18T17:02:19.058546+00:00 — làm rõ phạm vi runtime K7a, không sửa phép đo

Đã kiểm bốn submitted source packages và flags64 nguồn: L10 lưu decoded chunks trong wall_s; N10 không lưu nhưng vẫn encode carry. Delta runtime sau aggregate báo nguyên đường chạy đầy đủ, không được quy toàn bộ cho conditioning hoặc một fast path bỏ encode. Không trừ I/O, đổi gate/cohort/estimator, thêm comparator/fixture hoặc chạy lại inference. [Receipt](../../outputs/v29/provenance/k7a_runtime_scope_reading.json); phạm vi này được ghi trước aggregate scale K7a.

## 2026-11-18T19:08:07.496707+00:00 — hoàn thiện diễn giải sau verdict, không mở nghiên cứu mới

Sau khi kiểm sáu aggregate COMPLETE, bổ sung abstract/discussion bằng các report và receipt hiện có. Mục đích là diễn giải rõ đối tượng can thiệp K1+, trade-off K2/K5/K7a, kết quả âm và giới hạn localisation; không nhận một nhãn WIN là validity cảm nhận hoặc generality. Chỉ làm tròn số đã có cho abstract, không tính lại metric/estimator/CI; R2/PDF và figures giữ nguyên. Readiness NOT_READY_FOR_TARGET_SUBMISSION, test60/F8, K3 common và AudioSR quality giữ phán quyết hiện hành. AGR43-C1 chưa giao nên tiếp giữ request duy nhất; không tạo task/correction mới. [Tóm tắt](../v29/PAPER_ABSTRACT_DRAFT.md), [thảo luận](../v29/PAPER_DISCUSSION_DRAFT.md).

## 2026-11-18T19:28:31.727519+00:00 — ghép bản đọc, chỉ sửa trình bày

Ghép năm phần đã commit tại `905d5028ca` thành [bản đọc nội bộ](../v29/PAPER_READING_COPY.pdf), giữ nguyên nội dung nguồn và ghim evidence links vào snapshot đó. Dùng lại hai PDF vector; bibliography 17 entry đổi từ bảng thành đoạn để đọc dễ hơn. Renderer chỉ dùng Pandoc/XeLaTeX, không model/metric/bootstrap hoặc dựng lại hình. Đổi prose sang căn trái để xuống dòng được ở các đoạn số dài; không sửa giá trị, contrast hoặc gate. Bản cũ được backup và kiểm hash trước overwrite. Đã kiểm trực quan 16 trang, text và URL extraction; [review cuối](../../outputs/v29/provenance/paper_reading_copy_reviewed.json) tách khỏi receipt render. Warning caption không dùng còn được ghi rõ, không nhận là renderer hoàn toàn không warning. Readiness vẫn NOT_READY_FOR_TARGET_SUBMISSION; không mở thêm compute hoặc thay R2 mentor. AGR43-C1 giữ request duy nhất, chưa có delivery; SELF_CHECK không thay bằng chứng.


## v29a reviewer ruling: residual mode, trước test

Ghi lúc 2026-11-19T05:53:02.406548+00:00; authority mới [REQUEST_v29b](../v29/REQUEST_v29b.md), gộp v29a. Chưa có separator/metric/test60 outcome. Giữ native vocal từ cả ba model; accompaniment = mixture − vocal. Resum ghi NOT_APPLICABLE_IDENTITY và không được dùng làm bằng chứng độ đúng stem. HTDemucs/SCNet chỉ trượt native_resum trong screen gốc; coverage, consistency, leakage, monotonicity, cost và hardware đều PASS theo ba result đã kiểm trong train_selection_verified.json. Receipt residual mới chỉ sao chép các gate/statistic đã có; không tính lại hoặc chạy lại TRAIN. Native FAIL và receipt gốc bất biến.

Floor residual là max(f_s từ p95 gain/shift TRAIN đã khóa, cross-separator distance trên C). Bỏ thành phần native resum khỏi floor cho chế độ residual theo ruling; báo kết quả native FAIL riêng. Đây là deviation kỹ thuật được người dùng duyệt sau TRAIN nhưng trước test, không phải prereg nguyên thủy. Không đổi cohort60, metric, contrast, estimator, bootstrap10000/seed20261118, ngưỡng consistency/leakage/monotonicity/cost, đồng thuận≥2/3, veto hay luật test/F8. Không loại1592523 hoặc nguồn nào từ test.

Chẩn đoán1592523 dùng output TRAIN sẵn trên Kaggle: C/X và vocal/native-sum-accompaniment được lưu; ba non-vocal stems riêng không được screen lưu, nên từng stem riêng ghi NOT_SAVED, không suy hoặc rerun để điền. Đo peak, count |x|≥0.999, energy ratio và mean để kiểm giả thuyết clipping/offset; không kết luận clipping/limiter hoặc separator tốt chỉ vì hai model trượt cùng clip. Chạy CPU diagnostic cùng owner.

Localisation test60 là GPU ưu tiên1. Sáu K scale đã hoàn tất; AudioSR park. Automation cùng ID/15 phút được kích hoạt lại từ trạng thái PAUSED quan sát trực tiếp và thêm v29b vào wake reads; không tạo lịch mới. Dispatcher cũ vắng, đã kiểm lock trước khôi phục cùng command/log. AGR43-C1 đã có delivery, sẽ kiểm độc lập trong lúc job chạy; không làm nó thành gate của localisation.


2026-11-19T05:58:58.420749+00:00 — diagnostic TRAIN1592523 r1 ERROR avant waveform: import worker thiếu cwd trong sys.path. Không có output/metric/model calls; giữ log và manifest, một remedy r2 chỉ sửa loader. Gate khoa học không đổi. Chấm localisation sẽ tách core d/ViSQOL/Mel-SSIM/KL và supplement PQ/SI-SDR/pYIN/flatness để primary không bị chặn bởi learned metrics; cùng cohort/support/alignment/pins, không thêm fixture hoặc thay estimator. Chỉ aggregate đủ cohort mới có verdict. CLAP/FAD là tùy chọn descriptive theo prereg, không thêm transport.


## 2026-11-19T06:15:14.553996+00:00 — v30, binding SCNet test theo đúng package TRAIN

Preparer phát hiện source hash của adapter SCNet TRAIN khác template Mel: khác duy nhất serialization segment của nhánh HTDemucs (Fraction thành str/float), chưa tạo package SCNet hoặc chạy SCNet test. Chọn template từ screen_result_path của chính candidate, giữ nguyên mọi source SHA/settings TRAIN thay vì nới hash. Hai package HTDemucs/Mel đã submit từ9699f34a2e, không sửa/rerun. Đây là remedy metadata trước compute SCNet, không thay vocal, checkpoint, cohort, f_s hoặc gate khoa học.


## 2026-11-19T06:19:10.027909+00:00 — Mel test metadata representation remedy1

Xem docs/v29/MEL_TEST_METADATA_REMEDY.md: tuple/list sau JSON là khác biệt biểu diễn, giữ exact equality sau canonical JSON và giữ nguyên model. R1 ERROR trước inference được bảo toàn, r2 chỉ sửa guard/diagnostic metadata.


## 2026-11-19T06:29:10.322508+00:00 — khóa triển khai scorer v29 trước outcome

Chưa có scorer test60 được chuẩn bị/submit. Đối chiếu prereg §5: bỏ điều kiện CI aligned>0 do draft aggregator thêm ngoài văn bản; “cùng hướng” là mean aligned cùng dấu/vượt F, còn CI raw, concordance và veto giữ nguyên. Khóa thứ tự source draws, cách báo secondary missingness, leakage và routing30 core/60 supplement/sáu bundles cùng owner tại docs/v29/LOCALISATION_IMPLEMENTATION.md. Không fixture mới hoặc sửa threshold khoa học. Mel r2 chỉ canonicalize tuple/list cho settings comparison; r1 ERROR giữ evidence.


## 2026-11-19T06:36:22.176180+00:00 — H1 native-clock policy, trước outcome mới

Đọc exact PR5cdf43061…: input TRAIN64 dài1323000, nativechunk1320960. Strict coverage early-stop và PR5 đều starts[0,880640], nên hai arm mới là identical plan. Khóa docs/v30/prereg/H1.md: bốn nhãn, reuse S_off/S_on và deduplicate P5K1 qua execution P5; không chạy inference trùng hoặc đổi thành nominal/trim để tạo gain. Đây là giới hạn miền H1, không kết luận chất lượng từ code. H1 vẫn đo PR5−baseline, H2 kiểm các độ dài khác. Không đổi K verdict, F8 hoặc ưu tiên localisation.


## 2026-11-19T06:51:39.194748+00:00 — H1 scorer/aggregate, trước mọi outcome chất lượng H1

Khóa docs/v30/H1_IMPLEMENTATION.md:16 shards×4 nguồn, exact decision evaluator từ K1+, source bootstrap10000/seed20261119 và pinned FAD cùng owner. Reuse baseline/K1+ inference, chấm support aligned mới có P5; không đổi hoặc rerun K verdict. H1 p0 inference COMPLETE/verified16, chưa scorer nên không chọn thiết kế theo số chất lượng. P5K1 alias chỉ được kết luận toàn64 sau đủ plan receipts. Runtime hardware cũ thiếu trong result thì không claim speedup cùng hardware. Không numerical fixture mới. Một dispatcher đã reload ở idle boundary, receipt riêng outputs/v30/provenance/dispatcher_reload.json; automation cùng ID giữ nguyên.


## 2026-11-19T07:01:04.681321+00:00 — dùng pool đã được duyệt cho scorer localisation mới

Trước mọi score test60: chưa có package core/supplement, Mel r2 còn chạy. Pool onboarding19/11 đã xác minh9 tài khoản READY và quyền input private; docs/KAGGLE_POOL.md ghi authority mở rộng của người dùng. Để90 scorer không bị nối hàng qua5 CPU của một owner, khóa sáu nhóm15 job theo scoring_account_plan.json: core nthkhanh/maitvng; supplement hngnguynqucc/vyonle/doanemily/vanthinhh. Mỗi bundle chạy trên chính owner của15 score outputs; full aggregate trên nthkhanh, mount sáu bundle qua cùng cơ chế private input grants đã được duyệt. Không dataset/embedding transport mới, không waveform qua Mac.

Chỉ đổi orchestration cho package chưa tồn tại; inference/test60/H1 hiện có giữ owner/ref. Native audio vẫn aajayagh; chỉ mount original pinned COMPLETE outputs sau sealed index, không rerun. package_localisation.ensure_inputs được dùng có chủ ý với READY recipients; recheck private/version/source hash trước packaging. Cap5 CPU/account gồmQUEUED, sole dispatcher và commit trước admission giữ nguyên. Worker/evaluator/seed/cohort/calibration/gates/supports không đổi; không parity/fixture mới. Nếu mount không được thì ghi lỗi kỹ thuật, không nhân bản inference hoặc chuyển output qua kênh mới.


## 2026-11-19T07:24:37.263946+00:00 — localisation core remedy1: thư mục tạm, không đổi metric

Hai exact refs nthkhanh/sc203-v29-test-core-p00-r1 và maitvng/sc203-v29-test-core-p15-r1 ERROR ở Extras.__init__: /kaggle/temp/v20-visqol thiếu parent, sau bootstrap PASS và trước vòng nguồn/metric. Đây là lỗi wrapper của Codex. Bounded preparer cũ đã kết thúc; dispatcher/remote jobs không hủy. R1 PREPARED được giữ và đánh dấu SUPERSEDED_PRE_SUBMIT; các ref đã submit tiếp tục tới terminal và được dispatcher thu trước tạo replacement. Một remedy: tạo /kaggle/temp bằng mkdir(parents=True,exist_ok=True) trước Extras; không thay evaluator, source/cohort, floor, thresholds, bootstrap hoặc dữ liệu. Không fixture/parity.

Mapping attempt cố định tại outputs/v29/provenance/core_scoring_attempts.json:20packages core cũ chuyểnr2 sau ERROR/thu hoặc superseded;10core chưa tạo dùngr1 sửa wrapper. Supplementr1 và six-owner routing giữ nguyên. Aggregate lấy exact attempts từ mapping, không subset/quality selection. Trường previous_failed_ref cũng trỏ package superseded trước submit; không tuyên bố chúng đã chạy/lỗi. Dùng nguồn sửa giống nhau cho cả30 core, không thay metric theo outcomes.


## 2026-11-19T09:00:53.242415+00:00 — tiếp tục v30: phục hồi controller và khóa H2-Q scorer

Người dùng xác nhận tiếp tục; STOP root/W hiện vắng, disk113GiB. Dispatcher40141 đã mất tiến trình; khởi động đúng một dispatcher48170/caffeinate48172 sau kiểm committed input pins và live exactrefs, không hủy/resubmit. Automation cùngID giữ nguyên. Kiểm kê49packages còn thiếu:28core và21supplement; khác handoff20supplement vì p54 chưa có package. Chuẩn bị đúng mapping, commit batch6 rồi sole dispatcher admit. Giữ12original core ERROR và8superseded; lỗi temp trước metric có proof, remedy1 đã khóa không đổi.

H2-Q inference16×sáu length đã verified; khóa scoring/aggregate theo H2_IMPLEMENTATION trước quality outcome. Tái dùng evaluator/cache/bootstrap, tail10s đúng common;10000draws/seed20261119 và margins không đổi. Không fixture mới, không local numerical compute, không K rerun hoặc official test. D4-C1 đóng1/1 với exclusions đã kiểm.


## 2026-11-19T09:14:03.379795+00:00 — H5 khóa phụ lục target-superiority trước p mới

Đã đọc Hall–Wilson và R p.adjust. Chọn bootstrap-t null-centered10000/seed20261117, Bonferroni2 endpoint trong mỗi claim rồi Holm6. Giữ cả sáu K/cohort/support/raw/arm từ receipt gốc; không chọn theo p mới. Whole NI/FAD không có null test đã validated nên giữ CI/gate gốc và ghi COMPOSITE_WIN_FWER_NOT_ESTABLISHED; H5 không đổi WIN hoặc nhận FWER toàn lịch sử pilot/selection. Một CPU private hoangan269 ngoài owner localisation, không waveform/model/metric/embedding mới; payload chỉ copy scalar bytes/metadata. Prereg docs/v30/prereg/H5.md, trước package/submit. Không fixture thêm.


## 2026-11-19T09:29:58.348733+00:00 — H7 secondary và build pin trước outcome

Chọn một metric Zimtohrli cho TRAIN64 outputs C/S_off/S_on/P5 đã có, không test60 hoặc inference mới. Native Python/C++ setting78.3dB được khóa dù docstring80; internal DTW/energy matching và RMS stereo ghi rõ, source/Highway/archive pins đã kiểm metadata. Prereg H7 khóa trước metric; environment job chỉ compile/import metadata, không fixture waveform/numerical. Dùng CPU hoangan269 còn trống, không đổi routing localisation/H1/H2 hoặc hủy job. Dispatcher chỉ thêm exact whitelist H7; package phải commit trước admission.


## 2026-11-19T09:37:35.645864+00:00 — H7 environment remedy1

R1 build thành công nhưng Python wrapper getter không được C++ binding cung cấp. Không có audio/model/metric. R2 kiểm defaults từ exact pinned header/constructor và dùng API sample_rate thật; bỏ gọi getter/setter lỗi, giữ metric78.3/8/5/source/Highway/prereg. Không fixture hay scientific change; giữ ERROR và commit trước admission. Xem docs/v30/H7_ENVIRONMENT_REMEDY.md và failure receipt.


## 2026-11-19T09:49:59.189079+00:00 — H7 aggregate và concordance trước metric

Bổ sung đúng contrast mô tả S_on−S_off vào H1 aggregate chưa được chuẩn bị/chạy để H7 có đủ ba cặp đã khóa. Dùng nguyên64nguồn, evaluator, bootstrap10000/seed20261119/draws; không thêm model/metric hoặc đổi hai primary/gates H1. K1+ verdict cũ vẫn nguyên; contrast này chỉ mô tả hậu K, không một kiểm định xác nhận mới. H7 aggregate đòi đủ bốn score receipts và full H1 aggregate verified; chỉ embed scalar JSON đã thu, không waveform/embedding transport. Positive/negative/uncertain báo song song PQ/ViSQOL với Zimtohrli, giữ khác biệt raw-clock với internal DTW/energy matching, không majority vote hoặc đổi primary. Chỉ kiểm AST/metadata cục bộ, không numerical fixture.


## 2026-11-19T10:09:36.988569+00:00 — H3 mới: actual-device feasibility và phạm vi configured chunking

Theo REQUEST_v30§H3, chọn AudioSR/Resemble positive và Apollo negative trước quality; giữ AudioSR cũ parked NOT_CHEAP_AT_LOCKED_SETTINGS. Receipt cost-r2 cho actual T4 total15636037632/reserved15315501056bytes và execution hữu hạn, không OOM/metric. H3 bỏ reserved14GiB gate của nghiên cứu cũ, dùng hoàn tất/finite/full support/peak≤actual total của GPU, không đổi precision/model/steps. Không probe/fixture mới. Full16 TRAIN reused,28s/15s/2s và source-bootstrap10000/20261119 đã khóa trong docs/v30/prereg/H3.md; Resemble low-level settings và speech→music scope khai báo rõ. Scientific gates trong prereg không được nới. Localisation routing/priority không đổi; quota mới đọc, không reservation.


## 2026-11-19T16:13:13.724801+00:00 — remedy owner bundle localisation và collector v31

Bundle supplement b0-r1 ERROR trước copy/metric/bootstrap: assertion còn ghim aajayagh, trái routing đã khóa hngnguynqucc. Giữ r1 và log; b0-r2 attempt2/previous_failed_ref khóa trong bundle_attempts.json. Preparer truyền account trước đóng BLOB; final aggregate dùng ledger sáu bundle. Bundle chưa gửi giữ r1. Không sửa package_localisation.py, routing, helper/scorer đã pin; cohort60/gate/metric/estimator/bootstrap10000/seed20261118 và điều kiện90proof+sáu bundle giữ nguyên. Sửa harness trước outcome aggregate, không numerical fixture.

PID86325 còn sống nhưng child89226 collect H1-p15 treo hơn5giờ, không output local và log queue cuối10:21:44UTC. Exact-ref p15 COMPLETE. Audit34refs đã xong trước khôi phục. Kết thúc riêng child thu treo, giữ mọi file/remote job; dispatcher cũ tự thoát. Chỉ sau xác nhận không còn process/lock mới chạy một dispatcher collect-only dưới caffeinate. Thêm timeout900s cho subprocess collect; collect-only không submit để thu/verify/commit/push trước admission. Đây là khôi phục I/O, không chạy lại compute/ref hoặc đổi gate.


## 2026-11-19T16:51:54.760253+00:00 — H4 quota remedy trước outcome

H4 r1 CANCEL_ACKNOWLEDGED, không worker result; available0.0026095h dẫn session timeout9s. Giữ exactref/log; remedy vận hành1 trên hoangan269 READY, quota3.60368h đã đọc. Scientific prereg/cohort/worker/metrics/gates không đổi; chỉ owner/ref/bindings, không fixture. [Quyết định và nguồn](../v30/H4_QUOTA_REMEDY.md). Localisation routing và ưu tiên1 giữ nguyên.


## 2026-11-19T16:59:17.934351+00:00 — chuẩn bị report localisation đủ cohort

Chỉ bổ sung serialization các summaries đã tính và renderer; canonical tables/hash giữ nguyên. Fixed1000row parts cho collector5MB; không thay rows/statistics/draws/gates hoặc mở aggregate trước90proof+sáu bundle. Renderer từ chối nếu thiếu proof/pin; không thực thi numerical trên Mac.

## 2026-11-19T17:13:34.048439+00:00 — v31 mở dependency theo proof đã commit

Thêm scripts/v31/advance_verified.py để chạy từng pass trong chat: ưu tiên core/bundle/full localisation, verify output đã sole collector thu, commit/push proof rồi gọi preparer hiện có khi đủ mọi dependency. Script bỏ qua toàn bộ proof/package đã tồn tại; không query/submit/collect Kaggle, không tạo dispatcher hoặc automation mới. Giữ STOP/disk/branch/legacy hashes, CPU private/source/input hashes và gate khoa học. Mọi nhánh lỗi phải trả về chat, không tự remedy/cancel. scripts/v30/render_verified_aggregate.py chỉ sao chép số/CI/quyết định từ full aggregate đã verified ra Markdown; không tính lại thống kê. Chỉ kiểm AST/schema từ source, không fixture hoặc numerical execution.


## 2026-11-19 17:42 UTC — giữ routing localisation đã khóa, kiểm thời gian worker

Chín core PREPARED vẫn thuộc nthkhanh/maitvng; mỗi owner đang đủ5CPU. LOCALISATION_IMPLEMENTATION và scoring_account_plan khóa sáu bundle cùng owner với15score parts/block. Không chuyển package đã tạo hoặc tạo thêm transport/bundle để tận dụng owner khác. Các worker core thành công trước có wall9273–12681s; mười ref đang chạy mới khoảng1,26h tại lần kiểm, chưa có evidence bất thường hoặc lỗi kỹ thuật. Collection wall có thể chứa thời gian Mac tắt nên không dùng làm worker runtime. [Readback exact jobs/routing/timing metadata](../../outputs/v31/provenance/localisation_route_readback.json). Dispatcher tiếp tục admit chín package theo cap khi có slot; gate khoa học, source/hash và cấu trúc90proof/sáu bundle giữ nguyên.


## 2026-11-19T19:08:08.934020+00:00 — sửa pin tài liệu của chín core PREPARED trước admission

Dispatcher7600 thoát sau khi thu p08, với lỗi Metadata command failed; stderr gốc không được dispatcher lưu nên không gán nguyên nhân độc nhất từ log. Audit admission cục bộ xác nhận chín PREPARED cùng pin bản LOCALISATION_IMPLEMENTATION trước phụ lục export/renderer16:59; tài liệu hiện tại đã thêm phụ lục, khiến assert hash trước submit thất bại. Exact-ref audit xác nhận chín ref chưa tồn tại,12 ref RUNNING và2 COMPLETE; không SUBMITTING hoặc duplicate. Remedy kỹ thuật duy nhất: lưu nguyên bytes tài liệu ở commit5e18edd106, giữ nguyên SHA ca7807e3…, đổi riêng input ref của chín PREPARED sang snapshot bất biến. Không nới so khớp hash, không đổi run.py/kernel metadata/cohort/owner/source map/metric/estimator/gate hoặc ref, không hủy hay submit lại job đã chạy. Commit/push snapshot và manifest trước khi khôi phục đúng một dispatcher. Audit bindings90 trước chỉ kiểm các binding được nêu, không chứng minh mọi admission input vẫn khớp tài liệu mutable.
