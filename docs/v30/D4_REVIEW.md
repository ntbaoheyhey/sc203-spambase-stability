# D4 — residual/clipping, kiểm ba claims

2026-11-19T06:33:05.638327+00:00. Nhập SHA `756045783f1141767a8c8b91d67f69df757ca8977142e29d962e5e6983ffc8dc`; mẫu1/2/4. Không dùng SELF_CHECK làm evidence.

| Claim | Kiểm độc lập | Verdict |
|---|---|---|
| 1 | Đại số residual: nếu vocal=v+e thì mixture−vocal=a−e khi mixture=v+a. Nhưng [Demucs README](https://github.com/facebookresearch/demucs/blob/main/README.md), Separating tracks, mô tả two-stems là trộn sau tách đầy đủ; không chứng minh mọi Demucs/UVR mặc định residual. | PARTIAL: chỉ nhận đại số và residual mode cụ thể SC203, bỏ universal implementation claim. |
| 2 | Không có URL/version/line cho phát biểu >1 gây saturation trong mọi STFT model. STFT tự nó tuyến tính, input amplitude>1 không chứng minh model saturation. Diagnostic TRAIN1592523 có C peak0.3395, không mẫu C≥0.999; DC residual là evidence cụ thể. | UNSUPPORTED, không dùng để quy clipping là nguyên nhân resum FAIL. |
| 4 | README vừa mở phần clipping nói output stem có thể cần rescale/clamp và volume relationships bị đổi; không có bằng chứng HTDemucs đặc biệt phase-sensitive với clipping/limiter tại phần dẫn. | UNSUPPORTED theo nguồn A nêu; không biến output clipping handling thành causal input sensitivity. |

Claims3/5/6 không có nguồn cụ thể, chưa nhận; claim7 chỉ nhận identity không là quality evidence; claim8 thiếu provenance nên không thay xác minh. Correction duy nhất1/1 yêu cầu canonical URLs/commit/section và phân biệt input limiter, output normalization, DC denormalization. Không chờ correction để chạy localisation đã khóa; không đổi cohort hoặc gate.
