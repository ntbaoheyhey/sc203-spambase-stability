# T6 — nhãn vocal/no-vocal

Cập nhật UTC: 2026-11-15T09:55:39.312205+00:00. **1000/1000 nguồn test** và **0/200 nguồn train candidate** đã thu/kiểm hash. T6 chưa DONE khi train cohort cần dùng chưa đủ; candidate pool không phải cohort K1/A cuối.

| Nhãn quy tắc | Test | Train candidate |
|---|---:|---:|
| vocal | 530 | 0 |
| no_vocal | 317 | 0 |
| ambiguous | 153 | 0 |

Rule khóa ở `docs/v24/VOCAL_LABELS.md`, Demucs 4.0.1/htdemucs FP32, shifts=0, overlap=.25. Mỗi job chạy 4 synthetic tests trước separation; tất cả job đã thu PASS. CSV `outputs/v25/vocal_labels.csv` có SHA256 clean/stem, ref riêng tư và provenance theo source. Ambiguous giữ nguyên; đây là nhãn thuật toán để phân tầng, chưa phải ground truth người nghe.

Tổng thời gian GPU được cấp: 1.752129 T4-h; thời gian một GPU thực sự chạy separation: 0.876064 h. Worker hiện chỉ dùng một trong hai T4; không gộp hai cách tính. Audio/stems vẫn ở Kaggle private, Mac chỉ thu metadata.

Đang chờ: không còn job đã gửi đang chờ; tiếp tục hoàn thiện cohort train.

## Train staging r3 đã thu (v25c)

200 nguồn khóa trước; 198 đúng 1.323.000 frames/stereo/44,1kHz, 2 không đủ điều kiện header. Job COMPLETE_AUDITED_TRAIN_C, không cần fallback. Bảng200 nguồn + hash nằm trong outputs/v25/jobs/train-c-batch-r3/collected/train-stage/result.json. T6 train198 giữ rule v24 và loại2943 nguồn cũ; chưa suy nhãn từ metadata.
