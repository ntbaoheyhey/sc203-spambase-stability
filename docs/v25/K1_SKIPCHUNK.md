# K1: chunk dư và lệch vị trí overlap

**Đã kiểm trên TRAIN: chunk dư gây tổn thất metric ở cuối clip; không ảnh hưởng Table 1 đã tái hiện bằng S_on.** Báo cáo giới hạn thời gian v25i; E9 validation còn thiếu, không gọi toàn bộ K1 PASS. Không có human listening.

Learn note: `learn/K1.md`. Cohort khóa `outputs/v25/cohorts/k1_train12.json`: 12 nguồn mới, 24 variants, 6 vocal/6 no-vocal. Cùng FP32/seed/steps/prompt; S_on=EXACT, S_off=OFFICIAL, S_fix và chunk2 riêng. Chấm pinned CPU FP32 trên support chung, raw/aligned lưu riêng. Tổng hợp bằng Kaggle `lquangnhtt/sc203-v25-k1-short-synthesis-r1`: 3/3 fixtures PASS; bootstrap10.000, source là đơn vị, CI95% mô tả chưa hiệu chỉnh đa kiểm định.

| Giả thuyết | Kết quả đã kiểm | Verdict và giới hạn |
|---|---|---|
| H-K1a: đầu0–19,9s không đổi quá0,05dB | ΔSI-SDR(S_off−S_on)=0,000000871dB; không clip nào vượt ngưỡng | PASS |
| H-K1b: comb/lag46ms ở tail | Có bảng peaks; chưa có E9 validation/presence threshold | INCONCLUSIVE; không gán nhãn comb từ feature chưa kiểm |
| H-K1c: S_fix gần S_on | Tail ΔSI-SDR=−0,2928[−1,0672;0,4212]dB; ΔMel-SSIM=−0,00990[−0,01961;−0,00161] | PASS **chỉ theo quy tắc point-mean đã mã hóa**; CI không nằm trọn trong margins. Không chứng minh equivalence;12/24 và8/24 clips lần lượt vượt margins |
| H-K1d: tail S_off kém S_on | PQ−0,2931[−0,4689;−0,1402]; ViSQOL−0,1660[−0,2269;−0,1127] | Hai metric criteria PASS; toàn giả thuyết INCONCLUSIVE vì chưa có E9 fire-rate75%/10% |

Mã inference duyệt stride20s khi clip30s đã được chunk đầu phủ. Chunk2 chỉ có10s thật và20s padding. Decoded chunk thiếu2.040samples; ghép theo đuôi decoded làm overlap bắt đầu sớm46,26ms. `src/v25/engine/core.py:65` dừng khi support đã phủ hết; nhánh `stitch_chunks(...,'fix')` đặt chunk tại input start và chuẩn hóa tổng trọng số trên support thật. Hai cơ chế alignment và content/context cùng tồn tại; mean S_fix tốt không loại các trường hợp content drift lớn.

Patch nội bộ: `outputs/v25/patches/skip_redundant_core.patch`. Patch áp dụng trực tiếp vào bản ghim `outputs/v25/provenance/upstream/infer_single.py`, dừng sau `chunks.append(ch)` khi `end == T`; đã kiểm cú pháp/khả năng áp dụng, chưa chạy inference từ patch riêng; fix long-form đầy đủ đã có trong engine. Không gửi upstream, không thay official code bên ngoài repo. Long job `aajayagh/sc203-v25-k1-long-infer-aajayagh-r1` đã COMPLETE: 4 nguồn, worker 151,826734732 s, 0,08434818596222222 GPU-h; 9 metadata hashes đã kiểm, 8 registry rows đã nhập. Nó nối 3 degradation cùng 30 s, không phải 90 s nhạc liên tục. Gói CPU `k1-long-score-aajayagh-r1` đo lag/comb trên cùng chunks, bỏ cửa sổ giao [29,31] và [59,61] s; cap 1.800 s, kết quả đo ở cuối báo cáo. E9 vẫn chỉ là feature đến khi qua validation; không suy gain full-song từ proxy.

Artifacts: `outputs/v25/jobs/k1-short-synthesis-r1/collected/k1-synthesis/{result.json,hypotheses.json,contrasts.csv,item_deltas.csv,seam_peaks.csv}`; hai scorer p0/p1 lưu1.200regions. K0 đã xác minh40/40regions của20items khớpEXACT;5.600run7000 làS_on. Do đó đây là đóng góp engineering phụ và cảnh báo reproduction, không phải gain mới trên baseline nghiên cứu.

## Long proxy — kết quả hình học wrapper

`k1-long-score-aajayagh-r1` COMPLETE: 4 nguồn, 12 comparisons, worker103,626783173sCPU;8metadata hashes đúng,12registry rows nhập. Các số dưới đã tính trênKaggle, sau loại cửa sổ giao [29,31] và [59,61]s.

| Source | S_off−S_fix xcorr slope (samples/s) | Lag span xcorr | Lag span GCC |
|---|---:|---:|---:|
|2154021|−95,546856|8160|8160|
|1441408|−95,483358|8160|8160|
|1194084|−95,583736|8161|8160|
|1912412|−94,770174|8159|8160|

Không có lag bound hit ở các comparisons này. Span quanh8.160samples phù hợp dự đoán4×2.040 của H-K1long(proxy); đây là bằng chứng hình học cùngchunks, không xác nhận mọi H-K1b/d hoặc chất lượng full-song. Slope là tóm tắt tuyến tính của lag theo bậc qua seams, không tốc độ clock drift vật lý. E9 vẫn feature-only; soC có sai khác nội dung nên lag không sạch như soS_fix.
