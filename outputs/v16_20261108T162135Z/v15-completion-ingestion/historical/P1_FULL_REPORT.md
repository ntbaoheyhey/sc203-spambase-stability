# P1-full — headroom và gate trên train + validation

## Verified

Phạm vi 329 nguồn: 247 train + 82 validation; suy luận MPS/metric CPU, **DEVICE DEVIATION**. Đây là phân tích thăm dò, oracle được dùng target.

Gate P1-full: **PASS**. Gate này chỉ quyết định đủ headroom để xem xét M3 full, không xác nhận phương pháp cải thiện.

Các ứng viên qua gate: scalar_oracle_pq.

| Metric | Copy thắng | SonicMaster thắng | Hòa | Delta thuận Copy | CI95% |
|---|---:|---:|---:|---:|---|
| mel_ssim | 284 | 45 | 0 | 0.164069 | [0.148569; 0.179662] |
| mr_stft | 177 | 152 | 0 | -0.243051 | [-0.351446; -0.146916] |
| lsd | 212 | 117 | 0 | -0.515859 | [-1.585155; 0.503349] |
| si_sdr | 175 | 154 | 0 | -0.623318 | [-1.823072; 0.571199] |
| pq | 77 | 252 | 0 | -0.635236 | [-0.729348; -0.543522] |

Các bảng đầy đủ mean/CI, headroom so từng baseline và per-source-best, Pareto và gate theo train/validation riêng được giữ trong output; không chọn K hoặc alpha sau khi xem test.

Kiểm độc lập 1554 mục PASS, sai lệch lớn nhất 1.6e-14. Các tiêu chí thực tiễn và quy tắc chọn giữ nguyên PREREG_v12.

## Assumed / chưa xác minh

Chưa xác nhận phương pháp mới ngoài mẫu; không tạo FROZEN_SELECTION từ oracle. Bản báo cáo không mở test83 và không phải kết quả nghe.

Kết quả: `outputs/v15_20261107T234821Z/p1-full-statistics/result.json`; bảng: `summary.csv`, `headroom.csv`, `pareto.csv`, `noop.csv`.
