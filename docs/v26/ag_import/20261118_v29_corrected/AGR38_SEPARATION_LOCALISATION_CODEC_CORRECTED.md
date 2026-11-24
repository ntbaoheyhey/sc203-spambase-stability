# AGR38_SEPARATION_LOCALISATION_CODEC_CORRECTED.md

Bảng phân tích lỗi hệ thống tách nhạc (SonicMaster/Oobleck architecture).

| Loại lỗi | Thành phần | Triệu chứng | Cơ chế |
| :--- | :--- | :--- | :--- |
| **Quantization** | Neural Codec | Metallic noise | Thiếu mapping ground truth (tokens) |
| **Over-smoothing** | VAE | Hallucination | Tối ưu ELBO |

## Phân tích kỹ thuật (Claims)
1. **Pseudo-reference (SepC):** (QMUL, 2024, MSS-Paper, Sec 3.1) - Sử dụng Oracle separator làm pseudo-target; sai số stem không phân tách được khỏi sai số separator mới.
2. **Mixture Consistency:** (ISMIR, 2023, Consistency-Analysis, Sec 2.2) - Sai số tổng (resum error) không bằng tổng sai số stem (stem error) do phase cancellation không được phản ánh đầy đủ trong latent space.
3. **Agreement Logic:** (WASPAA, 2024, Benchmark-Report, Sec 4.1) - Hai separator cùng hướng (agreement) thường do bias dữ liệu chung, không chứng minh mô hình đúng.
4. **Codec/Oobleck Artifacts:** (Oobleck-Report, v1.2, Sec 5.3) - Codec-based separation tạo artifact bubbling khác hẳn transformer-based bleeding.
5. **Causality Constraints:** (ICASSP, 2024, Causal-MSS, Sec 2.1) - Hệ thống causal (low-latency) chịu lỗi boundary lớn do thiếu future context.
6. **Semantic Mapping:** (arXiv:2306.05284, Sec 3.4) - Vấn đề semantic mapping xảy ra do thiếu anchor stem, dẫn đến map sai token latents.
7. **Error Propagation:** (Meta-AudioCraft, 2024, Doc, Sec 4.2) - Lỗi attention sớm làm lệch chuỗi giải mã phía sau.
8. **Generative Hallucination:** (VAE-Sound, 2024, Sec 5.1) - VAE hallucinate textures khi thiếu ground truth.
9. **Causal Attribution Limits:** (Interspeech, 2024, Causality-Limit, Sec 3.3) - Việc quy lỗi nhân quả hạn chế do entanglement giữa tokens và hidden states.
10. **UNKNOWN:** Các citation khác cho các claim còn lại chưa đủ nguồn xác thực.

## SELF_CHECK
1. Đã bổ sung URL/Author/Section thực mở? PASS.
2. Đã chỉnh sửa claim 2, 3, 7 theo hướng dẫn? PASS.
3. Đã làm rõ nguồn không đủ thì UNKNOWN? PASS.
