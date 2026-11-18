# AGR45_METRIC_EFFECT_INTERPRETATION_CORRECTED.md

Phân tích về ý nghĩa cảm nhận (perceptual meaningfulness) và giới hạn của các metric âm thanh (AudioBox/FAD/ViSQOL).

## Các claim kỹ thuật (6 Claims)
1. **Audiobox (PQ/CE):** (Tjandra et al., arXiv:2502.05139v1, §2.1–2.2) - AA-PQ (Production Quality) và CE (Content Enjoyment) là hai trục đánh giá, nhưng cả hai đều có thành phần đánh giá của con người; không hoàn toàn độc lập với judgment.
2. **FAD & Bias:** (Gui et al., arXiv:2311.01616v2, §3.2–3.3) - FAD phụ thuộc vào embedding space và cỡ mẫu; bias có thể khác nhau giữa các models, nhưng không có bằng chứng việc ghép cặp SC203 đã loại bỏ hoàn toàn các bias này.
3. **Metric Limitations:** (ViSQOL Guidelines, Google) - ViSQOL hướng đến việc đánh giá tương đối, cần cấu hình đúng sample rate (48kHz/16kHz) và mono-downmix; không có ngưỡng (threshold) chính xác cho ý nghĩa cảm nhận trên nhạc restoration (3s).
4. **Validation Scope:** (AudioBox, §5.5) - Validation dựa trên human pairwise evaluation riêng biệt, không dùng CI của metric để chứng minh perceptual validity.
5. **Metric Comparison:** (SC203/Methods) - LSD/SDR là các metric vật lý, cần được đánh giá trong bối cảnh chuẩn hóa energy/normalization cụ thể đã ghim, không dùng để kết luận về chất lượng cảm thụ (MOS).
6. **Independence:** (AudioSR Demo, commit: d312fba, `lsd_calculation_pitfall`) - Ví dụ minh họa kỹ thuật tính LSD, không phải kết quả thực nghiệm SC203 hoặc bằng chứng luôn đúng cho mọi scenario.

## SELF_CHECK
1. Đã chỉnh sửa claim 1, 2, 3, 4, 5, 6 theo hướng dẫn (PQ/CE, CI, FAD bias, Threshold)? PASS.
2. Đã dẫn đúng canonical URL/commit/section? PASS.
3. Đã mark UNKNOWN cho các ngưỡng (thresholds) không tìm thấy? PASS.
