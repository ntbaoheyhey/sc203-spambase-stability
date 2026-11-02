# Kết quả đo từ lần chạy

SI-SDR và SNR càng cao càng tốt; LSD càng thấp càng tốt. RTF = giây xử lý / giây audio. 
Đây là các metric chẩn đoán của dự án, không phải MMSNR, ZIMT hoặc FAD của bảng xếp hạng.

| Stem | Điều kiện | Phương pháp | n | SI-SDR dB | SNR dB | LSD dB | RTF |
|---|---|---|---:|---:|---:|---:|---:|
| vocals | DT0 | mixture | 4 | -22.225 | -17.179 | 14.925 | 0.000 |
| vocals | DT0 | base | 4 | -15.612 | -10.515 | 4.966 | 2.779 |
| vocals | DT0 | pre | 4 | -15.606 | -10.511 | 4.957 | 5.504 |
| vocals | DT0 | post | 4 | -18.730 | -9.166 | 4.718 | 5.850 |
| vocals | DT0 | full | 4 | -18.711 | -9.161 | 4.711 | 8.493 |
| vocals | DT4 | mixture | 4 | -28.566 | -10.409 | 12.182 | 0.000 |
| vocals | DT4 | base | 4 | -25.240 | -7.600 | 5.289 | 3.523 |
| vocals | DT4 | pre | 4 | -25.221 | -7.598 | 5.284 | 7.184 |
| vocals | DT4 | post | 4 | -25.240 | -7.600 | 5.289 | 6.263 |
| vocals | DT4 | full | 4 | -25.221 | -7.598 | 5.284 | 9.981 |
| vocals | DT6 | mixture | 4 | -22.634 | -16.762 | 13.661 | 0.000 |
| vocals | DT6 | base | 4 | -15.928 | -10.151 | 5.260 | 3.124 |
| vocals | DT6 | pre | 4 | -15.930 | -10.146 | 5.272 | 6.517 |
| vocals | DT6 | post | 4 | -16.733 | -8.883 | 4.832 | 6.327 |
| vocals | DT6 | full | 4 | -16.750 | -8.911 | 4.827 | 8.999 |

## Chênh lệch ghép cặp

Bootstrap 10.000 lần, seed 203. Đơn vị nhóm được lưu trong paired_deltas.json. 
Metadata test không cung cấp song ID: target hash chỉ gộp các tệp tham chiếu giống hệt, không đảm bảo độc lập giữa bài hát. 
Các khoảng dưới đây là thăm dò ở cấp clip/nhóm hash; không dùng để khẳng định ý nghĩa thống kê ở cấp bài hát.

| Stem | Điều kiện | So sánh | Số nhóm | Δ SI-SDR | Khoảng percentile 95% |
|---|---|---|---:|---:|---|
| vocals | DT0 | pre minus base | 4 | 0.006 | [-0.005, 0.018] |
| vocals | DT4 | pre minus base | 4 | 0.019 | [-0.007, 0.044] |
| vocals | DT6 | pre minus base | 4 | -0.002 | [-0.016, 0.008] |
| vocals | DT0 | post minus base | 4 | -3.118 | [-8.595, 0.043] |
| vocals | DT4 | post minus base | 4 | 0.000 | [0.000, 0.000] |
| vocals | DT6 | post minus base | 4 | -0.805 | [-1.564, -0.046] |
| vocals | DT0 | full minus base | 4 | -3.099 | [-8.586, 0.071] |
| vocals | DT4 | full minus base | 4 | 0.019 | [-0.007, 0.044] |
| vocals | DT6 | full minus base | 4 | -0.822 | [-1.607, -0.037] |
| vocals | DT0 | full minus pre | 4 | -3.104 | [-8.580, 0.060] |
| vocals | DT4 | full minus pre | 4 | 0.000 | [0.000, 0.000] |
| vocals | DT6 | full minus pre | 4 | -0.819 | [-1.614, -0.024] |

## Quy tắc bảo vệ khử vang

| Điều kiện | Nhánh | Kích hoạt trên số clip hoạt động |
|---|---|---:|
| DT0 | post | 0/4 |
| DT0 | full | 0/4 |
| DT4 | post | 4/4 |
| DT4 | full | 4/4 |
| DT6 | post | 0/4 |
| DT6 | full | 0/4 |
