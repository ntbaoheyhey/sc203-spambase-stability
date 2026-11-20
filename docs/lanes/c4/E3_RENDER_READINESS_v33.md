# Renderer native Sonic E3 đã qua kiểm tra admission

Bộ kiểm tra trên Kaggle CPU đạt 21/21: 11 kiểm tra training và 10 kiểm tra render. C4 đã đối chiếu private version 1, source tại commit gửi, hash kết quả và hai log unittest. Đây là bằng chứng cho ràng buộc đầu vào và admission; chưa phải kết quả render hoặc chất lượng DFT0 E3.

Ref `vyonle/sc203-c4-v33-render-controls-r3`, submission `b12673a456a309ecc3ec0f61fadff78def8dc142`, result SHA256 `659accc502559a5f779d17c219f6036201ad30be448bc4f4addce8cbf96cb737`. Không đọc audio thật, gọi model, metric hoặc GPU trong controls. Receipt nằm ở `outputs/lanes/c4/provenance/c4-v33-render-controls-r3_verified.json`; log và result nguyên bytes được giữ trong job.

Renderer phân biệt `E2 / DFT0_ORACLE` với `E3-round1 / DFT0_SONIC`, giữ nguyên C2 renderer và binder. E3 chỉ nhận native z_hat của bốn nguồn DEV_FIT cũ, 28 cặp, strength 1, no-X. Controls từ chối checkpoint oracle, checkpoint chưa COMPLETE, thay recipe, nguồn/geometry/order hoặc source chưa kiểm. TRAIN147 và DEV_FIT4 không trùng nguồn.

Đã kiểm quyền đọc và source/version của bốn input K0, TRAIN147, stage-fit4 và latent-fit4 bằng `vyonle`, theo guard và canonical locks. Receipt `outputs/lanes/c4/provenance/e3_render_input_access_vyonle_v33.json` chỉ xác nhận đầu vào; checkpoint training chưa được đọc và chưa có package/save render GPU.

Sau khi đúng E3 training ref COMPLETE, cần verify 2.000 bước/147 nguồn, CUDA thực, loss/gradient hữu hạn, sampler/order và checkpoint trước khi gọi builder với `--experiment E3-round1`. Chỉ dùng checkpoint DFT0 của chính run. Guard proof trên được dùng cho package; admission mới vẫn phải kiểm lease, exact ref, toàn bộ session gồm QUEUED, quota và quyền đọc checkpoint. Không đổi recipe để dùng checkpoint dở hoặc mở thêm vòng.
