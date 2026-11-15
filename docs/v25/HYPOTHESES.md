# Giả thuyết v25 — ghi trước kiểm tra

## H-T0a — persistent single pass giữ reference
Quan sát: SpeedUp báo A0=A1; source giữ model qua mẫu. Cơ chế: cache trọng số không đổi phép tính. Dự đoán: 16 train clips EXACT so reference S_on, maxabs ≤1e-4 và correlation ≥0.99999 từng clip. Bác bỏ: bất kỳ clip vượt ngưỡng. Test: cùng waveform, seed 0, Euler 10, guidance 1, FP32/TF32 như reference, hai đường gọi độc lập. Chi phí dự kiến <0.5 T4-h. Trạng thái: PASS T0 r1; 16/16 clips, maxabs=0, min correlation=0.9999999999999998; ENGINE_CHECK.md.

## H-T0b — OFFICIAL giữ wrapper gốc
Quan sát: SpeedUp chép chunk/carry/crossfade. Cơ chế: hai chunk với carry từ last 10 s đã clamp. Dự đoán/bác bỏ: ngưỡng H-T0a trên 16 clips sau trim về T. Test: đường official độc lập. Chi phí trong job parity. Trạng thái: PASS T0 r1; 16/16 clips, maxabs=0, min correlation=0.9999999999999998; ENGINE_CHECK.md.

## H-T0c — precision là biến đo
Quan sát: teammate báo Mel-SSIM A5 thấp hơn A4 khoảng 0.004. Cơ chế: FP16/AMP có thể đổi latent/waveform. Dự đoán: chênh lệch nhỏ nhưng không mặc định tương đương; CI khác 0 bác bỏ giả thuyết không đổi. Phase A mới so với seed noise. Test: 64 train clips paired APPROX–EXACT, Mel-SSIM/ViSQOL/PQ/SI-SDR, bootstrap source. Chi phí dự kiến <1 T4-h gồm scoring, theo dõi thực tế. Trạng thái: MEASURED; scorer r2 COMPLETE, 64 nguồn, common support 1.320.960, 10.000 paired draws seed 20261115. ΔViSQOL −0.049055 [−0.106971, −0.005363] bác bỏ không đổi theo CI từng metric đã đăng ký. ΔMel-SSIM −0.004532 [−0.011045, 0.000125], ΔPQ −0.014227 [−0.041525, 0.001351], ΔSI-SDR local −0.019100 [−0.043964, 0.004840]; CI chứa 0 không chứng minh equivalence. CPU scoring 5.070,900355 s, GPU 0 h; inference nằm trong T0 acceptance 0,646954 T4-h. Chưa có seed-floor/listening; xem ENGINE_CHECK.md và `t0-score-r2/collected/t0-score/result.json`.

## H-K1a — vùng đầu là negative control
Quan sát: teammate báo 0–20 s gần như không đổi. Cơ chế: hai đường dùng cùng chunk đầu, chỉ blend phần tail. Dự đoán: |ΔSI-SDR S_off−S_on| <0.05 dB tại 0–19.9 s. Bác bỏ nếu ≥0.05 dB trên bất kỳ clip; đồng thời báo CI source. Test: 24 clips từ 12 nguồn train mới, FP32/reference settings, cùng input và common support. Chi phí K1 tổng ≤1.5 T4-h, cập nhật theo throughput thật. Trạng thái REGISTERED; chưa chạy.

## H-K1b — hai thời điểm bị trộn
Quan sát: decoded chunk thiếu 2040 mẫu, official lấy last10s theo decoded length. Cơ chế: hai render lệch 46.26 ms bị crossfade gây comb/flam. Dự đoán: E9 tăng riêng 21–29 s của S_off; correlation S_off với S_on có peaks 0 và khoảng −2040. Bác bỏ nếu không có peak 46ms trên đối chứng đã xác nhận detector nhạy synthetic injection. Test: chunks giữ nguyên, E9/T3 từng giây, so S_on/S_off/S_fix. Chi phí trong K1. Trạng thái REGISTERED; chưa chạy; absence khi detector chưa valid là INCONCLUSIVE.

## H-K1c — chỉnh vị trí có đủ không?
Quan sát: teammate nêu chunk2 thiếu context, Claude nêu lệch vị trí; cả hai có thể đúng. Cơ chế: position-correct OLA bỏ lỗi trộn lệch nhưng giữ content chunk2. Dự đoán: S_fix≈S_on trong 20–30 s: |ΔSI-SDR|≤1dB, |ΔMel-SSIM|≤.01. Bác bỏ khi vượt một ngưỡng; chunk2-alone giúp quy phần dư cho padding/conditioning, không tự chứng minh một nguyên nhân duy nhất. Test: restitch chính chunks S_off trên input timeline; raw + aligned, trim về support chung. Chi phí trong K1. Trạng thái REGISTERED; chưa chạy.

## H-K1d — khác biệt tail được người nghe phân biệt
Quan sát: chưa có nghe mù của SkipChunk. Cơ chế: nếu tail artifact có độ lớn perceptual đủ, người nghe nhận ra phiên bản. Dự đoán: ABX pooled≥75%, one-sided binomial p<.05. Bác bỏ nếu không đạt đồng thời; không suy tương đương từ test thiếu power. Test: 24 ABX S_on/S_off chỉ 20–30s, 2–3 listeners, loudness match, key riêng; 12 MUSHRA-lite với hidden C và X anchor. Chi phí người nghe khoảng20 phút/người; không GPU bổ sung sau kit. Trạng thái REGISTERED; chưa có kit/nhãn.

## H-T5p9 — dụng cụ comb định vị được delay đã biết
Quan sát: K1 dự đoán seam2040samples; nhạc tự có periodicity. Cơ chế: trộn delayed copy tạo log-spectral modulation, peak real cepstrum tại delay. Dự đoán pilot: với noise stereo seed20261115, delay46ms, α={.15,.5,.8}, mọi cửa sổ1s định vị±1sample; excess tại46ms tăng theo α và medium>.1; gain-only .2× cho |peak excess|<1e-10, opposite-channel không mất peak, silence unavailable. Bác bỏ nếu bất kỳ điều kiện không đạt. Test Kaggle CPU,7 unit tests cùng H-T5p10 + CLI; cost≤20minCPU. PASS pilot r1/r2; r2 CLI44.1kHz định vị2040 ở3/3windows, excess0.2445685652. Pilot không chứng minh AUC40C/40Cv hay human validity.

## H-T5p10 — dụng cụ drift tách offset khỏi biến đổi timebase
Quan sát: T3 đã recover lag cố định; K1 long-form cần slope. Cơ chế: resample1001/1000 nhưng giữ SR tag tạo lag tăng theo thời gian. Dự đoán:6s band-limited noise8kHz cho slope8000/1001 samples/s ±.6 ở cả xcorr/GCC; constant80sample delay cho offset80±1e-6 và |slope|<1e-8ms/s. Silence hoặc<3 cửa sổ hợp lệ trả unavailable; support chung và trim được ghi. Bác bỏ khi fail điều kiện; cùng pilot/cost H-T5p9. FAIL r1: slope5.485714 vượt tolerance; giữ thất bại gốc, bản sửa đăng ký riêng H-T5p10-r2. Bound hits/residual được giữ, không âm thầm loại cửa sổ khó.

## H-T5p10-r2 — taper khắc phục sai lệch drift trên fixture gốc
Quan sát đã đo: r1 6/7 tests PASS; drift slope5.485714 thay vì7.992008, nên H-T5p10 r1 FAIL (log chưa chỉ rõ method). Cơ chế đề xuất, chưa chứng minh: correlation/whitening bị biên cắt chi phối khi delay biến thiên trong1s. Dự đoán r2: Hann trên hai cửa sổ khôi phục cùng tolerance±.6sample/s ở cả xcorr/GCC, giữ constant-delay/control và H-T5p9. Bác bỏ nếu vẫn fail bất kỳ điều kiện. Giữ nguyên signal/seed, báo cả raw untapered và Hann/window trước assertions; không đổi ngưỡng. PASS r2:7/7tests, cả hai slope8.0samples/s; bound hits0, residual≈2.15e−14samples. Worker4.808271s CPU, GPU0h;7 artifact hashes và source hashes khớp manifest. Raw GCC vẫn có lag0 và1 ở windows0 và4; tương thích với giả thuyết biên, chưa chứng minh nguyên nhân duy nhất. Đây là hiệu chỉnh dụng cụ, không validation nhạc/humans.

## H-K0r — fingerprint waveform của bộ5600 đã tìm thấy
Quan sát:5600 header/hash đúng receipts, đều1320960frames PCM16; source code single-pass FP32. Dự đoán:20 item khóa độc lập metric ở `cohorts/k0_regeneration20.json`, EXACT tái tạo với settings/input PCM16/model revisions gốc có correlation>0.999 tại cả0–20 và20–30s từng item; OFFICIAL báo song song để phân biệt tail. Bác bỏ nếu EXACT không đạt một vùng/item; khi đó kiểm runtime/precision/input provenance, không tự gán là S_off. Cùng common raw support, không dùng pad làm metric; báo cả hai correlation chứ không chỉ winner. GPU tổng≤1h; chưa gửi regeneration. Kết quả chỉ áp dụng bộ5600 phát hiện, không chứng minh linkage với Thảo Anh/Table1/~100clip nghe.

## H-T8 — evaluator batching (v25c, trước job)

Quan sát: pinned scorer chạy từng item/crop trên CPU; preprocessing đã khóa. Cơ chế dự đoán: batching chỉ đổi thứ tự số học, không đổi định nghĩa. Trên50train T0 EXACT đầu, dự đoán max|ΔMel| và max|ΔKL×1000|≤1e-6, max|ΔPQ|≤1e-4, mincos(CLAP)≥.9999; ViSQOL cùng binary sai số≤1e-6. Bác bỏ nếu bất kỳ item vượt; không đổi threshold sau xem kết quả. Test: singleton pinned CPU đối chiếu batched CPU/GPU, timing riêng. Cost cap1T4-h; trạng thái PREREGISTERED, chưa có kết quả.
