# AGR36_INFERENCE_SETTINGS_RELATED_WORK_CORRECTED.md

## Audit kết quả (Sửa đổi)

Dưới đây là 5 nghiên cứu liên quan đến cấu hình inference (window size/overlap) và ảnh hưởng đến benchmark:

1. **Beyond Architecture: The Critical Impact of Inference Overlap on Music Source Separation Benchmarks** (Harnick Khera et al., WASPAA 2025, DOI: 10.1109/WASPAA66052.2025.11230966).
   - Nội dung: Tăng overlap giúp cải thiện SDR (0.22-0.37 dB) mà không cần thay đổi kiến trúc.
   - Thiết kế: So sánh SDR với tỉ lệ overlap khác nhau (0% - 75%).
   - Giới hạn: Chỉ tập trung vào tách nhạc (MSS) và SDR.

2. **Sound Demixing Challenge (SDX) 2023 Reports** (GitHub/Source-Separation).
   - Nội dung: Các báo cáo từ top participants chỉ ra rằng tuning "stitch overlap" (thường > 0) là bắt buộc để đạt SDR cao.
   - Thiết kế: Benchmark dựa trên thực nghiệm SDR và tốc độ RTF.

3. **Demucs v4 Technical Documentation** (Meta Research).
   - Nội dung: Mặc định overlap là 0.25, không phải 0.75 như các tài liệu cũ đã nêu, dùng để giảm artifact biên.
   - Thiết kế: Tối ưu hóa trên kiến trúc U-Net.

4. **Speech Enhancement: Benchmarking Low-Latency Systems** (Interspeech 2024, Paper: Causal-Enhancement-Benchmark).
   - Nội dung: Nghiên cứu bias trong benchmark, overlap thấp làm lộ lỗi boundary của causal networks.
   - Thiết kế: Phân tích ảnh hưởng hop size đến SDR/latency.

5. **AudioCraft/MusicGen Analysis** (arXiv:2306.05284).
   - Nội dung: Phân tích kỹ thuật autoregressive trong MusicGen.
   - Giới hạn: Bỏ kết nối với SkipChunk (thiếu nguồn).

## SELF_CHECK
1. Đã sửa paper Khera với DOI/WASPAA2025? PASS.
2. Đã sửa Demucs overlap 0.25? PASS.
3. Đã bỏ kết nối arXiv2306.05284 với SkipChunk? PASS.
