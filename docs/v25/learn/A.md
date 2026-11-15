# A — độ nhạy inference và độ tin cậy của importance

Câu hỏi: nút inference nào ảnh hưởng detector/metric hơn biến thiên seed, và ma trận nào thực sự nằm trong32 T4-h? Học và khóa thiết kế trước đo, không tối ưu restoration.

Nguồn thực sự mở15/11/2026:
- [Hutter et al.2014, paper/PDF](https://proceedings.mlr.press/v32/hutter14.pdf): fANOVA phân rã phương sai của surrogate; cần phân biệt main effect với tương tác và phụ thuộc miền tham số.
- [Optuna fANOVA source](https://optuna.readthedocs.io/en/stable/_modules/optuna/importance/_fanova/_evaluator.html): chỉ trial COMPLETE; độ tin cậy phụ thuộc dự đoán forest và coverage. Chia validation theo config, không coi64 nguồn cùng config là64 cấu hình độc lập.
- [PED-ANOVA paper](https://arxiv.org/html/2304.10255v4) và [implementation4.5.0](https://optuna.readthedocs.io/en/v4.5.0/_modules/optuna/importance/_ped_anova/evaluator.html): importance trong top quantile trả câu hỏi khác global fANOVA; dùng top25% của40joint (10 configs), hướng metric khóa, không nhầm target lớn với tốt khi API mặc định minimize. Stable docs đã lên5.0, nên pin4.5.0 nếu dùng API baseline_quantile.
- [torchdiffeq implementation](https://raw.githubusercontent.com/rtqichen/torchdiffeq/master/torchdiffeq/_impl/fixed_grid.py) và `src/v25/engine/core.py`: solver/CFG/chunk tăng model evaluations; runtime không tỷ lệ chỉ theo số config. Mode CUSTOM chỉ cho precision factor đã nêu; T5 luôn FP32.
- [Pinned dataset card](https://huggingface.co/datasets/amaai-lab/SonicMasterDataset/blob/04cc0dd51ff748b41373308d9ee152796c840233/README.md), mở raw qua HTTP khi browser tool không truy cập: logical split nằm trong meta; group/prompt/alt_prompt/clip interval có sẵn, không cần waveform để khóa mẫu.

Áp dụng:64 nguồn mới32vocal/32no-vocal, loại toàn bộ pool cũ2943, K1 và T5; một single-degradation/nguồn để cân bằng5groups không nhập nhằng (13/13/13/13/12). Khóa bằng metadata/hash matching seed20261115, không dùng S metrics. Tái dùng C và vocal labels đã kiểm; stage X trên Kaggle.

Pilot dự kiến: đo thời gian reference và các thay đổi steps/solver/CFG/chunk/precision trên ít nguồn đã khóa; lưu output để tái dùng nếu trùng cấu hình cuối. Tất cả inference/metrics/bootstrap/surrogate trên Kaggle. Chưa có pilot A; T0 chỉ cung cấp throughput tham khảo2.755s/item EXACT,0.926s APPROX.

Phân tích dự kiến: OFAT quanh reference, cùng seed/input, source-bootstrap95%CI; seed0..4 cho noise floor. fANOVA trên40joint configs, báo validation predictive error, bootstrap source và độ ổn định rank; importance là mô tả miền được thử, không causal proof. FAD set-level/biased finite-n; không coi thiếu detector coverage là zero. E1 chỉ vocal và chỉ đưa verdict khi T5 valid; E2 cần stems; flags precision tự là contrast, không cho phép APPROX cho kit.

Loại bỏ: dùng test chọn knob; gộp OFAT dày ở reference với random joint như uniform coverage; coi CI chứa0 là equivalence; lật dấu detector sau score; thay64 thành24 khi điều kiện throughput của REQUEST chưa cho phép. Cần bảng chi phí trước sweep; không vượt32 T4-h hoặc âm thầm cắt ma trận.

Cập nhật v25d15/11: trần32T4-h đã cấp, không xin lại. Pilot khóa4nguồn (2vocal/2no_vocal, SHA-rank20261115:A-pilot) ×29 bộ(steps,solver,guidance) phân biệt=116inferences EXACT. Giữ62configs; chỉ giảm subset cân bằng cho100step/rk4 nếu projection thật vượt32, trước xem quality. Stage64nguồn đã COMPLETE; các bản owner-local phải khớp SHA C/X của stage này. SDK Kaggle metadata xác nhận frozen assets vẫn private, có READER group sc203-sonicmaster; đã đọc được bằng ba account còn lại, không đổi quyền. Code thực được mở: a_stage_worker.py, a_inference_worker.py, core.py và KaggleApi.dataset_metadata; không đưa token/URL ký vào kernel.

Rà identity trước pilot: owner-stage tietietie r1 FAIL SHA của FLOAT WAV; mnh r1 lỗiHF503/502, platform. Đã mở [libsndfile wav.c](https://raw.githubusercontent.com/libsndfile/libsndfile/master/src/wav.c): mặc định thêm PEAK chunk cho float (202–209), nên byte hash có thể đổi dù mẫu giữ nguyên. CPU probe từ stage gốc: khóa SHA container trước đọc, tính canonical interleaved little-endian float32 PCM SHA cho64×2files; roundtrip4files và so từng RIFFchunk. Chỉ nếu PCM giống hoàn toàn mới dùng PCM SHA để nối các bản owner-local; vẫn lưu SHA file thực, không nới tolerance waveform. Chưa có kết quả probe.
