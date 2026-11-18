# K2 pilot — SCALE_TO_64 với peak, chưa WIN

Đã kiểm ngày 2026-11-18T06:09:28.931451+00:00: `aajayagh/sc203-v26-k2-aggregate-pilot-r1` COMPLETE; 32 output hashes và 30 file pins PASS. Đủ pilot16, selection8 và confirmation8 đúng cohort đã khóa; không chọn từ confirmation.

Selection8 chọn `peak` theo ΔViSQOL rồi ΔPQ và tie rule đã prereg. Confirm8 peak−hard raw whole: ΔViSQOL +0.002419400 [+0.000000000; +0.005462836]; ΔPQ +0.009071231 [+0.001323223; +0.018106103]. Point gate cho **SCALE_TO_64**, nhãn **INCONCLUSIVE_PILOT**; ViSQOL CI chạm0, không gọi pilot là WIN.

Scale chỉ hard/peak trên48 nguồn còn lại đã khóa. Xác nhận56 nguồn ngoài selection8, all64 mô tả riêng; giữ cùng10 Euler, EXACT FP32 single-pass, guidance1/seed0, cùng evaluator, source-bootstrap10000/seed20261117 và NI margins. Các limiter/carry arms pilot giữ mô tả, không thay peak bằng L1/L5 theo confirm8. E3/E5 chưa là crackle labels được validated.

[Prereg K2](../v26/prereg/K2.md), [decision gốc](../../outputs/v25/jobs/v26-k2-aggregate-pilot-r1/collected/boundary-aggregate/pilot-decision.json), [receipt kiểm độc lập](../../outputs/v28/provenance/k2_pilot_verdict_verified.json). Result SHA256 `18431b2177734de1605ee54aa37d9f5ea5b0fd5c034739dfb77a7ba491917337`. Không metric/bootstrap cục bộ hoặc test mới.
