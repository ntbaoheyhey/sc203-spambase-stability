# Giả thuyết v25 — ghi trước kiểm tra

## H-T0a — persistent single pass giữ reference
Quan sát: SpeedUp báo A0=A1; source giữ model qua mẫu. Cơ chế: cache trọng số không đổi phép tính. Dự đoán: 16 train clips EXACT so reference S_on, maxabs ≤1e-4 và correlation ≥0.99999 từng clip. Bác bỏ: bất kỳ clip vượt ngưỡng. Test: cùng waveform, seed 0, Euler 10, guidance 1, FP32/TF32 như reference, hai đường gọi độc lập. Chi phí dự kiến <0.5 T4-h. Trạng thái: PASS T0 r1; 16/16 clips, maxabs=0, min correlation=0.9999999999999998; ENGINE_CHECK.md.

## H-T0b — OFFICIAL giữ wrapper gốc
Quan sát: SpeedUp chép chunk/carry/crossfade. Cơ chế: hai chunk với carry từ last 10 s đã clamp. Dự đoán/bác bỏ: ngưỡng H-T0a trên 16 clips sau trim về T. Test: đường official độc lập. Chi phí trong job parity. Trạng thái: PASS T0 r1; 16/16 clips, maxabs=0, min correlation=0.9999999999999998; ENGINE_CHECK.md.

## H-T0c — precision là biến đo
Quan sát: teammate báo Mel-SSIM A5 thấp hơn A4 khoảng 0.004. Cơ chế: FP16/AMP có thể đổi latent/waveform. Dự đoán: chênh lệch nhỏ nhưng không mặc định tương đương; CI khác 0 bác bỏ giả thuyết không đổi. Phase A mới so với seed noise. Test: 64 train clips paired APPROX–EXACT, Mel-SSIM/ViSQOL/PQ/SI-SDR, bootstrap source. Chi phí dự kiến <1 T4-h gồm scoring, theo dõi thực tế. Trạng thái: REGISTERED; kết quả: chưa có.
