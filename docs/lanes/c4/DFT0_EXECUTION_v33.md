# DFT0 E2a theo recipe chung C2

C4 đã nhận delivery chính thức của C2 và xác minh trực tiếp source/result mechanics private v1 trên Kaggle. Gói `outputs/lanes/c4/inputs/v33/dft0_e2a_smoke_delivery.json` giữ toàn bộ byte source và recipe; intake script ở `scripts/lanes/c4/intake_v33_dft0.py`. Delivery C2 commit 6c632823c02d8d8ed967e76b40751445189f17d2; code c2e18eb14ba516ceff9942aa42082f7cf0e971a7. Mechanics 7/7 và full Oobleck pass không phải training hoặc chất lượng DEV_FIT.

C4 chạy E2a no-X, C2 chạy E2b có X, không chạy trùng. Phân bổ C4 là E2a 10 và E3 DFT0 vòng 1 20 GPU-giờ trong cap 100 của C2; C4-029/C2-039 đã ACK. Smoke 200 bước trên tám nguồn POOL_TRAIN dùng lr 1e-4, AdamW wd0, seed 20333, batch 1/accumulation 4, crop 96/halo 16, FP32 không autocast, TF32 true/true, fixed probes 8, checkpoint mỗi 50 bước. C4 chỉ đổi no_x và output; canonical argv đổi thứ tự cờ không đổi Namespace. No-X mở full decoder, encoder đóng băng; phải báo khác số tham số và chi phí với adapter IAD.

Smoke server 7.200 giây/trainer 7.020 giây, reserve 4 GPU-giờ cho hai T4 kể cả setup/failure. Không rút thời gian recipe riêng C4, không áp ngoại lệ FOCUS, không đổi lr khi baseline lỗi. Full E2 đã được khóa sau throughput smoke như phần cập nhật bên dưới; 200 steps không đại diện full E2. E3 đã có recipe riêng a571502d và intake consumer147 như cập nhật cuối tài liệu.

Wrapper C4 kiểm toàn bộ 16 FLAC/PCM/geometry stage8 trên Kaggle trước model rồi thực thi nguyên C2 worker/module. Nó giữ result/checkpoint của C2 và báo session completion tách khỏi training completion. Checkpoint ở Kaggle private, Mac chỉ thu JSON/log nhỏ. Source stage8 vanthinhh/sc203-c3-v33-stage8-r1 v1 và result4438040c67648879d070c368beb965a90dd7a906b9858d2ce01fc72652f0f909 đã kiểm độc lập 16/16 qua stage8-r2. Không dùng latent POOL_TRAIN như dữ liệu DEV_FIT.

Admission `v33-pool-train` bind delivery trong payload, source hash, proof controls hiện tại, split, lease v3, exact ref, full live inventory gồm QUEUED, quota thật, private input/source/version. Reservation dùng flock chung mọi account trước save, tính toàn requested timeout × hai T4 và giữ nguyên cho ERROR/unknown. Không refund theo worker wall hoặc quota delta account, không chuyển bucket/cap. Training-controls-r2 đã VERIFIED 11/11 CPU, result153af44f6efae9b41306125cd7b1e6935557918e58dfba91ff76f737344ce0d0; r1 9/9 cũ giữ evidence.

DFT0-r1 chưa từng submit, đã đối soát authenticated profile và park giữ nguyên source. C1-047 đã tạo canonical wheel lock, nhưng lần grant SetIamPolicy trả HTTP403; recipient readback vẫn403, không retry permission write. R2 dùng private hoangan269/sc203-c4-v33-wheels-r1 v1, archive 25.876.480 byte/SHA9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352 trùng bản C2. Delivery mirror chỉ đổi mount dataset, giữ nguyên C2 spec/worker/module/argv và hash archive. Internet bật như C2-r2/C3 allocation; installer nguyên bản vẫn offline --no-index --no-deps. Actual CUDA availability, count/names và lỗi device query được ghi trước mọi model call; chỉ chạy khi hai T4 thực. C1 K0 và C3 stage8 source/version đã đọc lại bằng account hoangan269. DFT0-r2 đã submit cd296178213860acfa37c06ca1669cf8ede9dc57, sau đó COMPLETE/VERIFIED như kết quả bên dưới.

Resume C4 packaging và longer-run admission đã hoàn thiện cho full E2; C2 trainer đã lưu optimizer/scaler/RNG/step/recipe/fixed-probe baseline. Chỉ resume checkpoint chính DFT0 có hash; không lấy checkpoint IAD làm DFT0. Mọi attempt và failure giữ nguyên.

C4-056 đã ACK C2-052 sau measured DFT0 throughput và trước DEV_FIT outcome. Shared full E2 recipe tại C2 ea80603f57467c87c047583848e05f122978fdb1, SHA4c3f190f135c640ccda7d401cf4eb0be0b0c132b9cecb0f3946007dc515ae23c: fresh400steps/64sources/server3600s/trainer3420s; original scientific code c2e18eb14b không đổi.

## Kết quả đã xác minh 2026-11-20T11:18:20.899664+00:00

DFT0-r2 COMPLETE và VERIFIED200 optimizer steps trên8 nguồn POOL_TRAIN, hai TeslaT4 thực; 200 loss/gradient đều finite. Thời gian train1150.355924443s, wrapper1272.606456901s, peak CUDA5926462976bytes. Checkpoint SHAe9bd9a3fce61e73b020138221bdfffb3fc55baced9bf801f249cdcac1fd110de ở Kaggle private. Có78122626 tham số decoder train, encoder đóng băng; không phải adapter-only control. Fixed TRAIN probe n8:1.6511039584875107 →1.1111155822873116, không phải held-out hay quality DEV_FIT. Result SHA6f824278051717730e171655c6523d57a4efebadbc6cc15b09ec5400415b7063; giữ full4GPU-h reservation.

Theo throughput này,400steps trong3420s của C2-052 có vẻ khả thi; đây là dự phóng, không bảo đảm64sources có cùng tốc độ. Giữ shared recipe fresh initialization; không warm-start smoke, không đổi steps hay LR khi chấm. Resume proof bên dưới đã PASS trước admission full E2.

Full E2a r1 đã RUNNING/private v1 từ11:40:50Z bằng commit5adb605eacc8abedc1a97ce9533caa07e6766482 sau resume proof PASS. Fresh400steps/64sources, không smoke warm-start; wrapper kiểm128FLAC/PCM trước model. Reserve thêm2GPU-h, tổng E2a6/10; giữ4GPU-h smoke và mọi failure. Full result đã được xác minh như cập nhật dưới đây.

Resume-controls-r1 COMPLETE và VERIFIED:5/5 metadata controls, synthetic no-X next-step/loss/model weights chính xác sau restore optimizer và Python/CPU Torch RNG; fixed-probe progress khôi phục. Runtime74.774645575s,0GPU-h,0audio/metric calls. Không test CUDA RNG ở CPU. Proof tại outputs/lanes/c4/provenance/c4-v33-resume-controls-r1_verified.json.

Renderer DFT0_ORACLE đã có code/contract, chỉ được dùng checkpoint full E2 COMPLETE400/64. Render-controls-r1 ERROR do import test guards; training11/11 và render5/6, không numerical/model failure. Future admission cần proof mới phủ guards/job/helper hashes hiện tại; training-controls-r2 cũ chỉ bảo vệ submissions đã pin trước thay đổi. E3 exact recipe a571502d đã ACK C4-067; consumer147, delivery NCT và thin worker C4 đã hoàn thiện ở mức source/AST. Remote controls mới phải PASS trước admission; chưa E3 save.

## E3 native-latent: cập nhật 2026-11-20T12:21:04.188790+00:00

C4 intake độc lập C2 f1cb9334fef88612b663ec59b70c29e1c16e4e76: private v1, 12 synthetic tests và 147/147 tensor/PCM/native-crop records, result04d02d75e31f80d071406552d8d7ed861ae50089526fe2634c6c88b6b5450256. Toàn bộ16 source/test/license hashes khớp science dae668e5c6314fb41081e9305cefb302917c974b. Manifest selected COMPLETE147 giữ nguyên prefix, parent vẫn PARTIAL147/200.

Thin worker không gọi main_sonic với output hardcoded; nó dùng nguyên train, mechanics và bind_manifest, đổi duy nhất no_x/output. Recipe fresh2000steps/147sources/server14400/trainer14220, LR1e-4/accum4/crop96/halo16/seed20333/FP32/TF32true,true. Không dùng E2 hay smoke warm start. Exact resume chỉ lấy checkpoint chính DFT0 và giữ cap20, reservation8GPU-h mỗi session đầu.

Bộ CPU controls mới bảo vệ30 trường hợp training/render/resume/E3, so sánh Namespace trực tiếp với main_sonic C2 dưới stub không model, và exact synthetic no-X next-step/optimizer/RNG với source NCT. Chưa có kết quả controls ở thời điểm ghi. Bốn account C4 hiện đều dưới4 account-hours; C2 đề xuất vyonle tại C2-066, C1 quyết định lease.

## Full E2 đã xác minh 2026-11-20T12:30:40.670881+00:00

400/400 optimizer steps trên 64 nguồn POOL_TRAIN, 128 FLAC/PCM đã kiểm, hai Tesla T4 thực; toàn bộ loss/gradient finite. Fresh initialization, no-X full decoder 78122626 tham số, giữ nguyên paired recipe 4c3f190f và C2 c2e18eb14b. Train 2355.909887953s, wrapper 2472.6258858779997s, peak 5926462976 bytes.

Checkpoint SHA a34c4c088f9a50091deeaba0accb902faabd967841eba94207e2a8777e56ad08 còn trên Kaggle private; không tải về Mac. Result SHA 4c112b508f119cee3b93ea68d27a1ce8f5390ac8cb45766d3393530a3fc01eac. Fixed TRAIN probe n8 cùng tọa độ: 1.5716936886310577 → 1.1292415633797646; không phải held-out/DEV_FIT quality. Giữ 2 GPU-h full cộng 4 GPU-h smoke, E2a 6/10. Proof: outputs/lanes/c4/provenance/dft0_full_e2_verified_v33.json.

E3 CPU controls-r1 đã chạy 30/30 cùng exact synthetic no-X next-step/optimizer/Python và CPU Torch RNG restore; không có CUDA RNG claim. Renderer DFT0_ORACLE sẽ dùng checkpoint full này, strengths=[1], không X, đủ 28 cặp DEV_FIT.

## Đối chiếu hai nhánh E2

C4 đã chạy lại verifier metadata nguyên bytes của C2 tại 841e2f5fc32ead960bc081d80cd38cfe7be64ec1. Toàn bộ source/artifact bindings khớp: 400 bước, 64 nguồn TRAIN, 1.600 mẫu theo đúng thứ tự và cùng native crop; tám fixed probes giữ nguyên cửa sổ và giá trị ban đầu. Recipe thực tế chỉ khác no_x và kiến trúc. Evidence: outputs/lanes/c4/provenance/paired_e2_intake_v33.json.

DFT0 có 78.122.626 tham số train, IAD có 229.856. Đây là đối chứng cùng dữ liệu, số bước và hyperparameters; chưa cô lập riêng ảnh hưởng của X ở cùng năng lực mô hình. Không suy chất lượng DEV_FIT từ TRAIN probe.

Renderer full E2 hoangan269/sc203-c4-v33-dft0-render-e2-p001-r1 đã được Kaggle nhận private v1, source readback khớp commit ad57d3971362d90f66075eee05b782dec0937f67. Phiên yêu cầu 1.800 giây, strengths=[1], không đưa X vào decoder, đủ 28 cặp trên bốn nguồn; chưa có kết quả render tại thời điểm ghi. Verifier metadata riêng sẽ kiểm checkpoint, FLOAT hashes, geometry và request C3 trước bàn giao.

## Renderer full E2 đã xác minh (2026-11-20T12:49:14.327038+00:00)

DFT0_ORACLE đã tạo đủ 28 waveform FLOAT cho bốn nguồn DEV_FIT. Checkpoint đúng full E2 400 bước/64 nguồn, SHA a34c4c088f9a50091deeaba0accb902faabd967841eba94207e2a8777e56ad08; không đưa X vào decoder, chỉ strength 1. Cả 28 bản ghi giữ native 1.323.000 frames và scoring support [0,1.320.960), cùng thứ tự đã khóa. Hai T4 thực được cấp, worker dùng GPU0; thời gian 306.867740744 giây, chưa biết GPU-giờ quy thuộc.

Result SHA 8a00ba9621b02e682077c637aeb3f835b2a041f45cd6c9cbd9428de1ba489b1e. C4 đối chiếu source/private version, result và manifest/request trực tiếp với Kaggle; kiểm presence 28 waveform nhưng không tải audio. Hash và FLOAT reload do renderer C2 nguyên bytes xác minh từ xa. Proof: outputs/lanes/c4/provenance/dft0_render_e2_verified_v33.json.

Hai requests outputs/lanes/c4/requests/v33_dft0_render_e2_p001_fast.json và v33_dft0_render_e2_p001_full.json đã qua validator C3 pin aa1b21ce31. Derivative giữ origin hash, bổ sung requested_harness_commit theo C2-074; không đổi candidate hoặc scorer. Full request chỉ là metadata để C2/C3 ghép kế hoạch 168 records dưới cap E2 4 GPU-h, chưa cấp authorization mới. Chưa có điểm chất lượng hoặc CI; E2 oracle không thay baseline E3 thực tế.

## Đối chiếu ghép hai renderer E2

C4 đã chạy lại verifier metadata của C2 tại `2502e7c1e6942f5ac9f5c9b7371bb95fc03ad447` và nhận đúng nguyên bytes request ghép SHA `e307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d`. Đủ 168 candidate records trên 28 cặp/bốn nguồn, gồm IAD 140 và DFT0 28; thứ tự canonical, C/X file và PCM bindings cùng 13 file khoa học của renderer đều khớp. C4 cũng đọc lại private version 1/source và bốn metadata artifacts của renderer IAD trên Kaggle. Bằng chứng: `outputs/lanes/c4/provenance/paired_e2_render_intake_v33.json`; script: `scripts/lanes/c4/intake_v33_paired_e2_render.py`.

Request này vẫn là draft với `submission_authorized=false`, chưa có GPU budget. C3 phải gửi package cụ thể cho main và vocal trong cùng giới hạn 7200 giây/T4×2; C2 cấp authorization và reservation trước save, stage cap 4 GPU-giờ/tổng render-eval 10. Không tải waveform/checkpoint về Mac, không coi đối chiếu metadata là numerical waveform verification hoặc kết quả chất lượng.

## Điểm fast E2 đã tiếp nhận

C4 đã kiểm độc lập C3 DFT0 28 hàng và IAD 140 hàng tại `f966382c65b6a6f4476d4ebd46ba9a2fd9195795`, trên cùng 28 cặp/bốn nguồn với BLEND/M1. Bản sao nằm ở `outputs/lanes/c4/scores/v33_{dft0,iad}_e2_fast_p001/`; chi tiết trong [E2_FAST_RESULTS_v33.md](E2_FAST_RESULTS_v33.md). Chưa source-bootstrap summary/PQ/full endpoints, không kết luận efficacy hoặc chọn w từ raw fast scores.
