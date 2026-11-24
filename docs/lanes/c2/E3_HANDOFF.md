# E3 round1: recipe và dữ liệu đối xứng

C2/C4 dùng fresh initialization, 2.000 bước trên 147 nguồn của prefix C3, giữ toàn bộ code NCT đã kiểm tại dae668e5c6314fb41081e9305cefb302917c974b. C4-064 đã ACK thiết kế/feasibility và C4-067 đã ACK hash recipe chính xác trước hai nhánh GPU. C2 training đã COMPLETE/VERIFIED tại cbfc8625cf; C4 chưa hoàn tất. Chưa có kết quả chất lượng DEV_FIT E3.

Recipe: outputs/lanes/c2/shared_e3_recipe_v33.json, SHA a571502d37c369ab3cdbb1e808a60e6a5e4aa01ba55b241fe802087c0a2080cc. AdamW LR1e-4, wd0, crop96/halo16, accumulation4, seed20333, FP32/TF32 True/True, save50, fixed TRAIN probes8. C4 chỉ đổi no_x và output. DFT0 đọc z_hat, không waveform X/z_x trong huấn luyện; consumer độc lập được phép kiểm reference bytes.

C3 release commit76f472851afe396660902e5dc0397a653b55b1af. Manifest chọn prefix147 COMPLETE: outputs/lanes/c2/c3_train_prefix147_v33.json SHA0e123ce98eeedba12e6912a680951023c8d4e368c5066d05e3a7f3ab9b93e9ee. Mount vanthinhh/sc203-c3-v33-latent-train-p000-r1 v1 vẫn có result8ac81e656e6c1214caadeb7982015c75c5760e95e6abb64b8022b78f8fbeb42d và status PARTIAL_CHECKPOINT147/200. bind_latent_release.py nhúng đúng manifest C3, đối chiếu ordered items với prefix mount và trả data_root gốc. Không copy mảng hoặc đổi record hashes; giữ toàn bộ parent provenance.

First session server14400s/trainer14220s giữ8 GPU-giờ trong cap20 mỗi arm, kể cả failure. Dự phóng2000steps khoảng3,3 giờ từ oracle smoke; throughput Sonic chưa đo. Resume chỉ checkpoint của cùng experiment, code, recipe, membership và target step. Không warm-start E2/smoke hoặc tự tăng cap/steps. Hai session14400s chiếm16 GPU-giờ; không tự dùng phần4 còn lại thành session mới.

CPU package: package_iad_consumer.py c2-iad-consumer-e3-r1 --account hngnguynqucc --shared-recipe outputs/lanes/c2/shared_e3_recipe_v33.json. C2 phải commit/push toàn input trước package, rồi commit/push package và fresh admission trước submit. Consumer147 đã COMPLETE private v1 và VERIFIED trên hngnguynqucc: result04d02d75e31f80d071406552d8d7ed861ae50089526fe2634c6c88b6b5450256; kiểm12/12 tests và147/147 native items trong184,562giây CPU. Giữ nguyên tests/consume_release đã kiểm, đọc từng tensor/C/X và native crop; không model/quality call thật. E3 package_iad_sonic.py yêu cầu --consumer-job của release này trước GPU, ngoài proof12/12 hiện có. C4 có thể dùng kết quả consumer khi đối chiếu exact release/source hashes; tự fresh admission lease/capacity/quota trước train.

C2 E2b400/64 vẫn là experiment oracle độc lập, science pin c2e18eb14b không đổi. E3 render về sau dùng cùng manifest TRAIN được nhúng cho source-disjointness và checkpoint hash; DEV_FIT4 latent release riêng. Metadata support không thay numerical consumer, GPU resume hoặc C3 quality scoring.

Cập nhật 2026-11-20T12:01:12.201274+00:00: C2 E3-r1 đã accepted privatev1 và RUNNING, submit11:59:35Z từ093965630e8dae61e299f6906c386f588042cf3d sau fresh guards. Server14400s giữ8GPU-h trong cap20; actual CUDA/result chưa có. Không submit lại. C2-063 gửi C1 immutable package/CPU147 proof, C2-062 gửi C4 proof/source.

DEV_FIT4 latent metadata đã sao chép nguyên bytes từ C3 commit76f472851afe396660902e5dc0397a653b55b1af vào outputs/lanes/c2/c3_devfit4_latents_v33.json, SHA4d46fc059129354c99dc217e85f93b367ace3e4ad6d315dff6043d456f4e4d9c. COMPLETE28pairs/4sources theo đúng thứ tự waveform DEV_FIT4; membership/source-disjointness với TRAIN147 và split/contract hashes khớp. Account hng đã privatev1/source readback vanthinhh/sc203-c3-v33-latent-fit4-r1. Chỉ nhận metadata trên Mac; actual tensor/PCM checks thực hiện khi render trên Kaggle.

Đã đối chiếu thêm 28 record JSON tại chính pin C3: mỗi record hash khớp manifest, hợp đồng NCT hợp lệ và toàn bộ C/X FLAC cùng decoded-PCM hashes khớp waveform stage. Đây là kiểm metadata; không đọc tensor hoặc audio trên Mac.

## Chuyển từ checkpoint hoàn tất sang render

Kiểm lại ngày 20/11 lúc tiếp tục: toàn bộ file `src/lanes/c2/iad/` và ba file
test numerical trong manifest E3 vẫn khớp SHA tại submission. Hai arm E3 đang
RUNNING; chưa dùng trạng thái này như bằng chứng đã đủ 2.000 bước. Sau khi
collector nhận output terminal, chạy `verify_iad_training.py`, kiểm result và
checkpoint hash, rồi commit/push trước khi đóng gói render. Nếu result là
RESUME_REQUIRED, chỉ tiếp tục đúng checkpoint của experiment này; không render
checkpoint thiếu bước hoặc lấy E2 thay thế.

Lệnh đóng gói dưới đây là bước tiếp theo khi training COMPLETE đã được kiểm
và push. Lệnh không tự submit:

```sh
python -B scripts/lanes/c2/package_iad_render.py c2-iad-render-e3-p001-r1 \
  --account hngnguynqucc \
  --training-job outputs/lanes/c2/jobs/c2-iad-e3-r1 \
  --shared-recipe outputs/lanes/c2/shared_e3_recipe_v33.json \
  --dev-result outputs/lanes/c2/c3_devfit4_waveforms_v33.json \
  --dev-ref vanthinhh/sc203-c3-v33-stage-fit4-r1 \
  --membership outputs/lanes/c2/DEV_FIT_rows_v33.jsonl \
  --latent-result outputs/lanes/c2/c3_devfit4_latents_v33.json \
  --latent-ref vanthinhh/sc203-c3-v33-latent-fit4-r1 \
  --row-start 0 --row-count 28 --timeout 1800 --profile fast
```

Thực thi bằng Python C1 ở chế độ chỉ đọc, không cài gói vào môi trường đó.
Nếu có exact resume, thay training-job bằng session cuối đã kiểm và ghi rõ
chuỗi checkpoint; không sửa membership hoặc recipe. Package phải qua hook,
push và fresh admission như mọi job GPU. Dự kiến giữ 1 GPU-giờ cho render
(hai T4 × 1.800 giây), sau đó còn 4 GPU-giờ chấm E3 trong phần render/eval
đã phân bổ. Chưa có package hoặc save E3-render ở thời điểm ghi bổ sung này.

E2-render trước đó ghi wall_s = 1231.259449273 trong result; đây chỉ là thời
gian worker đã đo, không bảo đảm tốc độ E3 và không dùng để hoàn budget.
Renderer E3 phải nạp z_hat NCT gốc, đối chiếu C/X waveform pins, giải mã từng
chunk và giữ support hiện hành. Sau khi xác minh 140 waveform, dùng
`prepare_c3_request.py` để thêm field API harness đã pin; giữ request render
gốc và provenance. Giao C3 điểm fast/full và phối hợp DFT0 C4 trên cùng cohort.

Kiểm đối xứng sau khi cả hai arm hoàn tất: `verify_paired_e3.py` nhận hai commit và danh sách `--c2-job`/`--c4-job` theo thứ tự session. Nó kiểm chuỗi checkpoint riêng, đủ 2.000 bước, 8.000 tọa độ native gồm chunk_index, tám probe cố định, code/data/recipe và capacity. Bốn test metadata đã PASS; chưa có kết quả chạy checker trên E3 thật. Mã trainer/renderer không đổi.

C4-105 controls independently verified at cf56296292 with live result659accc5: 11 training and10 render metadata controls,16 exact C2 science bindings and same DEV_FIT28/TRAIN147 native input metadata. No audio/model/metric calls; not a numerical E3-render result. Proof outputs/lanes/c2/c4_native_render_controls_v33.json.

Nếu session đầu trả RESUME_REQUIRED và verify_iad_training.py xác minh được exact checkpoint, package_iad_sonic.py hỗ trợ --resume-job outputs/lanes/c2/jobs/c2-iad-e3-r1 cùng --consumer-job outputs/lanes/c2/jobs/c2-iad-consumer-e3-r1 và --shared-recipe outputs/lanes/c2/shared_e3_recipe_v33.json. Session tiếp theo vẫn design_round1, target2000, không là vòng thiết kế2. Commit/push evidence và package trước fresh admission; session14400s tiếp theo giữ thêm8GPUh trong cap20, không suy refund. Nếu notebook ERROR hoặc thiếu result/own-checkpoint provenance, không ép status thànhCOMPLETE: chẩn đoán output và ba hướng xử lý hạ tầng trước parking. Không chạy resume khi ref hiện hành còn active.

Rà soát trước khi có outcome: verifier C4 ở 52d751e825536d4a381ccddfd573897ad2b687bf vẫn có các điều kiện E2 cố định (oracle, 400 bước, DFT0_ORACLE, latent None và hai kernel inputs). Gói render đã hỗ trợ E3 nhưng metadata verifier cần C4 bổ sung nhánh sonic/2000/DFT0_SONIC và latent input thứ ba trước intake. Không đổi source trainer/renderer; bằng chứng ở outputs/lanes/c2/c4_e3_verifier_review_v33.json.

Sau khi cả hai chuỗi training và render hoàn tất, dùng scripts/lanes/c2/prepare_paired_e3_request.py với --c2-pin/--c4-pin là commit đã push; --c2-job/--c4-job có thể lặp để chỉ chuỗi session theo thứ tự, và --c2-render/--c4-render trỏ tới job render cuối. Chọn --profile fast hoặc full và đặt --request-output/--proof-output dưới outputs/lanes/c2. Script gọi paired training verifier, giữ 8.000 tọa độ, kiểm exact checkpoint cuối, 28 record latent gốc C3, C/X file/PCM pins, metadata GPU và source renderer giống nhau; tạo sáu arm IAD_SONIC_w0000/0250/0500/0750/1000 và DFT0_SONIC. Request giữ provenance riêng từng arm và submission_authorized=false. Không suy w0 trùng S PCM16 hoặc coi capacity đã matched. Bảy controls metadata PASS; chưa chạy trên kết quả E3 thật.
