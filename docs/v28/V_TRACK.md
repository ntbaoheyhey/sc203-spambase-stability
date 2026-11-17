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

## Controls giải thích được gì

Identity−codec_only trên clean cho thấy loss reconstruction/proxy khi qua codec trong cấu hình này. Separation_only−identity cho thấy native re-sum cũng làm thay đổi fidelity; nó không phải identity hoàn hảo. Split_native−codec_after_resum giữ cùng native decomposition trước codec, nên cô lập tác động encode riêng rồi cộng so với encode tổng trong phạm vi phép đo. Các hướng metric không đồng nhất; chúng không định lượng tỷ lệ nguyên nhân của robotic và không thay verdict candidate đã khóa.

| Contrast | Nhánh / không gian | Alignment | ΔPQ [CI95] | ΔViSQOL [CI95] |
|---|---|---|---|---|
| separation_only-identity | C / mix | raw | +0.015193 [+0.005805; +0.023146] | -0.042572 [-0.063372; -0.021980] |
| separation_only-identity | C / mix | aligned | +0.014675 [+0.002893; +0.023810] | -0.042591 [-0.063452; -0.021907] |
| separation_only-identity | C / pseudo-vocal | raw | +0.021056 [-0.010541; +0.058657] | -0.111101 [-0.139940; -0.080136] |
| separation_only-identity | C / pseudo-vocal | aligned | +0.016886 [-0.013615; +0.055018] | -0.106913 [-0.134980; -0.077806] |
| separation_only-identity | X / mix | raw | +0.022283 [+0.005032; +0.038469] | -0.031859 [-0.055068; -0.010472] |
| separation_only-identity | X / mix | aligned | +0.021634 [+0.002370; +0.042869] | -0.031983 [-0.055160; -0.010424] |
| separation_only-identity | X / pseudo-vocal | raw | -0.006983 [-0.057757; +0.034743] | +0.004452 [-0.027751; +0.036723] |
| separation_only-identity | X / pseudo-vocal | aligned | -0.016766 [-0.061016; +0.017500] | +0.004160 [-0.028188; +0.036897] |
| identity-codec_only | C / mix | raw | +0.125586 [+0.012709; +0.270912] | +0.684797 [+0.576654; +0.798545] |
| identity-codec_only | C / mix | aligned | +0.124010 [+0.010018; +0.271337] | +0.684854 [+0.576688; +0.798714] |
| identity-codec_only | C / pseudo-vocal | raw | +0.692940 [+0.365699; +1.050957] | +1.234195 [+0.862049; +1.649706] |
| identity-codec_only | C / pseudo-vocal | aligned | +0.690421 [+0.365199; +1.043138] | +1.225767 [+0.856608; +1.636629] |
| identity-codec_only | X / mix | raw | +0.148989 [-0.052877; +0.336721] | +0.287713 [+0.213543; +0.374087] |
| identity-codec_only | X / mix | aligned | +0.147220 [-0.045234; +0.330483] | +0.287986 [+0.212915; +0.375159] |
| identity-codec_only | X / pseudo-vocal | raw | +0.061893 [-0.138085; +0.296390] | +0.344558 [+0.118889; +0.608825] |
| identity-codec_only | X / pseudo-vocal | aligned | +0.103454 [-0.070312; +0.322130] | +0.344279 [+0.116242; +0.608405] |
| split_native-codec_after_resum | C / mix | raw | +0.136479 [+0.041267; +0.268073] | +0.051165 [+0.029680; +0.076788] |
| split_native-codec_after_resum | C / mix | aligned | +0.139223 [+0.043600; +0.269462] | +0.051084 [+0.029612; +0.076821] |
| split_native-codec_after_resum | C / pseudo-vocal | raw | +0.038383 [-0.229316; +0.284409] | +0.201334 [+0.096775; +0.328406] |
| split_native-codec_after_resum | C / pseudo-vocal | aligned | +0.035624 [-0.227640; +0.267252] | +0.203618 [+0.098054; +0.332090] |
| split_native-codec_after_resum | X / mix | raw | +0.137046 [-0.033164; +0.302788] | +0.039666 [+0.008351; +0.071417] |
| split_native-codec_after_resum | X / mix | aligned | +0.138614 [-0.053205; +0.320915] | +0.039745 [+0.008674; +0.071444] |
| split_native-codec_after_resum | X / pseudo-vocal | raw | +0.001843 [-0.269878; +0.299026] | +0.083791 [+0.035571; +0.135574] |
| split_native-codec_after_resum | X / pseudo-vocal | aligned | +0.000608 [-0.266719; +0.260321] | +0.083005 [+0.032648; +0.135531] |

Các CI control là mô tả, cùng source bootstrap đã tính trong aggregate; không multiplicity-adjusted để chọn phương pháp. Không chuyển sang split_native vì điểm của control có vẻ thuận lợi. Nguồn bảng vẫn là source-contrasts.jsonl đã hash ở trên.

## Giới hạn và hành động

HTDemucs, Oobleck, scope nominal EQ/Reverb, cohort TRAIN72 SHA256 `6976c3965670ae1c67f972c4c84463d2fa5130c58292864336aaf31c21d032f6` và sáu arms giữ nguyên. Diagnostic chỉ dùng 8 nguồn; pilot16/scale48 chưa được mở. Codec-only và separation-only, codec-after-resum/split-native/identity vẫn có trong bảng đủ; không chọn lại arm từ controls. Mix dùng C thật; vocal dùng Sep(C).vocals, không true stem. Không có nhãn robotic validated hoặc human listening. Bootstrap không loại bias extractor.

Kết quả chỉ đóng tuyến split-before-codec đã khóa. Nó không chứng minh mọi separator vô ích, không xác lập codec-mixture là nguyên nhân chính của robotic, và chưa thử pipeline restoration SonicMaster đầy đủ. FAD là point mô tả tại diagnostic, không CI hoặc gate scale. [FAD đủ](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/fad-points.json).

Quyết định paper tạm thời ưu tiên K; V0 là kết quả âm và giới hạn thiết kế. K vẫn phải có scale WIN, non-inferiority/runtime và generality trước claim can thiệp cho venue mục tiêu. [PAPER_DECISION](PAPER_DECISION.md). Không mở V1 hoặc thêm thử nghiệm để thay gate thất bại.
