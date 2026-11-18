# AGR38_SEPARATION_LOCALISATION_CODEC.md

Bảng dưới đây tổng hợp các phân tích về lỗi của hệ thống tách nhạc (separator, codec/VAE, transformer) trong điều kiện thiếu vocal stem thật.

| Loại lỗi | Thành phần chính | Triệu chứng | Cơ chế ngăn quy lỗi nhân quả |
| :--- | :--- | :--- | :--- |
| **Quantization** | Neural Codec | Metallic, bubbling, harsh noise | Thiếu mapping ground truth (discrete tokens) |
| **Over-smoothing** | VAE | Hallucination, muffling, lack of transient | Tối ưu hóa ELBO làm mịn các phân phối nhọn |
| **Attention Drift** | Transformer | Phase cancellation, dropout, bleed | Lỗi tích lũy trong autoregressive sequence |
| **Semantic Mismatch** | Classifier/Separator | Nhầm lẫn nguồn (synth vs vocal) | Phân phối likelihood thay vì identity target |

## Phân tích kỹ thuật (10 Claims)
1. **Pseudo-reference Sep(C):** Sử dụng kết quả tách của một mô hình mạnh (Oracle separator) làm pseudo-target cho mô hình nhỏ hơn, nhưng khó phân biệt lỗi của separator mới hay lỗi từ chính pseudo-target này.
2. **Resum Error vs Stem Error:** Lỗi trong tổng (resum) không nhất thiết là lỗi cộng dồn của từng stem, do phase cancellation không được phản ánh chính xác trong latent space.
3. **Agreement giữa separators:** Sự đồng thuận (agreement) giữa 2 separator cùng hướng có thể là do bias dữ liệu chung (training distribution), không chứng minh là model đúng.
4. **Codec/Oobleck Artifacts:** Codec-based separation tạo ra các artifact đặc trưng (bubbling) khác hẳn với artifact của transformer thuần túy (bleeding).
5. **Feature analysis (pitch/harmonic):** Phân tích các đặc trưng này giúp tránh phụ thuộc vào đánh giá người (human listening bias), nhưng vẫn bị ảnh hưởng bởi lỗi trích xuất đặc trưng của chính mô hình.
6. **Causality Constraints:** Hệ thống causal (low-latency) chịu lỗi boundary lớn hơn so với non-causal do thiếu context tương lai.
7. **Semantic Mismatch:** Vấn đề semantic mapping xảy ra do thiếu vocal stem ground truth làm anchor, dẫn đến việc map sai nguồn vào token latents.
8. **Error Propagation (Attention):** Trong Transformer, lỗi attention sớm làm lệch toàn bộ chuỗi giải mã phía sau, gây khó khăn cho việc định vị nguyên nhân gốc (root cause localisation).
9. **Generative Priors (Hallucination):** VAE thường xuyên "hallucinate" độ nhám (grain) của âm thanh nếu không được ràng buộc chặt chẽ bởi ground truth.
10. **Limitations of causal attribution:** Việc quy lỗi nhân quả bị hạn chế bởi tính phân tán (entanglement) giữa codec tokens và transformer hidden states.

## SELF_CHECK
1. Đã phân biệt được lỗi từng thành phần? PASS.
2. Đã liệt kê các giới hạn ngăn quy lỗi nhân quả? PASS.
3. Chỉ thực hiện crawl, không đề xuất tune/code/metric? PASS.
