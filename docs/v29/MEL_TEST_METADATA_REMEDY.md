# Remedy metadata Mel test60, trước waveform inference

2026-11-19T06:19:10.027909+00:00 — r1 ERROR tại kiểm native_settings trong cả hai subprocess, trước vòng đọc input/call separator. Log và manifest giữ nguyên. Không có per-source record; runtime và wheel lock đã thu. Model initialization đã xảy ra, không gọi đó là zero GPU work.

Config Mel ghim dùng `!!python/tuple` cho multi_stft_resolutions_window_sizes; TRAIN result JSON biểu diễn nó thành list. Worker đã so Python dict trực tiếp với JSON dict, gây false mismatch. Remedy1: canonical JSON round-trip chỉ ở bản settings dùng so sánh, giữ exact equality của mọi giá trị; không sửa settings của model hoặc adapter. Ghi observed/expected trước assertion để phân biệt lỗi khác. Không chạy parity/numerical fixture mới.

Gửi exact ref mới `aajayagh/sc203-v29-test-melband-kj-r2` sau commit, cùng stage/weights/config/seed/precision/cohort. Không resubmit r1. HTDemucs/SCNet r1 tiếp tục nguyên trạng. Đây là remedy kỹ thuật, không nới screen hoặc gate khoa học.
