# Nhãn vocal/no-vocal — quy tắc khóa trước nghe

Khóa ngày 14/11/2026 trước khi tạo sample hoặc nhận nhãn nghe. Chưa có kết quả phân bố.

- Demucs **4.0.1**, model **htdemucs**; chỉ chạy một clean C cho mỗi source official-test.
- Chuẩn hóa đầu vào theo công thức Demucs (mono reference mean/std), tách bốn stem, hoàn nguyên gain; shifts=0, overlap=0.25, split=True, FP32, seed=20261113.
- rel_dB = 20 log10(RMS(vocal stem) / RMS(mixture)); RMS gộp hai kênh và toàn clip.
- active_frac = tỷ lệ frame 100 ms mà RMS(vocal) >= 0.1 RMS(mixture). Frame mixture im lặng (RMS <= 1e-8) được tính không hoạt động; mẫu số là toàn bộ frame. Không tính frame đệm thiếu ở cuối.
- vocal nếu rel_dB >= -15 VÀ active_frac >= 0.30.
- no_vocal nếu rel_dB <= -30 HOẶC active_frac <= 0.05.
- Các trường hợp khác: ambiguous, loại khỏi tập lấy mẫu.

Nguồn C: tái sử dụng các stage riêng tư đã có của run1400/run7000, kiểm SHA256/size từ manifest và revision HF 04cc0dd51ff748b41373308d9ee152796c840233. Không dùng trường vocalinstrumental của Jamendo thay nhãn HTDemucs.

Histogram, số lượng mỗi lớp và 10 source ngẫu nhiên mỗi lớp vocal/no_vocal sẽ bổ sung từ kết quả thật. Chưa có spot-check người nghe, không coi rule là ground truth.
