# T6 — nhãn vocal/no-vocal

Cập nhật UTC: 2026-11-15T11:17:59.608465+00:00. **1000/1000 nguồn test** và **198/200 nguồn train candidate** đã thu/kiểm hash. T6 chưa DONE khi train cohort cần dùng chưa đủ; candidate pool không phải cohort K1/A cuối.

| Nhãn quy tắc | Test | Train candidate |
|---|---:|---:|
| vocal | 530 | 119 |
| no_vocal | 317 | 57 |
| ambiguous | 153 | 22 |

Rule khóa ở `docs/v24/VOCAL_LABELS.md`, Demucs 4.0.1/htdemucs FP32, shifts=0, overlap=.25. Mỗi job chạy 4 synthetic tests trước separation; tất cả job đã thu PASS. CSV `outputs/v25/vocal_labels.csv` có SHA256 clean/stem, ref riêng tư và provenance theo source. Ambiguous giữ nguyên; đây là nhãn thuật toán để phân tầng, chưa phải ground truth người nghe.

Tổng thời gian GPU được cấp: 2.109247 T4-h; thời gian một GPU thực sự chạy separation: 1.054624 h. Worker hiện chỉ dùng một trong hai T4; không gộp hai cách tính. Audio/stems vẫn ở Kaggle private, Mac chỉ thu metadata.

Đang chờ: không còn job đã gửi đang chờ; tiếp tục hoàn thiện cohort train.
