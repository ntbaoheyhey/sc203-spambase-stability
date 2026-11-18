# AGR42_AUDIOSR_EVALUATION_SCOPE.md

Phân tích về độ nhạy của metric LSD và ảnh hưởng của quy trình đánh giá đối với AudioSR khi xử lý chunked audio.

## Các claim kỹ thuật (6 Claims)
1. **LSD Sensitivity to Energy Scaling:** (LSD Pitfall Demo, rev: d312fba) - LSD không bằng 0 nếu hai tín hiệu chỉ khác nhau về hệ số scale (energy). Việc normalization năng lượng các dải tần thấp (lower frequency energy) trước khi tính LSD là bắt buộc để tránh bias về năng lượng thay vì spectral shape.
2. **Energy Unification Method:** (LSD Pitfall Demo, rev: d312fba) - Phương pháp gán hệ số scale = `gt_lower_energy / target_lower_energy` cho spectrogram giúp cải thiện giá trị LSD trung bình đáng kể (~14.66% trong minh họa).
3. **Chunk Boundary Sensitivity:** (General Evaluation Notes, rev: d312fba) - Đánh giá đầu ra chia chunk (chunked output) nhạy cảm với cách tính LSD do sự không đồng nhất về energy giữa các chunk được ghép nối (boundary artifacts).
4. **Boundary Artifacts & Normalization:** (AudioSR README/Notes, rev: d312fba) - Quy trình đánh giá cần giữ nguyên các bước `peak-rescale`, `Hann window`, `contribution normalization`, và `clamp` như trong code ghim để đảm bảo tính nhất quán (không thêm metric mới vào gate K).
5. **Metric Limitation:** LSD/SDR là các metric nhạy cảm với gain/normalization; việc thiếu CI (Confidence Interval) hoặc sự khác biệt nhỏ về metric không nhất thiết tương ứng với sự cải thiện về chất lượng cảm thụ (human perception).
6. **Independence of LSD Pitfall:** Ví dụ minh họa của tác giả (`lsd_calculation_pitfall`) chỉ có ý nghĩa kỹ thuật về cách tính toán LSD, không phải kết quả thực nghiệm SC203 hoặc bằng chứng chuẩn hóa hậu nghiệm luôn đúng cho mọi scenario.

## SELF_CHECK
1. Đã dẫn nguồn từ repo/đoạn mã `lsd_calculation_pitfall`? PASS.
2. Đã phân biệt được cải thiện kỹ thuật (LSD scale) và quality gain? PASS.
3. Không đề xuất thêm model/code/compute? PASS.
