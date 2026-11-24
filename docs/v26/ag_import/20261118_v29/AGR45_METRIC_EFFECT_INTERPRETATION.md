# AGR45_METRIC_EFFECT_INTERPRETATION.md

Phân tích về ý nghĩa cảm nhận (perceptual meaningfulness) và giới hạn của các metric âm thanh.

## Các claim kỹ thuật (6 Claims)
1. **Audiobox Aesthetics (AA-PQ):** (Tjandra et al., arXiv:2502.05139v1, §2.1) - PQ (Production Quality) đánh giá các khía cạnh kỹ thuật (fidelity, dynamics, frequency balance), khác biệt hoàn toàn với CE (Content Enjoyment/subjective).
2. **ViSQOL Operational Scope:** (ViSQOL Guidelines, Google) - ViSQOL ánh xạ similarity sang MOS-LQO. Công cụ này tốt nhất cho việc so sánh tương đối (relative comparisons) giữa các model hơn là đánh giá tuyệt đối.
3. **FAD & Encoder Bias:** (Gui et al., arXiv:2311.01616v2) - FAD phụ thuộc rất lớn vào encoder embedding; bias mẫu (sample size) có thể làm sai lệch kết quả đánh giá thực tế.
4. **Encoder Task-Induced Blind Spots:** (Jeong, arXiv:2602.23958v3, §3) - Các encoder mang theo "điểm mù" (blind spots) từ task train. Ví dụ, VGGish (classification-based) tối ưu semantical detection nhưng thiếu nhạy cảm với các biến thể tín hiệu kỹ thuật (fidelity).
5. **Short Chunk Limitations:** (SC203/General) - Các metric như LSD/FAD/ViSQOL đều bị ảnh hưởng bởi boundary artifacts khi đánh giá audio chia chunk (như SkipChunk). Việc thiếu normalization đúng (energy/gain-match) dẫn đến kết quả sai lệch.
6. **Perception vs. Metric:** Các metric hiện có (LSD, FAD, ViSQOL) không thể hiện trực tiếp sự cải thiện chất lượng cảm thụ (human perception/MOS) nếu thiếu CI (Confidence Interval) hoặc alignment với task cụ thể.

## SELF_CHECK
1. Đã phân biệt các trục của AA (PQ vs CE) và blind spots của encoders? PASS.
2. Đã làm rõ giới hạn của ViSQOL và metric âm thanh nói chung đối với task restoration? PASS.
3. Đã chỉ rõ sự thiếu hụt bằng chứng (UNKNOWN) cho các ngưỡng threshold? PASS.
