# Toolkit chẩn đoán v25

Chỉ inference/scoring trên Kaggle. Các CLI chưa có phép đo thành công không được ghi DONE.

Kiểm ngày 15/11: job `sirvesta128/sc203-v25-toolkit-synthetic-r1` COMPLETE, 15/15 tests PASS trên Kaggle CPU (37.9113 s cả bootstrap metric/CLI; test suite 0.998 s). T3 khôi phục đúng 0/1/2040/4410 samples bằng xcorr và GCC-PHAT, sai số 0. T2 identical Mel-SSIM=1 với pinned scalar. T1 cấu trúc 30s/70s xác nhận shortfall 2040 và 2/4 chunks. Bằng chứng: `outputs/v25/jobs/toolkit-synthetic-r1/collected/toolkit-tests/`. Chưa chạy tracer model thật hoặc kiểm ViSQOL window trên audio thật; không suy từ synthetic sang kết luận nghe.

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

## T1 — trace (synthetic PASS)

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

## T2 — segments (synthetic PASS)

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

## T3 — align (synthetic PASS)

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

## T4 — kit nghe offline (Python PASS, browser chưa đạt)

1. Chạy trên Kaggle: `python kit.py spec.json --output public --key private/key.json`.
2. Spec có kit_id, listener R1/R2/R3, seed, items; fixture dùng DRY_RUN và dry_run=true.
3. Mỗi item có id, mode, versions (tên→WAV), region [start,stop], prompt, degradation.
4. AB/ABX cần pair gồm hai arm; MUSHRA-lite cần reference và anchor; taxonomy cần reference.
5. Input FLOAT stereo44.1kHz, mọi version cùng frames; không tự cắt khác nhau trong kit.
6. Match −23LUFS và giảm gain chung nếu vượt −0.1dBFS; log gain trong key riêng.
7. Key phải ngoài public; chỉ ZIP public để giao riêng, không giao đáp án/mapping/seed.
8. Mở index.html hoặc item-NNN.html offline; chọn đoạn lặp, đổi version, dừng, xem spectrogram khi cần.
9. Lưu từng mục; khi đánh dấu lỗi phải ghi worst_time_s hợp lệ; tải CSV bằng nút xuất.
10. CSV thật giao vào labels_v24/v25; loại mọi dry_run=1 khỏi phân tích. Chưa phát kit thật.

`t4-kit-r1`: 2/2 unit tests PASS, 3 synthetic items. Browser r1 ERROR DNS, r2 bị từ chối mount trước compute; r3 dùng owner mirror đã được T0 kiểm. T4 chưa DONE cho tới khi offline browser và CSV download thực PASS.

## T7 — registry (PASS)

1. CLI: `PYTHONPATH=src/v25/engine:src/v25/toolkit python src/v25/toolkit/registry.py <manifest.json>`.
2. `--registry outputs/v25/RUN_REGISTRY.csv` chọn file duy nhất toàn v25.
3. `--root` chọn root chứa output paths từ manifest.
4. Chỉ nhập job COMPLETE có RUN_REGISTRY.csv đã được collector giữ hash.
5. Kiểm SHA256 trước đọc hàng.
6. Schema dùng nguyên FIELDS của engine, kể cả backfilled.
7. Kiểm account/code commit khớp manifest.
8. ID trùng nội dung giữ nguyên; ID trùng khác nội dung báo lỗi trước ghi.
9. CSV parser giữ JSON/dấu phẩy/newline, lock + fsync bảo vệ append.
10. Job `t7-registry-r1` kiểm retry/conflict/tamper trên Kaggle; chưa backfill giá trị chưa biết.

T7: `t7-registry-r1` COMPLETE, retry/conflict/tamper fixture PASS (0.264674 s), registry nhập 800 rows T6. Không tính đây là inference/scoring run.

## T5 — detectors (E9/E10 unit PASS; nhạc/humans chưa kiểm)

1. Chạy trên Kaggle: `python detectors.py S.wav C.wav --output features.json`.
2. `--codes E9,E10` chọn hai detector hiện có; E1–E8 chưa hỗ trợ.
3. `--valid-frames 1320960` loại phần pad đã biết; mọi cặp dùng support chung.
4. Hai WAV phải cùng sample rate/channels; JSON ghi số mẫu trim.
5. E9 dùng real cepstrum theo channel rồi lấy trung bình, không mono downmix.
6. Cửa sổ1s; tìm excess candidate−reference trong5–60ms.
7. Giữ peak toàn dải và score quanh2040/44100s±1ms, chưa đặt threshold fire.
8. E10 báo lag/time slope, offset, residual và bound hits của xcorr/GCC-PHAT.
9. Hann dùng cho estimate chính; untapered từng cửa sổ vẫn giữ để kiểm sai lệch.
10. `python -m unittest test_detectors -v`: r2 PASS7/7; DETECTOR_SYNTHETIC.md ghi giới hạn.
