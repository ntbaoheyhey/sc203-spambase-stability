# AudioSR — park quality vì không qua gate bộ nhớ

Đã kiểm 2026-11-18T11:10:19.411266+00:00. Job `mnhcutephoomaique/sc203-v26-generality-audiosr-cost-r2` COMPLETE; verdict **NOT_CHEAP_AT_LOCKED_SETTINGS**. Kiểm 6 output hashes, 5 pins trong result, package/submission/source/checkpoint/input bindings và một registry row. Đây là kết quả feasibility, không phải đánh giá quality hoặc OOM.

| Gate khóa trước GPU | Đã đo trên Kaggle | Kết quả |
|---|---|---|
| First chunk ≤ 180 s | 71.010110664 s | PASS |
| Peak reserved, gồm model load, ≤ 14 GiB | 15,315,501,056 bytes = 14.263672 GiB | FAIL |
| Output FLOAT hữu hạn, đủ 720.000 samples ở 48 kHz mono | Đủ 720.000 samples; SHA output ở worker receipt | PASS |
| Checkpoint state đầy đủ | missing=[], unexpected=[] | PASS |

Giữ source AudioSR `d312fbab9f0e94087d9f2802d03cf184353cc805`, checkpoint basic đã pin, TRAIN source1430325/1430325_deg3 first15s, FP32, DDIM50, guidance3.5, seed42, eta1, batch1, cuda:0 trên Tesla T4. Một model call, zero metric calls; không nghe hoặc dùng official test. Backend flags/versions và shape pad model nằm nguyên trong receipt, không suy bitwise reproducibility từ FP32/seed.

Model load 26.510848285 s báo riêng. Toàn worker 606.277836244 s, 0.336821020 GPU-h theo wall×2 GPU được cấp; chỉ cuda:0 chạy model. Chi phí này không gồm queue/platform startup và không là runtime hai arms của28s. Output audio vẫn trên Kaggle; Mac chỉ đọc metadata/hash.

Model thực chạy xong trên T4, nhưng không qua headroom reserved-memory đã prereg. Không thay gate bằng allocated memory, không nâng ngưỡng14GiB hoặc đổi precision/steps/backend sau outcome. Theo [prereg](../v26/prereg/AUDIOSR_COST_PROBE.md), **park AudioSR quality**, không mở pilot/score/CI hoặc chọn model khác trong vòng này. Kết quả không nói AudioSR quality kém, fix vô ích, hay model không thể chạy ở cấu hình khác. Một source/call không ước lượng được phân bố chi phí.

R1 thiếu matplotlib vẫn giữ ERROR; CPU dependency remedy1 đã giải quyết lỗi đó. R2 là COMPLETE nhưng fail cost gate, không đếm thành lỗi hạ tầng để xin thêm remedy. Chưa có bằng chứng generality thực nghiệm; pattern redundant chunk vẫn chỉ là đọc mã.

[Receipt độc lập](../../outputs/v29/provenance/v26-generality-audiosr-cost-r2_verified.json), [global registry verification](../../outputs/v29/provenance/audiosr_cost_r2_registry_verified.json), [result](../../outputs/v25/jobs/v26-generality-audiosr-cost-r2/collected/audiosr-cost/result.json), SHA `b9197764f466050bb0586a3b54b8c8e4a62ba67e4425ea29c3b298deee4942c8`.
