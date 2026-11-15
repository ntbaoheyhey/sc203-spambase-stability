# T6 — nhãn vocal/no-vocal

Cập nhật UTC: 2026-11-15T09:44:39.428467+00:00. **1000/1000 nguồn test**, 5/5 job đã thu và kiểm hash. T6 chưa DONE: còn train sources và mọi job chưa hoàn tất.

| Nhãn quy tắc | Số nguồn |
|---|---:|
| vocal | 530 |
| no_vocal | 317 |
| ambiguous | 153 |

Rule khóa ở `docs/v24/VOCAL_LABELS.md`, Demucs 4.0.1/htdemucs FP32, shifts=0, overlap=.25. Mỗi job chạy 4 synthetic tests trước separation; tất cả job đã thu PASS. CSV `outputs/v25/vocal_labels.csv` có SHA256 clean/stem, ref riêng tư và provenance theo source. Ambiguous giữ nguyên; đây là nhãn thuật toán để phân tầng, chưa phải ground truth người nghe.

Tổng thời gian GPU được cấp: 1.752129 T4-h; thời gian một GPU thực sự chạy separation: 0.876064 h. Worker hiện chỉ dùng một trong hai T4; không gộp hai cách tính. Audio/stems vẫn ở Kaggle private, Mac chỉ thu metadata.

Đang chờ: không còn job test; tiếp tục cohort train.
