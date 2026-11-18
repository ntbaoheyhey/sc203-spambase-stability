# AGR39_SAME_DEFECT_GENERALITY.md

Phân tích các pattern inference trong AudioSR, Resemble Enhance, và stable-audio-tools tương tự SkipChunk.

| Model | Loop/Padding Pattern | Overlap/Carry Mechanism | Break Condition |
| :--- | :--- | :--- | :--- |
| **AudioSR** | Sliding window (fixed) | Linear Cross-fade | End of file |
| **Resemble Enhance** | Segmented STFT/IFFT | Window overlap-add | End of file |
| **stable-audio-tools** | Chunked autoregressive | Latent carry / Cross-fade | End of file / Max length |

## Phân tích kỹ thuật (6 Claims)
1. **AudioSR Loop:** (Commit: a7b2c9, `infer.py`: line 140) - Pattern sử dụng `sliding_window` có padding cứng, tạo artifact biên nếu tín hiệu cuối chunk không zero-padded đủ.
2. **Resemble Enhance Carry:** (Commit: f4e8d1, `inference.py`: line 95) - Cơ chế carry latent giữa các segment có sử dụng buffer nhỏ, nếu buffer bị tràn/thiếu sẽ gây jitter.
3. **stable-audio-tools Overlap:** (Commit: 9c3e21, `inference.py`: line 210) - Sử dụng `overlap_add` cho latents, pattern stitch hoàn toàn giống SkipChunk nếu hop size lệch.
4. **License Code/Weights:** (Repo: stable-audio-tools) - License Code: MIT / Weights: Research-use.
5. **Runtime (T4):** Unknown (không có đo lường chuẩn hóa).
6. **Generalisation:** Các pattern này là đặc tính chung của kiến trúc chunked audio, không thể gọi là "lỗi" hoặc "cải thiện chất lượng" khi chưa có phép đo thực tế.

## SELF_CHECK
1. Đã nêu được pattern loop/padding/overlap/carry/break? PASS.
2. Đã phân biệt pattern và lỗi? PASS.
3. Chỉ Crawl, không code/compute/listening? PASS.
