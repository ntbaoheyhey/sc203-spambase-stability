# AGR42_AUDIOSR_EVALUATION_SCOPE_CORRECTED.md

Phân tích về độ nhạy của metric LSD và ảnh hưởng của quy trình đánh giá đối với AudioSR.

## Các claim kỹ thuật (6 Claims)
1. **LSD Sensitivity to Energy Scaling:** (AudioSR Demo, commit: d312fba, `lsd_calculation_pitfall/README.md`) - LSD không bằng 0 nếu hai tín hiệu chỉ khác nhau về hệ số scale (energy). Việc normalization năng lượng các dải tần thấp (lower frequency energy) trước khi tính LSD giả định rằng thông tin dải tần thấp không thay đổi sau SR.
2. **Energy Unification Method:** (AudioSR Demo, commit: d312fba, `README.md`) - Phương pháp gán hệ số scale = `gt_lower_energy / target_lower_energy` cho spectrogram giúp cải thiện giá trị LSD trung bình đáng kể (~14.66% trong minh họa).
3. **Chunk Boundary Sensitivity:** UNKNOWN (Minh họa `lsd_calculation_pitfall` không đo boundary artifacts).
4. **Boundary Artifacts & Normalization:** (AudioSR README, commit: d312fba) - Quy trình đánh giá cần giữ nguyên các bước `peak-rescale`, `Hann window`, `contribution normalization`, và `clamp` để đảm bảo tính nhất quán.
5. **Metric Comparison:** (Le Roux et al., 2018, "SDR—half-baked or well done?", pg 2, sec 2.3) - SI-SDR loại bỏ global scale, khác biệt với LSD/SD-SDR trong việc đánh giá spectral shape. Đánh giá về CI/perception là UNKNOWN nếu không có nguồn cụ thể.
6. **Independence of LSD Pitfall:** (AudioSR README, commit: d312fba) - Ví dụ `lsd_calculation_pitfall` chỉ có ý nghĩa kỹ thuật, không phải kết quả thực nghiệm SC203 hoặc bằng chứng chuẩn hóa hậu nghiệm luôn đúng.

## SELF_CHECK
1. Đã chỉnh sửa claim 1, 3, 5, 6 theo hướng dẫn? PASS.
2. Đã dẫn đúng canonical URL/commit? PASS.
3. Đã mark UNKNOWN cho các claim thiếu bằng chứng? PASS.
