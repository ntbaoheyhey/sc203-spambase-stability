# H7 — remedy kỹ thuật1, trước audio/metric

R1 ERROR sau build/import thành công, trước metric: pyohrli.py getter full_scale_sine_db gọi get_full_scale_sine_db nhưng bảng Pyohrli_methods của binding exact bca3c9c chỉ có num_rotators/analyze/distance/sample_rate. Các nsim setter/getter cũng không có. Không phải lỗi chất lượng, không có waveform/metric calls.

R2 giữ nguyên repo/Highway/archive/compiler route và constructor native. Kiểm exact header defaults78.3/8/5 và constructor Zimtohrli{}, chỉ đọc sample_rate từ API thật. Score dùng native constructor, không gọi setter không tồn tại. Không patch C++ metric, không thay prereg/settings/estimator/cohort. Không synthetic/parity fixture. R1/log/buildwheel evidence giữ nguyên; dùng ref r2 mới sau commit. Đây là remedy1 trong tối đa3; không rerun ref cũ.
