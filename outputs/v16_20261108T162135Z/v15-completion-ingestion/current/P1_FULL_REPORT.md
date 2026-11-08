# P1-full — phân tích thăm dò trên official test (329 nguồn)

## Verified

Phạm vi 329 nguồn official test: 247/82 là hai phần chia nội bộ của official test, không phải official train/validation; suy luận MPS/metric CPU, **DEVICE DEVIATION**. Đây là phân tích thăm dò, oracle được dùng target.

Gate P1-full: **PASS**. Đây là PASS lịch sử của oracle trên các phần chia nội bộ official test; theo v16, nó chỉ mô tả headroom, không cho phép fit/chọn M3, routing, threshold hay checkpoint trên 329 nguồn này và không xác nhận phương pháp cải thiện.

Các ứng viên qua gate: scalar_oracle_pq.

| Metric | Copy thắng | SonicMaster thắng | Hòa | Delta thuận Copy | CI95% |
|---|---:|---:|---:|---:|---|
| mel_ssim | 284 | 45 | 0 | 0.164069 | [0.148569; 0.179662] |
| mr_stft | 177 | 152 | 0 | -0.243051 | [-0.351446; -0.146916] |
| lsd | 212 | 117 | 0 | -0.515859 | [-1.585155; 0.503349] |
| si_sdr | 175 | 154 | 0 | -0.623318 | [-1.823072; 0.571199] |
| pq | 77 | 252 | 0 | -0.635236 | [-0.729348; -0.543522] |

Các bảng đầy đủ mean/CI, headroom so từng baseline và per-source-best, Pareto và gate theo hai phần chia nội bộ official test riêng được giữ trong output; mọi lựa chọn tương lai phải dùng official validation; các oracle ở đây đã sử dụng target official test.

Kiểm độc lập 1554 mục PASS, sai lệch lớn nhất 1.6e-14. Các tiêu chí thực tiễn và quy tắc chọn giữ nguyên PREREG_v12.

## Assumed / chưa xác minh

Chưa xác nhận phương pháp mới ngoài mẫu; không tạo FROZEN_SELECTION từ oracle. Bản báo cáo không mở test83 và không phải kết quả nghe.

Kết quả: `outputs/v15_20261107T234821Z/p1-full-statistics/result.json`; bảng: `summary.csv`, `headroom.csv`, `pareto.csv`, `noop.csv`.

## Đính chính phạm vi theo v16

Đã kiểm đủ receipt của 329 nguồn và official_split=test. Các cờ lịch sử `test_scored=false` nói về phần83 của v11, không nói về official test. Giữ nguyên kết quả/FAIL/PASS và receipt gốc; bản báo cáo trước đính chính được lưu trong `outputs/v16_20261108T162135Z/v15-completion-ingestion/historical/`. Không tạo freeze hoặc quyền chọn phương pháp từ kết quả này.
