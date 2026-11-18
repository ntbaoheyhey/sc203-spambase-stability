# K7b latent pilot — INCONCLUSIVE_PILOT, mở scale theo point gate

Đã kiểm 2026-11-18T10:09:52.612290+00:00: `tietietie/sc203-v26-k7-latent-aggregate-pilot-r1` COMPLETE, đủ 16 nguồn. Verdict **INCONCLUSIVE_PILOT**, next_action **SCALE_TO_64**; không WIN hoặc bằng chứng gain. 9 output hashes và 7 result file pins đã kiểm, cùng cohort/source/evaluator/identity bindings. [Receipt độc lập](../../outputs/v29/provenance/k7b_pilot_aggregate_verified.json).

## Quyết định và dữ liệu

Contrast L_grid−W_grid cố định trước outcome, không chọn variant. Primary là mean chín cửa sổ blend đã khóa trong mỗi nguồn, raw; bootstrap nguồn 10.000 draws, seed 20261117. Gate pilot [đã prereg](../v26/prereg/K7_LATENT_IMPLEMENTATION.md) chỉ KILL khi cả hai point estimates trên confirmation8 không dương. ViSQOL point dương nên điều kiện mở scale được đáp ứng, dù CI cắt 0 và PQ giảm với CI dưới 0. Không đổi rule theo dấu hoặc chọn all16 thay confirmation8.

| Tập | Metric | n | Delta | CI95 |
|---|---|---:|---:|---|
| First8 mô tả | pq | 8 | -0.032565494 | [-0.077850600; +0.008222971] |
| First8 mô tả | visqol | 8 | -0.024572223 | [-0.062332636; +0.003243796] |
| Confirmation8: pilot gate | pq | 8 | -0.034053485 | [-0.064363282; -0.002685494] |
| Confirmation8: pilot gate | visqol | 8 | +0.002725177 | [-0.009615641; +0.015791379] |
| All16 mô tả | pq | 16 | -0.033309489 | [-0.060556345; -0.006868814] |
| All16 mô tả | visqol | 16 | -0.010923523 | [-0.032035185; +0.005274237] |
| All16 aligned mô tả | pq | 16 | -0.035350862 | [-0.061805376; -0.010368829] |
| All16 aligned mô tả | visqol | 16 | -0.011420680 | [-0.032623613; +0.004947120] |

Whole all16 raw ΔPQ −0,018473605 [−0,032659772; −0,006429568], ΔViSQOL −0,009162966 [−0,019561120; +0,000157631], ΔMel-SSIM −0,003339473 [−0,005861679; −0,001077002]. Đây là mô tả pilot, chưa kiểm gate scale trên confirmation56. FAD whole raw delta −0,006006403, aligned −0,006869366 chỉ là cohort points, CI chưa đo; không superiority/NI claim. [Whole table](../../outputs/v25/jobs/v26-k7-latent-aggregate-pilot-r1/collected/latent-aggregate/whole-contrasts.json), [FAD points](../../outputs/v25/jobs/v26-k7-latent-aggregate-pilot-r1/collected/latent-aggregate/fad-points.json).

Runtime L_grid−W_grid all16 +0.065660407 s/source, CI95 [-0.007616411; +0.157887381], gồm flow/decode/stitch/export và canonical initialization tính một lần mỗi arm; model load/assembly riêng. Không speedup claim. [Runtime](../../outputs/v25/jobs/v26-k7-latent-aggregate-pilot-r1/collected/latent-aggregate/inference-runtime.json).

## Phạm vi tiếp tục

Ba block scale16 dùng 48 nguồn còn lại của cohort64 đã khóa, cùng matched arms, source/worker, decision profile và mọi gate. Giữ pilot nguyên; confirmation56 loại first8, all64 chỉ mô tả. Shared stage chạy một lần/block trên tietietie với cách tái tạo C exact-hash đã PASS ở pilot; không đổi dữ liệu hoặc transport. Chỉ mở nhánh waveform nếu aggregate riêng của nó cho phép. FAD CI phải tính trong aggregate cùng owner; preparer transport cũ không được gọi.

Đây là proxy ghép ba degraded variants của cùng excerpt, không nhạc liên tục tự nhiên; không generality full-song hoặc giảm robotic. A²SB đã có prior art mỗi-step audio consensus. V29 test60 vẫn đóng theo TRAIN_SELECTION_INSUFFICIENT; F8 trống. Result SHA256 `d094298e34a981c0608379f2fc11adc929f9b0a052d139de2bc0a70aa8c3234a`, submission commit `0528db376f3b385a754f0cac0a02c9144e8697d9`.
