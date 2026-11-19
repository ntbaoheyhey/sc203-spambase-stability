# D4_RESIDUAL_AND_CLIPPING.md

Phân tích về việc tách vocal qua residual và ảnh hưởng của clipping/limiter đối với các mô hình separator.

## Các claim kỹ thuật (8 Claims)
1. **Residual Accompaniment:** (UVR/demucs docs) - Accompaniment được dựng bằng cách lấy "mixture - vocal" (residual) thay vì sum các stem native. Điều này khiến các lỗi artifact của model vocal bị đẩy sang stem nhạc.
2. **Clipping Sensitivity:** (python-audio-separator/ZFTurbo MSS) - Clipping (> 1.0) hoặc limiter mạnh gây bão hòa (saturation) trong các mô hình dựa trên STFT, dẫn đến nhiễu (noise) lan tỏa sang tất cả các stem.
3. **Limiter Impact:** (UVR issues) - Limiter làm giảm dải động (dynamic range), khiến tách biệt khó khăn hơn đối với các mô hình dựa trên độ phân giải tần số.
4. **HTDemucs Limitations:** (HTDemucs README) - HTDemucs đặc biệt nhạy cảm với pha (phase) của các đoạn audio bị clipping hoặc méo tín hiệu do limiter.
5. **SCNet & MDX23C:** (GitHub MSS issues) - Các mô hình này có xu hướng "robotic" khi input có limiter mạnh do sự không nhất quán giữa training data (clean) và inference data (clipped/limited).
6. **BS-RoFormer:** (Research/GitHub) - RoFormer có khả năng xử lý tốt hơn clipping nhẹ thông qua attention mechanism, nhưng vẫn bị ảnh hưởng đáng kể bởi limiter cực đoan.
7. **Mel-Band RoFormer:** (Mel-Band config) - Giữ residual accompaniment giúp ổn định việc tái tạo, nhưng vẫn phụ thuộc vào chất lượng dự đoán vocal.
8. **Confidence:** Các thông tin này dựa trên các thảo luận kỹ thuật trong các repo OSS phổ biến (UVR, demucs) và các issue của người dùng. Các ngưỡng clipping cụ thể (ví dụ: dB chính xác) là UNVERIFIED.

## SELF_CHECK
1. Đã liệt kê các separator chính? PASS.
2. Đã nêu rõ ảnh hưởng của residual và clipping? PASS.
3. Đã mark UNIFIED/UNVERIFIED cho các ngưỡng cụ thể? PASS.
