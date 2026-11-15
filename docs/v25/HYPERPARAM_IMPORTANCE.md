# Phase A — thiết kế đã khóa, chưa có kết quả inference

Trạng thái15/11/2026: `a_train64.json` khóa64 nguồn train mới (32vocal/32no_vocal), độc lập K1/T5 và2943 nguồn cũ. Năm nhóm EQ/Dynamics/Reverb/Amplitude/Stereo có13/13/13/13/12 nguồn, một single-degradation/nguồn. X đang stage trên Kaggle; chưa inference hoặc metric Phase A, chưa có importance hay verdict H-A1–7.

## Ma trận và chi phí trước khi chi GPU

`a_configs_requested.json` khóa22 OFAT (kể cả reference) +40 random joint, seed20261115:62configs×64clips=3968inferences. Giữ đầy đủ miền trong REQUEST; đây là phân tích inference, không train/tune restoration. Hash ma trận `ab9b615d6fd2691b95ad6d7b53ae5415207a03074d463f2e5da421d74877f1fb`.

Job CPU private `lquangnhtt/sc203-v25-cpu-design-checks-r1` đã hoàn tất,10.316337516s worker,0GPU. Job đọc timing200EXACT+200APPROX của T0 đã kiểm và ngoại suy theo stage. Kết quả nhỏ đã thu và kiểm hash: `outputs/v25/jobs/cpu-design-checks-r1/collected/design-checks/a_budget.json`.

| Phần | Ước tính T4-giờ, chưa phải thời gian A đã đo |
|---|---:|
|22 OFAT×64|2.729447|
|40 joint×64|19.315369|
|Tổng inference|22.044816|
|Tổng cộng dự phòng30%|28.658261|
|Trần đã được người dùng cấp (15/11)|32.000000|

**Đã kiểm:** timing T0 median per-GPU EXACT encode1.644872s, decode2.018019s, transformer1.762830s; APPROX tương ứng.545586/.579696/.671137s. Worker dùng64clips/cấu hình, không nhầm2GPU wall-clock với T4-giờ.

**Giả định:** timings chuyển được sang cohort A; rk4≈4model evaluations/bước, CFG>1≈2×transformer,2chunk≈2×phần chính cộng encode carry10s; chi phí VAE FP16 vàAMP riêng ghép từ components T0. Dự phòng30% không phải upper bound đã chứng minh. Chưa gồm V/Cv, HTDemucs, CPU metric/importance, hay EXACT xác nhận contrast screening. Cần runtime pilot nhỏ trước chạy phần joint; kết quả pilot được tái dùng khi trùng cấu hình.

## Quyết định đã được cấp

**Người dùng đã chốt trong chat15/11/2026 và REQUEST v25d:** “Nới trần lên32 T4-giờ, giữ đủ ma trận; đo pilot trước sweep”. Trần Phase A hiện là32T4-giờ, thay riêng giới hạn4giờ trong REQUEST; ma trận/cohort giữ nguyên. Cần kiểm tổng giờ đã dùng và quota trước từng job. Chưa gửi sweep GPU. Phần kết quả, significance, importance và kit nghe3contrasts để trống cho đến dữ liệu thật; E1/E2/E5/E6/E9 chỉ dùng khi qua cổng T5. Nguồn phương pháp và giới hạn: `learn/A.md`; giả thuyết: `HYPOTHESES.md`.
