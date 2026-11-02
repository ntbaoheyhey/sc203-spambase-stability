# Kết quả đo từ lần chạy

SI-SDR và SNR càng cao càng tốt; LSD càng thấp càng tốt. RTF = giây xử lý / giây audio. 
Đây là các metric chẩn đoán của dự án, không phải MMSNR, ZIMT hoặc FAD của bảng xếp hạng.

| Stem | Điều kiện | Phương pháp | n | SI-SDR dB | SNR dB | LSD dB | RTF |
|---|---|---|---:|---:|---:|---:|---:|
| vocals | non-blind | mixture | 4 | -16.539 | -16.914 | 10.154 | 0.000 |
| vocals | non-blind | uformer | 4 | -12.525 | -8.261 | 5.123 | 0.647 |
| vocals | non-blind | base | 4 | -7.630 | -6.962 | 3.006 | 4.168 |
| vocals | non-blind | pre | 4 | -7.634 | -6.961 | 3.007 | 7.380 |
| vocals | non-blind | post | 4 | -7.452 | -6.807 | 2.708 | 7.626 |
| vocals | non-blind | full | 4 | -7.452 | -6.804 | 2.708 | 11.095 |
| vocals | streaming | mixture | 4 | -15.061 | -10.438 | 8.849 | 0.000 |
| vocals | streaming | uformer | 4 | -8.615 | -2.744 | 4.267 | 0.612 |
| vocals | streaming | base | 4 | -7.789 | -3.704 | 4.676 | 3.369 |
| vocals | streaming | pre | 4 | -7.784 | -3.701 | 4.676 | 6.070 |
| vocals | streaming | post | 4 | -7.713 | -3.635 | 4.242 | 6.456 |
| vocals | streaming | full | 4 | -7.695 | -3.618 | 4.219 | 9.164 |

## Chênh lệch ghép cặp

Bootstrap 10.000 lần, seed 203. Đơn vị nhóm được lưu trong paired_deltas.json. 
Metadata test không cung cấp song ID: target hash chỉ gộp các tệp tham chiếu giống hệt, không đảm bảo độc lập giữa bài hát. 
Các khoảng dưới đây là thăm dò ở cấp clip/nhóm hash; không dùng để khẳng định ý nghĩa thống kê ở cấp bài hát.

| Stem | Điều kiện | So sánh | Số nhóm | Δ SI-SDR | Khoảng percentile 95% |
|---|---|---|---:|---:|---|
| vocals | non-blind | pre minus base | 4 | -0.004 | [-0.009, 0.002] |
| vocals | streaming | pre minus base | 4 | 0.004 | [-0.003, 0.012] |
| vocals | non-blind | post minus base | 4 | 0.178 | [0.036, 0.379] |
| vocals | streaming | post minus base | 4 | 0.076 | [0.025, 0.116] |
| vocals | non-blind | full minus base | 4 | 0.178 | [0.040, 0.374] |
| vocals | streaming | full minus base | 4 | 0.094 | [0.033, 0.150] |
| vocals | non-blind | full minus pre | 4 | 0.182 | [0.041, 0.379] |
| vocals | streaming | full minus pre | 4 | 0.090 | [0.035, 0.141] |
| vocals | non-blind | base minus uformer | 4 | 4.895 | [0.375, 9.416] |
| vocals | streaming | base minus uformer | 4 | 0.827 | [-1.766, 4.919] |

## Quy tắc bảo vệ khử vang

| Điều kiện | Nhánh | Kích hoạt trên số clip hoạt động |
|---|---|---:|
| non-blind | post | 1/4 |
| non-blind | full | 1/4 |
| streaming | post | 1/4 |
| streaming | full | 1/4 |
