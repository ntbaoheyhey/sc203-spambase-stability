# V0 — KILL tuyến separator/codec đã thử

Đã kiểm lúc 2026-11-17T18:14:36.596999+00:00: aggregate private `lquangnhtt/sc203-v28-v0-aggregate-diagnostic-r1` COMPLETE; toàn bộ 8 output hashes khớp manifest. [Receipt](../../outputs/v28/provenance/v0_aggregate_verified.json). Không mở V1.

## Verdict và gate

**KILL_V0_TESTED_ROUTE**, không phải INCONCLUSIVE_TECHNICAL. Đủ 8 nguồn diagnostic EQ/Reverb TRAIN và 1536/1536 cells, không thiếu primary. Candidate khóa trước là split_residual, baseline codec_only; gate dùng raw whole point estimates. [Result](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/result.json), [decision](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/decision.json), [completeness](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/completeness.json).

Clean pseudo-vocal đạt headroom; degraded pseudo-vocal có ViSQOL dương nhưng PQ −0,231125 vượt loss margin −0,05. Mix C/X đều qua point margins. Vì một điều kiện bắt buộc thất bại, không thay candidate bằng split_native, không đổi margin hoặc mở pilot để tìm gain. CI95 PQ degraded vocal cắt 0: đây là quyết định screen đã prereg theo point, không là bằng chứng harm có ý nghĩa thống kê. [Prereg bất biến](prereg/V0_DIAGNOSTIC.md).

## Paired source CI đã tính trên Kaggle

Delta split_residual−codec_only; toàn clip common support. CI95 percentile, 10.000 paired source draws, seed20261117. Các con số dưới đây chỉ được định dạng lại từ [source-contrasts.jsonl](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/source-contrasts.jsonl); không bootstrap lại trên Mac.

| Nhánh / không gian | Alignment | ΔPQ [CI95] | ΔViSQOL [CI95] |
|---|---|---|---|
| C / mix | raw | +0.134354 [+0.048964; +0.255641] | +0.040046 [+0.011794; +0.070934] |
| C / mix | aligned | +0.140876 [+0.054834; +0.260807] | +0.040206 [+0.011474; +0.071291] |
| C / pseudo-vocal | raw | +0.214514 [+0.055432; +0.393662] | +0.270225 [+0.110987; +0.459754] |
| C / pseudo-vocal | aligned | +0.226851 [+0.098192; +0.395378] | +0.267626 [+0.112993; +0.449045] |
| X / mix | raw | +0.122399 [-0.041765; +0.303759] | +0.036770 [+0.003688; +0.070990] |
| X / mix | aligned | +0.113349 [-0.053545; +0.289140] | +0.036316 [+0.003063; +0.070524] |
| X / pseudo-vocal | raw | -0.231125 [-0.514142; +0.055907] | +0.170118 [+0.082056; +0.301883] |
| X / pseudo-vocal | aligned | -0.242750 [-0.527937; +0.053986] | +0.167367 [+0.080240; +0.295363] |

## Giới hạn và hành động

HTDemucs, Oobleck, scope nominal EQ/Reverb, cohort TRAIN72 SHA256 `6976c3965670ae1c67f972c4c84463d2fa5130c58292864336aaf31c21d032f6` và sáu arms giữ nguyên. Diagnostic chỉ dùng 8 nguồn; pilot16/scale48 chưa được mở. Codec-only và separation-only, codec-after-resum/split-native/identity vẫn có trong bảng đủ; không chọn lại arm từ controls. Mix dùng C thật; vocal dùng Sep(C).vocals, không true stem. Không có nhãn robotic validated hoặc human listening. Bootstrap không loại bias extractor.

Kết quả chỉ đóng tuyến split-before-codec đã khóa. Nó không chứng minh mọi separator vô ích, không xác lập codec-mixture là nguyên nhân chính của robotic, và chưa thử pipeline restoration SonicMaster đầy đủ. FAD là point mô tả tại diagnostic, không CI hoặc gate scale. [FAD đủ](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/fad-points.json).

Quyết định paper tạm thời ưu tiên K; V0 là kết quả âm và giới hạn thiết kế. K vẫn phải có scale WIN, non-inferiority/runtime và generality trước claim can thiệp cho venue mục tiêu. [PAPER_DECISION](PAPER_DECISION.md). Không mở V1 hoặc thêm thử nghiệm để thay gate thất bại.
