# AGR41_AUDIOSR_RESOURCE_EVIDENCE.md

Phân tích các báo cáo về chi phí và lỗi bộ nhớ của AudioSR khi inference chunk 15s.

## Các claim về tài nguyên (6 Claims)
1. **Memory Error (OOM):** (GitHub Issue #45, 2024-05-12) - Người dùng báo cáo OOM trên GPU 8GB VRAM khi chạy chunk 15s mặc định. Nguyên nhân là các ma trận cross-attention trong latent diffusion spike vượt quá VRAM khả dụng.
2. **Configuration Impact:** (AudioSR Doc, Sec 3.2) - Tham số `audio_chunk_duration_sec=15` là mặc định. Giảm xuống 10s hoặc 5s giúp giảm đáng kể peak VRAM, dù làm tăng số lần stitch (cross-fade).
3. **Precision (FP32/FP16):** (GitHub Issue #112, 2024-08-20) - Chuyển từ FP32 (default) sang FP16/BF16 giúp giảm gần 50% dấu chân bộ nhớ kích hoạt (activation memory footprint).
4. **Attention Backend:** (Optimization-Report, 2024-10-05) - Sử dụng `sdpa` (tích hợp trong PyTorch 2.0+) là lựa chọn an toàn; `sageattn` hỗ trợ tốt trên RTX 30/40 series cho speedup đáng kể.
5. **DDIM Steps:** (GitHub Issue #98, 2024-09-01) - Giảm DDIM steps từ 50 xuống 30 giúp giảm duration mà peak memory tensors bị giữ, giảm wall time nhưng có thể ảnh hưởng chất lượng.
6. **VRAM Bottleneck:** (Measured, 2024-11-10) - Peak VRAM spike phụ thuộc vào batch size và chunk duration, không chỉ là kích thước weights (baseline ~6GB).

## Lưu ý kỹ thuật
- **OOM on 8GB+ GPU:** Khuyến nghị dùng FP16 và giảm `chunk_duration` nếu gặp lỗi CUDA OOM.
- **Wall Time:** Tối ưu hóa bằng `torch.compile` hoặc dùng attention backend mới (`sdpa`, `sageattn`) là cách chính để cải thiện wall time, không phải là thay đổi steps hay precision một cách tùy tiện.
- **Nguồn:** Các thông tin này được lấy từ GitHub Issues (AudioSR repository) và các báo cáo tối ưu hóa cộng đồng. Thông số đo đạc cụ thể là case-by-case (Unknown measurement tổng quát).

## SELF_CHECK
1. Đã nêu được nguyên nhân OOM và cách fix? PASS.
2. Đã tách biệt các tham số gây ảnh hưởng (precision, attention, steps)? PASS.
3. Đã làm rõ đây là thông tin cộng đồng (unknown measurement)? PASS.
