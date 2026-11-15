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

## T1 — trace (đang kiểm)

1. `python trace.py structure --seconds 30 --output trace30.json`.
2. Đổi 70 để kiểm 4 chunks OFFICIAL trên fixture.
3. Fixture được ghi synthetic_model=true; không giả làm model inference.
4. `trace.py run audio.wav --runtime runtime --model-config config.yaml --item item.json --config cfg.json --context ctx.json --output trace.json`.
5. Runtime và context lấy từ job T0 pinned.
6. Log method boundary encode/decode/inference_flow.
7. Ghi shape/dtype/RMS/peak/clamp hits/NaN.
8. Phân biệt waveform frames với latent dimensions.
9. `trace.py diff a.json b.json --output diff.json`.
10. Hooks tháo trong finally; không sửa output hay RNG.

## T2 — segments (đang kiểm)

1. `python segments.py S.wav C.wav --output segments.json --metric-spec spec.json`.
2. Spec và code scalar/binary lấy từ pinned evaluator.
3. `--valid-frames 1320960` loại phần right-pad đã biết.
4. Mọi phiên bản cắt cùng length, trim được xuất.
5. Các vùng 1s/5s, 0–20, 20–30, quarter crossfade.
6. Mặc định full + 8 ERB bands; `--no-bands` chỉ full.
7. `--stem-pairs stems.json` thêm cặp NPZ vocals/drums.
8. SI-SDR/LSD ghi local, Mel-SSIM gọi pinned scalar.
9. ViSQOL dưới3s là unavailable; LUFS short-term ungated3s.
10. `--basic` bỏ learned/pinned calls một cách tường minh; không dùng để báo đủ metrics.

## T3 — align (đang kiểm)

1. `python align.py S.wav C.wav --output lag.json`.
2. Lag dương nghĩa S trễ so C.
3. Plain xcorr và GCC-PHAT cùng chạy.
4. Hai channel dùng chung delay; tổng cross-spectrum tránh mono cancellation.
5. `--max-lag 4410` giới hạn100ms ở44.1kHz.
6. `--window 1` đo drift mỗi giây.
7. Giữ5 peak nổi bật; không chỉ argmax.
8. Silence trả undefined.
9. `--gain-match` scale S least-squares trên support giao nhau.
10. Export aligned copies FLOAT; raw metric vẫn phải báo song song.
