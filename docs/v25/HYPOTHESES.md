# Giả thuyết v25 — ghi trước kiểm tra

## H-A-REFERENCE-ACCEPTANCE — 17/11/2026, trước chạy sửa parity
Dự đoán kỹ thuật: chín fixture vẫn bắt nguồn trùng/sai provenance/không hữu hạn; nhánh thin-SVD phải dừng khi lệch reference ≥1e-6; nhánh pinned_reference phải dùng cùng công thức tham chiếu cho cả điểm và mọi bootstrap. Probe trên đúng J15/64 nguồn TRAIN đã chấm phải giữ hash/binding, cho FAD hữu hạn không âm và đo thời gian tám bootstrap để dự báo 16 cấu hình với dự phòng 50%. Fail bất kỳ fixture chặn logical attempt 3. Không đổi threshold, metric, cohort, draw count/seed, không inference/scoring audio lại. Chưa có kết quả của kiểm tra này.

Kết quả 17/11/2026 09:49 VN: **PASS kỹ thuật**, 9/9 fixtures và probe J15/64 TRAIN đạt trên Kaggle. Thin-SVD FAD của output lệch reference 1,6952469e-6 và bị cổng cũ từ chối; dùng reference cho mọi point/bootstrap, không nới ngưỡng 1e-6. Dự báo 16 cấu hình gồm dự phòng 50% là 16.837,54 giây; đây là dự báo, chưa phải runtime hoàn tất. Bằng chứng: `outputs/v25/jobs/a-analysis-reference-tests-r1/collected/a-stats-tests/result.json`. Logical attempt 3 dùng cùng metadata đã khóa; acceptance này không phải kết quả phân tích 16 cấu hình.

## H-W5-CLEAN-TRANSPORT — 16/11, trước CPU transport
Đúng 10 C Phase R từ failed domain job sirvesta128 phải giữ nguyên source identity, path, bytes và SHA khi chuyển tới private dataset cementtttt. Worker transfer đã kiểm được tái dùng nguyên source SHA; không có scientific calls. Thiếu file/hash mismatch/network/private-readback failure bác bỏ acceptance và chặn domain rerun; không đổi sharing, không thay nguồn. No-vocal vẫn dùng fallback đã ghi riêng, không tự retry job lỗi DNS.

## H-W5-FGD-DOMAIN — 16/11, trước phân loại 54 nguồn fgd-dev
Acceptance: đúng 54 nguồn TRAIN ngoài 10 reserve trong bindings v2; cùng C SHA, T6 checkpoint/settings và bốn fixtures như Phase R. Sai identity, hash, model, thiếu nguồn hoặc fixture FAIL bác bỏ acceptance; không thay nguồn, ép nhãn hoặc đọc reserve. Đây chỉ là phân loại domain, chưa chạy ears và không fitting. Ba owner giữ C: mnhcutephoomaique 28, tietietie 11, vientaifjs 15; cap 1.800 s/job, mentor budget riêng. Không báo 54 là full 64.

## H-W5-DOMAIN — 16/11 trước phân loại Phase R C
Acceptance: đúng100nguồnTRAIN PhaseR đãkhóa,khônggiao80calibration/10reserve; đúngCwaveformSHA/header1323000×2/44100Hz, cùngT6settings/checkpointSHA, đủ4fixtures. Falsifier: thiếuidentity, hash/header/modelmismatch, sourcebịthay, hoặcfixturesFAIL→khôngdùngdomainlabels. Phânloạivocal/no_vocal/ambiguous bằngruleT6giữnguyên, khôngépnhãn vàkhôngdùngoutputS đểchọn. Chi phícap1800s/owner,100nguồnchia6ownerđanggiữC; ưu tiên4owneridle, aajchờslot. Khônggiảthuyếtprevalence/codec trướcadoptedpairs.

## H-QUEUE-RECOVERY — 16/11 05:30UTC, trước fixtures Kaggle
Quan sát: CPU status-read ConnectionError làm watcher dừng; resume auditor gặpJSON trống trong lúc writertruncate. Dự đoán: retrychỉstatus-read tốiđa3lần trả đúng RUNNING/QUEUED sau lỗi mạng tạm;403,guardfailure,lỗi dai dẳng vẫnraise; khônggọi mutation. Atomicreplace giữconcurrentreaders thấy JSON hoànchỉnh vànhấtquán. Bác bỏ nếu mộttrong8fixtures sai, retryvượtcap hoặc cósave_kernel. TestinputlessCPU cementtttt≤300s, khôngaudio/model/statistics; Mac chỉAST/đónggói. PASS: dispatch-io-tests-r1,8/8,1.350445084s; sourceSHA kiểm trướcactivation. Chưa suyfixture thành đảm bảo mọi lỗi platform.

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

## H-K1d — kiểm định tail bằng proxy tự động (v25g)
Quan sát: chưa có bằng chứng proxy độc lập cho tail SkipChunk. Cơ chế: redundant chunk và crossfade có thể làm giảm độ tương đồng/production quality. Dự đoán theo REQUEST v25g: trong20–30s, S_off kém S_on về ViSQOL cửa sổ≥3s và PQ theo vùng, source-bootstrap95%CI của chênh lệch S_off−S_on loại0 về phía âm; E9 fire ởS_off≥75% vàS_on≤10% trên24clips. Bác bỏ khi một điều kiện không đạt; E9 chưa validated/threshold chưa khóa thì INCONCLUSIVE. Test: pinned scorer, equal common support, raw/aligned báo riêng, thresholds TRAIN controls, không human labels. Chi phí scoringCPU K1 đã đăng ký. Trạng thái REGISTERED_BY_USER_V25G; scorers đang chạy, chưa đọc quality; thay hypothesis humanABX cũ đã CANCELLED_BY_USER.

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

## H-T5full — cổng synthetic trên nhạc train (trước Cv/injection)
Quan sát: E9/E10 chỉ PASS tín hiệu biết trước; E1–E8 chưa đủ bằng chứng. Cơ chế dự đoán: mỗi feature phản ứng với artifact mục tiêu khi so cùng nguồn; codec/track hoặc resynthesis có thể tạo false positives. Test trên40 nguồn vocal official-train độc lập K1, C và Cv FP32 cùng nguồn, seed20261115; không thay nguồn khi thiếu coverage. Dự đoán từng detector đạt ROC-AUC≥.85 ở medium trên cả C và Cv; bác bỏ riêng từng detector nếu một substrate không đạt hoặc thiếu coverage. E1 so WORLD pitch-quantized/vibrato-removed với WORLD sham F0 gốc; detector dùng pYIN độc lập. Các E khác có identity, PCM16-roundtrip và gain-only controls; giữ cross-artifact scores để không đồng nhất sensitivity với specificity. Cổng không khẳng định perceptual validity; theo v25g từng ear còn phải đạt swap≥.90 và identical-pair false alarms≤10%, rồi agreement khác feature family trên192items. Human gate cũ đã hủy. Tạo Cv/stems cap1200s×2T4; injection/ROC/CI chỉ CPU Kaggle. Trạng thái PREREGISTERED; chưa có AUC.

H-T5full chi tiết trước test: score/strengths và controls khóa trong DETECTOR_SYNTHETIC.md;5 unit fixtures kiểm identity/gain invariance, half-amplitude6.0205999dB, half-side6.0205999dB, silence unavailable, và F0-vibrato removal score>.5. Các fixture chạy Kaggle CPU. E5 trước mắt chỉ clicks; E8 chỉ level. Nếu chúng PASS cũng không gọi clipping/dynamics đã validate.

## Phase A — đăng ký trước inference

Đăng ký gốc: 64 nguồn TRAIN mới, 32 vocal / 32 no_vocal, cân bằng 5 groups; cohort `a_train64.json`, SHA `951fc4b1f05f3fa224c81d2ce1d1dfb31852ac7a59c9ae86c7eb46374da39ac0`. OFAT giữ reference Euler 10 / guidance 1 / seed 0 / FP32 / prompt given / VAE mode / S_on / gain none; 40 random joint, seed 20261115. Bootstrap theo source. Noise floor mỗi outcome là percentile 95 của absolute paired-source-mean differences giữa 10 cặp seed 0–4 tại reference; báo cả variance. Effect dưới floor ghi “không phát hiện vượt seed noise”, không chứng minh equivalence. Detector chưa qua T5 hoặc thiếu coverage thì verdict INCONCLUSIVE.

Ghi chú lịch sử: khi đăng ký, chi phí tổng A ≤ 32 Kaggle quota-hours gồm pilot và sweep chưa được gửi. Người dùng đã bỏ trần quota dự án trong REQUEST_v25j_FOCUS.md; inference hiện đủ 62 × 64. Thay đổi quyền compute không đổi cohort, giả thuyết hoặc tiêu chí dưới đây. Biên tập khoảng cách ngày 17/11/2026 giữ nguyên các dự đoán đã đăng ký.

| ID | Quan sát → cơ chế → dự đoán | Bác bỏ / test trước đăng ký | Trạng thái |
|---|---|---|---|
| H-A1 | Giọng robot có thể do tích phân ít bước; 100 Euler giảm E1 so 5 Euler hơn seed floor | ΔE1(100−5) không âm vượt noise với 95% CI loại 0, hoặc E1 chưa valid → không xác nhận; 32 vocal, FP32, same seed | INCONCLUSIVE: chưa có phép đo từ tai được chấp nhận |
| H-A2 | Phase R cho codec deficit lớn; E1 xuất hiện ở Cv và ít nhạy knobs | Cv không vượt threshold T5 trên đa số vocal, hoặc có knob làm E1 đổi hơn seed floor với 95% CI loại 0; kiểm Cv/C và S/C trên cùng 32 vocal | INCONCLUSIVE: chưa có phép đo từ tai được chấp nhận |
| H-A3 | CFG > 1 tăng sức conditioning; E6 và PQ thay đổi vượt seed floor | Không có guidance 2/3/4.5 so 1 đạt đồng thời hiệu ứng trên hai outcomes; báo từng contrast, không chọn theo TEST | INCONCLUSIVE: chưa có phép đo từ tai được chấp nhận |
| H-A4 | Prompt điều khiển correction nhưng không sửa codec; empty đổi E6 còn E1 trong seed floor | E6 không vượt noise hoặc E1 vượt noise; empty/given, alt/given phụ trợ | INCONCLUSIVE: chưa có phép đo từ tai được chấp nhận |
| H-A5 | Kiểm claim precision không đáng kể bằng seed noise và tolerance | Bác bỏ nếu precision contrast có 95% CI vượt tolerance Mel .002, PQ .02, KL×1000 .02, FAD .002 hoặc ViSQOL/E1/E2/E5/E6/E9 vượt seed floor; không gọi CI chứa 0 là PASS | FALSIFIED: O13 ΔFAD +.146102 [.111804; .183736], next3 Kaggle; các nhánh thiếu detector vẫn chưa kiểm |
| H-A6 | Clamp có thể tạo click/flatness và liên quan clip-metric | Dự đoán clamp_fraction tương quan dương E5 và abs(metric_clip vs input), source-bootstrap rho 95% CI > 0; không đạt hoặc metric_clip definition chưa khóa → INCONCLUSIVE/không xác nhận; association không causal proof | INCONCLUSIVE: chưa có phép đo từ tai được chấp nhận |
| H-A7 | Input level có thể ảnh hưởng deficit RMS của clip items | Trên Amplitude/clip items, peak −1 hoặc LUFS −14 làm abs(RMS_dB(S/C)) giảm hơn seed floor, CI loại 0; thiếu clip coverage → báo n/INCONCLUSIVE, không đổi cohort | NOT_CONFIRMED: đủ 8/8 nguồn, O20 +7,4573 dB [6,6949; 8,3043], O21 +15,3589 dB [9,9651; 20,6468]; next4 Kaggle, CI95 mô tả |

Đối soát 17/11/2026 01:14 VN: H-A7 dùng đúng endpoint tuyệt đối và tám nguồn Amplitude/clip đã khóa, seed floor trên tập con bằng 0; cả hai contrast dương, không đạt dự đoán giảm. H-A5 giữ FALSIFIED từ O13/O15; INCONCLUSIVE trong next4 chỉ phản ánh batch không chứa precision configs. [Kết quả next4 đã kiểm hash](../../outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/hypotheses.json). H-A1/2/3/4/6 vẫn thiếu tai được chấp nhận.

H-Acost: số bước đơn thuần đánh giá thấp chi phí rk4/CFG/two-chunk. Pilot runtime giữ outputs và trace, dự đoán time tăng theo evaluations; chỉ orchestration được thay theo timing, không chọn theo quality. Giữ62configs trong32Kaggle quota-hours gồm pilot; nếu projection vượt trần, giảm riêng balanced clip subset của100step/rk4 trước đọc quality theo quyền đã cấp, không xin lại.

H-T8FAD: từ source, khác xử lý eigenvalue roundoff có thể đổi FAD trên covariance rank-deficient. Test16fixture CPU theo learn/T8.md; dự đoán adapter giữ pinned trong absdiff≤1e−6+1e−8×abs(pinned). Bác bỏ nếu bất kỳ fixture vượt; không đổi tolerance. Chi phí≤15phútCPU,0GPU; trước launch. Không coi field `pinned_fad` trong r1 là bằng chứng độc lập vì nó gọi cùng hàm mới.

Kết quả H-T8FAD r1:FAIL6/16, maxabsdiff5.080985244632075e−5. R2 sửa adapter gọi đúng AST pinned, cùng16fixtures/seed/tolerances; dự đoán diff0, bác bỏ nếu bất kỳ fixture vượt ngưỡng cũ. T8GPUr1 không sửa/resubmit. Người dùng15/11 đã nâng riêng trần Phase A lên32 Kaggle quota-hours, giữ ma trận và yêu cầu pilot trước sweep; thay giới hạn4h nêu trước đó.

H-T8FAD r2:PASS16/16, maxabsdiff0; chỉ recipe CPU, không thay verdict parity50. H-Acost theo v25d: pilot4×29 EXACT; trần32 Kaggle quota-hours gồm pilot và sweep, giữ tất cả62configs; chỉ giảm clips100step/rk4 theo projection trước đọc quality.

H-K1long(proxy): ghép3variant cùngsource làm input90s tạo5chunks; stitch official có seam drift hình học tăng2040samples mỗi phép nối, còn position-correct OLA giữ start20s. Falsifier: độ lệch lag so S_fix không tăng theo seam hoặc không có peak ở mức dự đoán; giữ mọi peak và không diễn giải splice30/60s.4nguồn2vocal/2no_vocal khóa metadata trước chạy; không phải audio90s tự nhiên; budget≤0.5T4-h.

H-Aidentity: FLOAT WAV được xuất lại có PEAK timestamp khác nhưng sample PCM y hệt. Probe4 roundtrips từ stage gốc +128canonical hashes trên CPU. Bác bỏ nếu bất kỳ PCM khác hoặc header không giải thích khác biệt file; không bỏ check input chỉ để chạy tiếp.0GPU.

Kết quả H-K0r (15/11): PASS20/20items,40/40regions EXACT>.999; OFFICIAL20/40 chỉ vùng đầu. Minimum EXACT0.9999999781076836. Bằng chứng bốn k0-regenerate-*-r1 COMPLETE; linkage report/listened set vẫn UNRESOLVED.
H-Aidentity r1: code failure trước roundtrip vì /kaggle/temp không tồn tại; chưa có verdict. R2 giữ nguyên fixture/threshold, dùng thư mục output đã tạo.

H-Aidentity r2: PASS4/4roundtrips PCM exact,0/4WAVbyte exact; chỉ PEAK timestamp đổi;128canonical PCM hashes được khóa cho64nguồn. Chưa suy mọi owner copy khớp: từng file vẫn phải qua PCM exact gate ở stage r2.

H-W1sample (trước CPU job): metadata test/T6 đủ để khóa192sources,12cells×16, không ambiguous và1variant/source;16repeats=8vocal+8no_vocal. Bác bỏ điều kiện cân bằng nếu matching còn slot thiếu; áp dụng đúng fallback đã định và ghi target/actual cell, không chọn theo output. CPU-only selection,0audio/metric/model calls; không phải kết luận chất lượng.

H-W1audio (trước generation):192 locked C/X hashes và header44100Hz/stereo/1323000 là điều kiện bắt buộc; S=EXACT Euler10/CFG1/seed0, V/Cv=mode FP32. Dự đoán192 bộ đủ5arms với common valid support1320960; bác bỏ acceptance nếu thiếu/hỏng/hash lệch/nonfinite hoặc sai chiều dài.16repeats tái dùng đúng audio, không thêm independent source. K0 oldS_off không có: ghi unavailable. Đây là asset acceptance cho mô tả test, không hypothesis chọn method.

## H-ML1 — tai máy phải phân biệt injection, không bịa khác biệt
Quan sát: audioLLM/quality predictor chưa được kiểm cho artifacts nhạc; năng lực caption không bảo đảm judgment. Cơ chế: injection đủ mạnh tạo dấu hiệu riêng; selfpairs/swap phát hiện bias hoặc hallucination. Dự đoán từngear/code trên40C+40Cv: medium AUC≥.85, swap consistency≥.90, selfpair falsealarm≤.10; bác bỏ riêng ear/code nếu một gate thất bại. Bốn source pilot khóa SHA-rank từT5 chỉ kiểm schema/memory/runtime và thực thi; không đủ kết luận full gate. Greedy QwenFP16, max_new_tokens512 cho14keys JSON, prompt/rules theo MACHINE_LISTENING_PROTOCOL.md trước validation; không có test tuning. Cost: pilotGPU cap3600s, fulljob cap theo timing, báo quota trước/sau; không train model. Trạng thái REGISTERED, chưa chạy.

H-T8bounded (v25g, trướccompute): giữ50items/thresholds đãkhóa, reuse48pinnedrows đãthu, compute2rowsCPU; jobbatchCPU độc lập cap7200s, không đo lại48reference. Dự đoánCPU batching qua các ngưỡng H-T8; falsifier bất kỳitemfail. GPU parity chưa được xác nhận và khôngadopt bằng kết quảCPU. Chỉ một boundedfix, effort≤1h; failure→NOTADOPTED,pinned giữ mặc định.

H-MLstats (trước job): bộ gate phải cho AUC1 với score phân tách,0 khi đảo hướng,0.5 khi ties; calibration chỉ từ C harmless controls. Self false alarms, swapped output sai/thiếu, thiếu control hoặc pilot không đủ40sources phải chặn adoption. Test8 known-answer fixtures trênCPU Kaggle,0model/audio calls; bác bỏ nếu bất kỳ assertion fail; không đổi ngưỡng để qua test.

## H-W3-repeat — kiểm dụng cụ W3 trước full192
Observation: W1 lưu16repeats trùngwaveform, nhưng copy score không kiểm determinism. Mechanism: pinnedCPUFP32, fixedsupport/preprocessing và independentforward phải tái lập số. Prediction: mọi whole/5s/1s metric vàCLAP của original/repeat giốngexact sau bỏidentity/runtime. Falsifier: bất kỳ numeric/NA khác ởpilot source đầu. Test:4source SHA-rank2vocal/2no_vocal×5arms+5repeatforwards,CPUcap7200s,0GPU. Status: LOCKED_BEFORE_FIRST_W3_SCORE; result pending. Đây là kiểm dụng cụ, không dùngTEST chọn method/hyperparameters hoặc thresholds.

## H-Aeval — kiểm đường chấm trước full Phase A

Đăng ký16/11VN trước `a-score-pilot-r1`: pinned singleton CPU FP32, cùng support1.320.960frames vàFLOAT, identity theoSHA. Chấm4nguồn TRAIN của một configpilot, independent repeat itemđầu cho scalar/PQ/CLAP/ViSQOL. Falsifier: primarynonfinite, identity/binding mismatch hoặc repeatdifference>1e−6 (PQ>1e−4); khiđó khôngscale scoring. Không dùng outcomeđểđổi configs hoặc subset; không E1label khi chưa validated. Cap3600s CPU,0GPU quota; exact packagecommit trướcsubmit. Trạng tháiPREPARED, chưatest trênKaggle.

## Đồng bộ trạng thái K1 và liên kết method — 16/11 VN

Các dòng K1 REGISTERED phía trên giữ lịch sử thiết kế. Kết quả hiện tại: H-K1a PASS; H-K1c point-mean PASS nhưng CI không chứng minh equivalence; H-K1b/full H-K1d INCONCLUSIVE vì E9 chưa validated. Artifact `k1-short-synthesis-r1/collected/k1-synthesis` và `K1_SKIPCHUNK.md`. H-M02/H-M03/H-M05 đã khóa trước launch trong `PILOTS.md` và exact packages commit6631af7729; đây là liên kết bổ sung sau launch, không đăng ký hồi tố hay đổi tiêu chí.

## H-T5focus — đủ controls cho E9/E1, trước launch

Quan sát: assets40 đã COMPLETE, nhưng worker AUC cũ thiếuharmless/self/swap. Cơ chế: cepstrum target2040samples phản ứng echo; pYIN microvariation phản ứng WORLD F0 quantization/vibrato removal so original-F0 sham. Giữ score/injection đã khóa. Dự đoán/falsifier: E9 đủ40C/Cv, medium AUC≥0,85, selfFA≤10%, swapped canonical score consistency≥0,90 và đủ TRAIN harmless controls; bất kỳ gate thiếu/fail thì không adopt. E1 pilot4 SHA-ranked chỉ kiểm finite/coverage/runtime; không đủ40 nên bắt buộc không adopt kể cả AUC cao. Full E1 chỉ package sau đo timing, không thay sources/thresholds để cứu. E9 CPUcap3600s; E1pilot CPUcap7200s; không GPU/model/audio tải vềMac, khônghumanlistening. Chưalaunch/chưaresult.

## H-Mdiag — exploratory sau M02/M03, trước diagnostic compute

Đã thấy M02 ΔViSQOL+0,0009305 vớiCIloại0, M03+0,0105261 nhưngCIchứa0. Giảthuyếtgiảithích: M02 canthiệpgầnidentity hơnsodo coherence/edit-veto, nên giữbaseline nhưnggainnhỏ. Đooutputđãcó Y−S, rawR=X−V, E=S−V vàgate/veto đúngcode; dựđoán meanrelativeRMS M02<M03 (paired-source95%CI âm). Bácbỏ nếuCIkhôngâm; khôngsuygate lànguyênnhân chỉtừassociation. Cap1800sCPU;24devcũ,0fresh test/reserve,khôngnewaudio/qualityscore/tuning. Đây làpost-hoc exploratory, khôngthayprimaryWIN/KILL.

H-Aeval đã kiểm 2026-11-15T18:00:13.497958+00:00: PASS trên Kaggle, 4 nguồn và independent repeat; năm sai khác đều 0. Đây là acceptance của evaluator, không kết luận H-A1–7. H-T5focus: E9 RUNNING; E1 pilot đã SUBMITTED/private-verified, chưa có kết quả hay adoption.

## H-Afp16-init — trước repair smoke

A-p02 lỗi trước item đầu ở deepcopy VAE. Dự đoán: reload cùng checkpoint local thành object riêng cho FP16 bỏ phụ thuộc thứ tự mà không đổi FP32 hoặc kết quả half sau warmup. Bốn nguồn TRAIN chọn SHA; parity16 source×precision comparisons, maxabs≤1e−4 vàcorr≥0,99999; FP32 state hash bất biến, half state đúng cast. Bất kỳ fail chặn retry; structural tests chạy Kaggle. Cap900s session (0,25quota-h) cộng Phase A, không quality scoring. Xem learn/A_FP16_REPAIR.md; chưa có kết quả.

H-Abudget-retry: guard phải cộng đủ timeout mọiattempt vàsmoke, đồng thời chặn duplicate/currentRUNNING/partialoutput/thiếuphầnbổ/đổiconfig/attempt4/tổng>32. Tám known-answer fixtures trênCPU Kaggle, cap300s; fail bất kỳfixture chặn dispatcher mới. Không scientificaudio/model calls.

## v25j — 16/11 08:06 VN, trước các launch tiếp theo
H-W3-repeat pilot PASS đã ghi trong W1_AUDIO; áp dụng nguyên pinned evaluator/support cho full192+16repeats, không chọn protocol từ quality numbers. Dự đoán repeats độc lập identical; bất kỳ sai khác chặn kết luận determinism và cần ghi nguyên kết quả.
H-Afp16-init smoke16/16 PASS và budget8/8 PASS vẫn áp dụng p01-r2, cùng coreSHA; p01-r1 remote không audio. Retry giữ config/cohort/projection; cap toàn bộ attempts31,186251956944446 quota-h.
H-ML1 được launch dưới80calls/3600s, prompt v1 giữ nguyên. Tạm ưu tiên một GPU slot ownerlquangnhtt cho mentor trước restart A dispatcher; không cancel job. Pilot chỉ feasibility, không adopt code từ4sources.
P03 chunk analysis và các score p00/p02/p05 là thực thi H-A1–7 đã đăng ký, không dùng số mới để đổi matrix; fANOVA chờ đủ40joint. Không dùng ears chưaadopt để kết luận detector hypotheses.

## H-EARS-v2 — trước full40, 16/11/2026
TRAIN E1pilot cho thấy PCM16overload, không thiếuWORLD/pYINcoverage. Dựđoán transportheadroom+inversegain có error≤g/32768 mà không clipping; fixturefail chặnfull. Giữ40IDs/injections/primaryscores. H-E1full giữpYINmicrovariation; H-E2/E3/E4/E5/E6/E7/E8/E9 dùngscores hiệnhữu và3strengths đãkhóa. Dựđoán mỗi taiDSP và ViSQOL_shared_headroom có mediumAUC≥.85,swap≥.90,selfFA≤.10 ởcả40C/40Cv; bất kỳfail/thiếun chặnadoption riêngear/code. TaiViSQOL dựkiếnkhôngđủ choE7 do mono, không coiDSP+mono làpairspatial. Crossartifactmedium,harmlessFA vàmatchedCv đượcreport, khôngthaythresholdC95 saukếtquả. CPUcap≤43200s/job; GPU0; khôngTEST/phươngpháprestoration/listening.

## H-Astats — 2026-11-15T18:19:54.596434+00:00, trước phân tích quality A
Dụng cụ phải giữ pairing theo64 source IDs; từ chối duplicate config/source, test rows, parameter/binding/support mismatch và thiếu source. Constant-shift synthetic contrast phải có CI đúng shift; FAD low-rank phải bằng pinned trong1e−6. Cap300s CPU fixtures; fail bất kỳ điều kiện chặn aggregate. Phân tích partial chỉ mô tả config đủ64, không chọn config khi sweep thiếu; so S cần O00. Không thay H-A1–7 hoặc methods gates.

2026-11-15T18:20:58.097194+00:00: H-Afp16-init PASS16/16 và H-Abudget-retry PASS8/8 trênKaggle; đã cho phép rollout đúngrepair. H-Mdiag được hỗ trợ về pairedrelativeRMS (−0,0418719521;CI95[−0,0515659650;−0,0320185968]); post-hoc, không verdict phươngpháp mới.

2026-11-15T18:24:35.495978+00:00: H-Astats PASS6/6 trênKaggle, giữ bootstrap/source/FAD gates. Chưa có quality analysis A hoặc H-A1–7 verdict.
## H-ASR-v1 — đăng ký trước pilot 16/11/2026
Whisper-small pinned CER so C pseudo-reference và ViSQOL làhai họ độc lập, cùngvocalstem. Noise250ms, coverage5/15/30% khóa learn/INTELLIGIBILITY.md. Dự đoán mỗi ear mediumAUC≥.85,swap≥.90,selfFA≤.10 và40validsourcesC/Cv/fullcontrols; bất kỳfail/missing thìkhôngadopt. Pilot4 chỉtechnicalfeasibility, không gate40. CER không chứngminh humanintelligibility; không thay nguồn thiếu transcript. PilotFP32cuda:0/eager,cap3600s,2T4reserved; full recipe giữ nguyên sau timing, không thresholdfit trênTEST.
## H-E2m-v1 và H-NVassets — trước launch
E2m: attenuate một estimatednonvocalstem mạnh nhất trongC ở3/6/12dB, chènfullmix rồire-separate từngcandidate/order; maxstemdrop trừglobalmedian làlevel family, ViSQOL làquality family. GatesAUCmedium≥.85,swap≥.90,selfFA≤.10,40validC/Cv/fullcontrols; thiếu/failbấtkỳgate→khôngadopt. Absolute drop≥3dB làđiềukiệnpresencebổsung. Pilot4khôngadopt. Recipe,confusion vàcoverage khóa learn/MUTED_INSTRUMENT.md.
NVassets:40T6no_vocalTRAIN SHA-rank seed20261116:T5novocal, loạiK1/T5vocal; đủC/CvFP32mode/stems/hash/length làassetgate, thiếu1nguồnkhôngbù. Đây làdomaincalibration đểkiểmno-vocaltransport, khôngmethodselection/testtuning. Learn/NONVOCAL_VALIDATION.md khóa trướclaunch.
# H-W3-aggregate-v1 — khóa 16/11/2026 trước full aggregation

Hạ tầng đo lường: đủ192 nguồn ×5arms và16repeats ×5arms; repeated whole/5s/local1s phải identical; thin-SVD FAD trên từng cohort khớp pinned recipe <1e−6. Falsifier: thiếu/duplicate, drift, hash/binding sai hoặc parity fail → không phát bảng full-panel. Fixtures paired source và NA phải PASS trên Kaggle trước full job. Không giả thuyết method gain và không dùng TEST cho lựa chọn; metric intervals là mô tả.
# H-A-identity-v1 — 16/11/2026, trước execution
H-E2m-full-shards16/11: dự đoán kỹ thuật là union nguyên280pilotkeys và sáu shard disjoint của36nguồn giữ cùng measurement contract, đủ40source và không duplicate; chỉ aggregate40 mới được xét H-E2m-v1. Falsifier: changed hash/contract/source set, trùng key hoặc thiếu mandatory controls chặn aggregate. Nguồn không có target hợp lệ vẫn giữNA, không thay cohort. AcceptanceCPU phảiPASS trướcGPU full; cap18.000s/shard và freshquota, không sửa AUC/swap/selfFA gates.

Prediction: ghép score metadata từ hai owner và alias bốn output pilot sang O01 bảo toàn tuyệt đối score payload, waveform SHA và params; chỉ identity khớp projection/cohort mới được nhận. Falsifier: bất kỳ một trong sáu fixture về alias/identity/projection/provenance/coverage/immutability fail. Đây là acceptance kỹ thuật, không dự đoán quality; statistical gates/FAD parity64sources vẫn giữ. Job `a-identity-tests-r1` CPU trên Kaggle, không compute trên Mac.

## H-W2-W4-v1 — trước fixture và panel scoring
Prediction hạ tầng: ngưỡng TRAIN giữ nguyên, single-family/domain chưa validate/disagreement→NA; repeats không vào prevalence/agreement, source không trùng; Wilson/missing denominators và selection15%→10% không lấy codefailed. Mười acceptance fixtures phảiPASS trênKaggle trướcW2/W4; bấtkỳfail→chặnphân tích, không nới gate. KhôngđọcTEST quality để thiết kế. W2 chỉ descriptive; PhaseT vẫn cấm khiF8trống.

## H-A-runtime-v1 — trước runtime job
Acceptance: mọi wheel khớp PyPI filename/size/SHA, isolated import đúng sáu version đãpin, khôngreadquality/audio/model. Falsifier: bất kỳ hash/version/import fail thì không dùng runtime choimportance. Runtime riêng cho statisticalanalysis, khôngsửa authoritative audio evaluator. Fullimportance vẫn cần40jointcomplete vàfixtures trước data.
# H-A-identity-r2 — 2026-11-16 02:22 UTC, trước Kaggle fixtures
Prediction: metadata thật của a-score-pilot ánh xạ duy nhất sang O00 bằng toàn bộ params và waveform SHA; 32 outputs mới hợp với 4 đã chấm phủ đúng 36 reused identities O00–O08, không trùng. Falsifier: không có hoặc có nhiều match, thiếu/trùng identity, hoặc thay đổi một score/control. Fixtures synthetic cũ không chứng minh nhãn O01 đúng; r2 dùng metadata thật, không đọc thêm outcome và không fit từ TEST.

## H-W2-stems — trước asset execution 16/11
Prediction kỹ thuật: đủ 192 items ×5 arms, hash waveform giữ W1, stem stereo/44100Hz/1323000frames hữu hạn và settings/checkpoint khớp T5. Bác bỏ nếu thiếu một pair, hash/shape sai hoặc cache provenance sai. Reuse78 C stems owner-local; 114 C phải tách lại vì cache cross-owner không đọc được, không tạo lại labels T6. Không fit threshold, không chọn phương pháp hoặc thêm TEST source. Budget mentor cap7200s trên2T4; toàn bộ audio/model ởKaggle.

## H-A-importance-fixtures — trước full importance
Prediction: chỉ nhận đúng40joint×64TRAIN; one-hot từ categorical space khóa; held-out config không nằm trong39training configs; constant outcome không có importance để diễn giải; known seed-shifts0..4 cho floor3.55; pure categorical target đứng đầu và deterministic với seed20261116. Bất kỳ fixture fail chặn full importance. RF64trees/depth64 không tune. Runtime và fixtures tách audio evaluator; chưa có verdict H-A1–7.
# H-MENTOR-TRANSPORT — khóa 16/11/2026 trước job
Prediction: direct Kaggle transfer giữ byte count/SHA/path của toàn bộ T5 C/Cv và ViSQOL; dataset target private, không đổi sharing, không audio/model trên Mac. Falsifier: bất kỳ thiếu/mismatch/privacy/readback nào; không submit validation từ dataset đó. Chỉ job PREPARED được chuyển, không inference hoặc retry Phase A staging; scientific bundle giữ nguyên. Learn: `learn/MENTOR_TRANSPORT.md`.

# H-ASR-resume — khóa 16/11/2026 trước r2
Prediction: r2 tái dùng đúng121measurements của r1 và đo79thiếu, final200keys/source4; scientificcontract (assets/model/device/protocol/measurementcode) nguyên. Falsifier: row/identityhash sai, duplicate, thiếukeys hoặc vượt cap7200s; không suy pilot thành adoption. Thời gian pilot thực1430–1440s/source nên full40 cần sharding trướclaunch.

H-REGISTRY-PARTIAL16/11: prediction explicitASRcheckpoint import đủrowsđãhash, statuscancelednguyên, dedupe vàmismatchatomic; default vẫnrejectpartial. Bấtkỳfixturefail chặnpartialimport. Đây làbookkeepingacceptance, khôngscientificgate.

H-A-OFAT-integration16/11: trước aggregate, known-answer fixtures phải giữ seed0–4 mapping từ params, paired64source, FAD set-level floor khôngperitem, contrastCI/tolerance có ba trạng thái, RMS zero→NA khôngepsilon và subsetclip chỉmetadata. Bất kỳ fixture fail chặn OFAT aggregate; không đổi H-A1–7 hoặc ma trận62×64. Các kết luận thiếu ear phải INCONCLUSIVE.

H-ASR-CAP-READBACK16/11 04:49UTC: trước correctedanalysis, pinnedTransformers tensoroutput bỏEOS; helper phải phân biệt naturalstop<256 vàcap256, giữtext/token/quality/identity nguyên. Falsifier bấtkỳ fixturefail, hash/version/outputcontract sai hoặc mutation của200rawrecords. Chỉ reanalysisCPU Kaggle,0audio/modelcalls; không phỏng đoán correctedquality và không thay gate40nguồn. Nếu cócapped/shortsource trongpilot, full40 recipe này chưa khảthi và khônglaunch để cứu kếtquả.

H-E2m-resume16/11 04:53UTC: checkpoint113keys giữ nguyên toànnộidung, r2chỉđo167missing, final280unique/4sources; measurementhelperSHA vàasset/precision/injectioncontract nguyên. AcceptanceCPU phảiPASS trướcGPUr2cap9600s/freshquota. Saihash/duplicate/thiếukey/slot/shape/transport hoặcchangedretainedrow bácbỏresume; khôngnới gate vàkhông suy pilotthànhadoption. Originalr1 vẫnCANCEL_ACKNOWLEDGED, nguyênnhânchỉconsistentwithcap.
H-W4-BINDINGS16/11 04:58UTC: trước fullW4, fixture phải từchối CSVhashsai, duplicate/missingidentity, nguồn lệch, fusedlabel khácsheet, ambiguousfile/pathtraversal. Rawmetadata nhúng phải giữbyteSHA;10W2/W4 và6W3statsfixtures kếthừa vẫnđúngsourcehash. Failbấtkỳbinding→khôngchạyfullW4; khôngthayrule từTESToutcomes.

H-E2M-LEDGER16/11 trước acceptance: opt-in checkpoint nhập113measurements+1transport fixture, giữ raw bytes và CANCEL_ACKNOWLEDGED, unique item/run IDs và account/commit/hash; allocatedGPU-hour=2×wall/3600, metrics trỏ records có thật. Falsifier: sai status/hash/source/coverage hoặc mutation/duplicate sau import lại; Kaggle acceptance phải PASS trước canonical import. Đây là provenance/bookkeeping, không thay scientific gate hoặc suy COMPLETE/adoption.

H-A-RUNTIME-ACCEPTANCE16/11: trước CPU aggregate, prediction kỹ thuật là known-answer mean/median/CI giữ raw wall gồm lazy load, paired-source delta không phụ thuộc thứ tự row, coverage thiếu không được báo64; duplicate/unknown/mismatched params/invalid time bị từ chối. Reuse pilot chỉ nhận đúng params+item+SHA của projection đã khóa. Bất kỳ fixture fail chặn aggregate; không đổi primary timing, selection hoặc H-A1–7. Bảng timing inference là mô tả/exploratory vì measurements đã tồn tại; không đăng ký hồi tố hypothesis tốc độ.

H-W5-INPUT-AUDIT16/11 trước CPU jobs: đúng các X/V/Cv/S pin của100PhaseR+54fgd sẽ khớp sealed SHA,44100Hz/stereo và frame count gốc (1323000 X;1320960 legacy V/Cv/S). Falsifier là thiếu/ambiguous path, hash/header mismatch hoặc pin ngoài eligibleTRAIN; giữ ERROR, không tạo audio thay thế và không mởreserve. C tái dùng canonical T6 hash khi đủdomain receipt. Đây là acceptance provenance, không prediction chất lượng; không tự cho phép detector scoring khi M1 chưa PASS.

H-W5-TRANSPORT16/11 trước launch: mapping154sources/1078variants/5390arms giữ exact identities; chuyển310pins còn thiếu về owner giữS, không đổi waveform hoặc đọc quality. Mỗi file phải đủsize/SHA/upload receipt và dataset private readback trước scoring. Thiếu/mismatch/duplicate/reserve hoặc target không private là falsifier; giữ ERROR/intent, không tạo lại output hoặc đổisharing. Gói mnh100files tái dùng nguyên worker của164file no-vocal COMPLETE; không gọi đây là validation ears.


H-W5-SCORING-INPUTS — 2026-11-16T07:36:06.447147+00:00: trước Kaggle fixtures. Prediction kỹ thuật: chỉ nhận đủ bảy variants/source TRAIN, năm arms, đúng domain/C SHA và pair full40 với nguyên measurement helper hashes; thiếu/trùng/reserve, sai header/hash/finite support, provisional calibration hoặc single-family đều bị từ chối. 13 fixtures tổng hợp phải PASS trước mọi W5 mixture score. Không dùng outcome TEST hoặc dữ liệu ngoài SonicMaster; test không chứng minh detector validity hay replication. Falsifier: bất kỳ fixture fail → chặn score, giữ bằng chứng, sửa nguyên nhân cụ thể.

H-W5-SCORING-INPUTS kết quả 2026-11-16T07:40:30.695565+00:00: PASS13/13 Kaggle fixtures; hash-bound result trong outputs/v25/jobs/w5-score-tests-r1/collected/w5-score-tests/result.json. Chỉ input acceptance; W5 measurements chưa chạy.

H-W5-CLUSTER-ACCEPTANCE — 2026-11-16T07:47:47.465256+00:00: trước fixtures Kaggle, prediction kỹ thuật là 11 known-answer checks giữ equal-source/equal-valid-variant weights, paired support, missing/ineligible NA, unknown attribution denominator và source-bootstrap deterministic. Duplicate, lệch paired identities hoặc invalid label bị từ chối; nhân bản variants không tăng n_sources hoặc làm CI hẹp lại. Falsifier: bất kỳ fixture fail chặn W5 aggregate. Đây là thống kê mô tả, không đăng ký hồi tố hypothesis chất lượng/replication.

H-W5-CLUSTER-ACCEPTANCE kết quả 2026-11-16T07:56:21.337697+00:00: PASS 11/11 fixtures Kaggle, 0,480519776 giây CPU, 0 audio/model calls; đã kiểm result, tests.log và SHA manifest. Theo FOCUS, chỉ thu job đã chạy; không mở W5 aggregate/scoring trước R1.

H-FOCUS-QUOTA-ACCEPTANCE — 2026-11-16T08:04:02.207905+00:00: trước CPU fixtures. Prediction: ledger vẫn ghi đủ retries/extra jobs và bác duplicate, nonterminal, partial rerender, missing allocation, changed config, attempt 4; tổng 33 quota-hours được nhận vì người dùng đã bỏ cap 32. Tám fixture phải PASS; bất kỳ fail chặn sử dụng guard mới cho GPU launch. Không đổi gate khoa học hoặc chạy lại DONE.

H-W3-PINNED-RECOVERY — 2026-11-16T08:05:43.386876+00:00, trước probe Kaggle: prediction kỹ thuật là pinned reference trả FAD hữu hạn không âm cho 9 strata đã khóa và bốn arms; probe 8 bootstrap draws mỗi arm/stratum dự báo full 2.000 draws trong giới hạn nền tảng. So thin-SVD để chẩn đoán, không dùng độ lệch để sửa gate hoặc chọn metric. Falsifier: reference lỗi/không hữu hạn, sai hash/coverage hoặc forecast vượt giới hạn thì không chạy full bằng gói này; chia công việc nguyên phép đo nếu cần. Đây là sửa thực thi FAD đã khóa, không đổi scientific estimand hoặc chọn phương pháp từ TEST.

H-W3-PINNED-FIXTURES — 2026-11-16T08:09:05.680653+00:00: trước acceptance r2. Tám fixtures gồm sáu coverage/repeat/pairing đã có và hai known-answer FAD: constant mean shift cho FAD 5; covariance rank-deficient gần cutoff giữ pinned FAD 2e-6, trong khi nhánh thin-SVD phải bị gate 1e-6 từ chối. Điểm và mọi bootstrap dùng nguyên pinned implementation; không thay eigenvalue tolerance. Bất kỳ fail chặn full r2.

H-FOCUS-QUOTA-ACCEPTANCE kết quả 2026-11-16T08:10:31.705317+00:00: PASS 8/8, CPU 0,012124258 s, không audio/model calls; đã collect, SHA-verify và nhập 1 registry row. Project cap được bỏ, các ràng buộc provenance và chống duplicate vẫn PASS.
H-W3-PINNED-RECOVERY kết quả 2026-11-16T08:10:31.705317+00:00: probe COMPLETE trên 192 nguồn/9 strata/36 arm summaries, known-answer PASS, 48,339285787 s CPU; reference FAD hữu hạn. Sai lệch thin-SVD lớn nhất 4,697192265e-6, vượt gate 1e-6; không nới gate. Forecast FAD full 8.391,683353 s, cộng 50% dự phòng 12.587,525030 s, nằm trong giới hạn nền tảng. Đủ điều kiện thời gian cho pinned reference, còn chờ fixtures r2 trước full r2.

H-W3-PINNED-FIXTURES kết quả 2026-11-16T08:12:30.432730+00:00: PASS 8/8 Kaggle fixtures, 2,870201774 s CPU. Known-answer giữ nguyên cutoff pinned, accelerated path vẫn bị gate từ chối khi vượt 1e-6. Đóng gói full r2 dùng pinned reference cho point và bootstrap; raw score inputs và 192 nguồn nguyên SHA, không chấm audio lại.
## H-V25K-GUARDS — khóa 16/11/2026 17:18 VN trước fixture r2
- Exact-ref guard: QUEUED/RUNNING/COMPLETE/ERROR hiện hữu không tạo version mới; HTTP 403/404 đơn lẻ không chứng minh vắng. Chỉ profile SC203 của owner đã xác thực, phân trang đủ và thiếu đúng ref mới cho tạo. Lỗi listing/platform hoặc ref hiện hữu không đọc được status phải chặn. Falsifier: bất kỳ fixture nào cho qua một trường hợp không đủ bằng chứng.
- Adoption review: giữ nguyên số TRAIN từ worker và chỉ nhận khi cả C/Cv đạt AUC ≥ 0,85, swap ≥ 0,90, identical và harmless FA ≤ 0,10, ít nhất 40 nguồn hợp lệ, calibration đủ và worker gate PASS. Biên 0,10 được nhận; 0,10001, missing/NaN, pilot, thiếu miền hoặc thiếu nguồn bị loại. Falsifier: một fixture nhận sai hoặc sửa raw metadata. Đây là kiểm thực thi chỉ đạo v25k, không phải hypothesis về hiệu quả detector.

## Kết quả H-E2m — 16/11/2026 18:48 VN

H-E2m-full-shards: PASS kỹ thuật trên Kaggle, union đủ 40 nguồn và 2.800 cặp; giữ nguyên 280 pilot records, sáu shard disjoint, cùng measurement contract. H-E2m-v1: không đạt điều kiện cặp. DSP đạt gate trên cả C/Cv; ViSQOL có AUC medium Cv 0,6181 [0,5725; 0,6787] < 0,85. Giữ kết quả một họ, không tạo presence hoặc chọn nhóm lỗi bằng E2m, không đổi injection/strength/threshold để cứu giả thuyết. Bằng chứng: `ear-pair-e2m-full-aggregate-r1/collected/ear-pair/{result,validation}.json`, manifest hash và review ở `outputs/v25/ear_validation_table.json`. Không có dữ liệu TEST trong phép kiểm này.

## H-QUEUE-OWNER-HOLD — 16/11/2026 23:37 VN
Dự đoán: cô lập cementtttt giữ nguyên save E4 chưa xác định, không gửi thêm trên owner đó, nhưng collect/submit owner khác vẫn đi qua mọi guard cũ. Bác bỏ nếu fixture tạo bất kỳ submission trên held owner, ghi đè manifest uncertain, hoặc chặn owner khác không lý do. Đã kiểm 2/2 fixture CPU Kaggle PASS, không audio/model; result ở ear-pair-dispatch-hold-tests-r1. Dispatcher sau đó gửi 20 continuation qua bốn owner khác, không gửi lại E4 p0.

## 16/11/2026 23:56 VN — cập nhật H-A5/H-A4 từ OFAT next2
H-A5 tiếp tục FALSIFIED: O15 (precision=both) có ΔFAD +0,146154 [0,112045; 0,183778], vượt tolerance 0,002; tương thích với bằng chứng O13 trong next3. Không gọi các CI còn chứa 0 là tương đương. H-A4 INCONCLUSIVE: prompt thay thế có các chênh lệch chất lượng nhỏ nhưng chưa có measurements từ tai hợp lệ. Nguồn verdict: outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/hypotheses.json; không thay prediction, threshold, số nguồn hoặc endpoint đã khóa.
