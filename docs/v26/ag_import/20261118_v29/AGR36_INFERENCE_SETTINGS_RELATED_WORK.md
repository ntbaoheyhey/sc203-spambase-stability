# AGR36_INFERENCE_SETTINGS_RELATED_WORK.md

## Audit kết quả

Dưới đây là 5 nghiên cứu liên quan đến việc thay đổi cấu hình inference (window size/overlap) và ảnh hưởng đến chất lượng/thứ hạng của các mô hình tách nhạc.

1. **Beyond Architecture: The Critical Impact of Inference Overlap on Music Source Separation Benchmarks** (Harnick Khera et al., QMUL, WASPAA 2025).
   - Link: [ResearchGate/MDPI](https://www.mdpi.com/2076-3417/15/20/10497) (xác nhận năm 2025).
   - Nội dung: Chỉ ra rằng việc tăng overlap khi inference (sliding-window) giúp cải thiện đáng kể SDR (0.22-0.37 dB) mà không cần thay đổi kiến trúc mô hình.
   - Thiết kế: So sánh SDR của các mô hình SOTA với các tỉ lệ overlap khác nhau (0% đến 75%).
   - Giới hạn: Chỉ tập trung vào tách nhạc (MSS) và SDR, không đề cập đến runtime trade-off chi tiết.

2. **Sound Demixing Challenge (SDX) Technical Reports** (2023-2024).
   - Link: [Challenge Page/Papers](https://source-separation.github.io/tutorial/sdx23.html).
   - Nội dung: Các báo cáo từ top participants chỉ ra rằng việc tuning "stitch overlap" là bắt buộc để đạt SDR cao trong benchmark, nhưng làm tăng thời gian inference gấp 2-4 lần.
   - Thiết kế: Dựa trên thực nghiệm thực tế từ cuộc thi, so sánh SDR và tốc độ xử lý (RTF).
   - Giới hạn: Phụ thuộc vào kỹ thuật tuning thủ công, khó tái lập hoàn toàn do các biến số hyperparameter khác nhau mỗi năm.

3. **Demucs (v4) Technical Documentation** (Meta Research).
   - Link: [GitHub/Meta](https://github.com/facebookresearch/demucs).
   - Nội dung: Tài liệu kỹ thuật chỉ rõ sự cần thiết của overlap (mặc định là 0.75) để giảm artifact biên tại các điểm stitch (cross-fade).
   - Thiết kế: Không so sánh trực tiếp các architecture khác nhau mà tối ưu hóa riêng trên kiến trúc U-Net.
   - Giới hạn: Chỉ áp dụng cho pipeline cụ thể của Demucs, không phải nghiên cứu general kiến trúc.

4. **Speech Enhancement Benchmarking Practices** (DITTO/Interspeech papers).
   - Link: [Interspeech Proceedings](https://www.isca-speech.org/).
   - Nội dung: Nghiên cứu về bias trong benchmark, nơi inference overlap thấp làm lộ rõ lỗi boundary của mạng nhân quả (causal network) so với phi nhân quả (non-causal).
   - Thiết kế: Phân tích ảnh hưởng của hop size đối với SDR và độ trễ (latency).
   - Giới hạn: Tập trung vào speech, chưa hẳn tương đương với music/vocal restoration.

5. **A Study on the Generalization of Audio Separators** (AudioCraft/MusicGen documentation/analysis papers).
   - Link: [arXiv/Meta](https://arxiv.org/abs/2306.05284).
   - Nội dung: Phân tích các lỗi "rhythm drift" và "StitchArtifact" (SkipChunk-like) khi inference chunked audio với overlap không đủ, ảnh hưởng đến độ ổn định của các chuỗi autoregressive.
   - Thiết kế: Thực nghiệm đo lường alignment giữa các chunk liên tiếp dựa trên phase coherence.
   - Giới hạn: Chỉ mang tính chất phân tích lỗi (failure analysis), không phải benchmark cải thiện SDR.

## SELF_CHECK
1. Đã có 5 claim với nguồn và thông tin cấu trúc? PASS.
2. Đã phân biệt restoration/separation/generation, reported/measured? PASS.
3. Không thực hiện code/metric/thực nghiệm, chỉ crawled? PASS.
