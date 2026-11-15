# Toolkit chẩn đoán v25

Chỉ inference/scoring trên Kaggle. Các CLI chưa có phép đo thành công không được ghi DONE.

## T6 — stems (đang kiểm)

1. Cài Demucs 4.0.1 theo job pinned.
2. `python stems.py C.wav --cache stems --sha256 <clean-hash>`.
3. Input stereo 44.1 kHz, không normalize riêng stem.
4. Model htdemucs, FP32, shifts=0, overlap=.25, seed 20261113.
5. Cache key gồm waveform, settings và checkpoint hashes.
6. Cache hit chỉ nhận khi SHA256 NPZ khớp metadata.
7. NPZ giữ vocals/drums; CSV giữ rel_dB, active_frac, label.
8. Ngưỡng lấy nguyên từ VOCAL_LABELS v24; ambiguous giữ nguyên.
9. `python -m unittest test_stems -v` chạy trong job Kaggle trước model.
10. Batch dùng `scripts/v25/prepare_vocals.py`; manifest private và registry mỗi source.
