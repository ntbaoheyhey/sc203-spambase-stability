# B1 amendment trước metric: common support

Supersedes phần giả định mọi WAV dài30s trong PREREG_v16_B1, không đổi công thức/ngưỡng.

## Verified
Inventory hash từ teammate: input/clean1400×1323000frames; vae/sonicmaster1400×1320960frames; tất cảPCM16, stereo44.1kHz. Chênh2040frames=46.2585ms do độ dài output; chưa là bằng chứng lag. Audit ingest đầu giữFAIL do giả định trong prompt không khớp inventory, không do hash mismatch.

## Quy tắc trước mọi B1metric
Giữ nguyên WAV gốc. Step0 đối chiếu raw lengths theo inventory, adapter common support prefix1320960 cho X,V,S,C; không pad mô hình để giả là đủ30s, không time-stretch. Đo lag X↔V/V↔S trên support chung; gate|lag|>1samples ở>1% giữ nguyên. B1 iSTFT trim về X trên support chung. Baseline parity phải dùng đúng support evaluator teammate; nếu không khớp thì dừng scoring và giải quyết trước, không nới1e-6relative.

Assumed: nguyên nhân kiến trúc gây rút ngắn sẽ được xác minh từ codeVAE, chưa kết luận chỉ từ inventory. Chưa có B1metrics.
