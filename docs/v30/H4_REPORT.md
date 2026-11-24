# H4 — sensitivity của padding và carry ở chunk cuối

**NO_RESOLVED_MECHANISM**, full16 COMPLETE/verified tại 2026-11-19T19:54:34.849189+00:00. P (reflect−zero), C (carry OFF−ON) và I (tương tác) đều UNRESOLVED theo quy tắc đã khóa. Mọi adjusted interval của tail PQ/ViSQOL raw/aligned đều chứa0. Đây không phải equivalence hoặc bằng chứng các yếu tố không có tác động.

## Kết quả full16

Mean và hai khoảng được chép/làm tròn từ aggregate Kaggle. CI95 là pointwise; adjusted interval dùng quantiles0.05/12 và1−0.05/12 cho sáu primary endpoints. Đủ16 nguồn, không missing; bootstrap10000/seed20261119, cùng draws giữa cells/metrics/modes. Không tính lại CI hoặc quyết định tại Mac.

| Mode | Contrast | Metric tail | Mean | CI95 | Adjusted interval |
|---|---|---|---:|---|---|
| raw | P | pq | +0.005808756 | [-0.038369737; +0.046853030] | [-0.055043300; +0.057089610] |
| raw | P | visqol | +0.004316546 | [-0.008646026; +0.016559974] | [-0.013117211; +0.020251943] |
| raw | C | pq | +0.010225102 | [-0.000018868; +0.023762603] | [-0.001736092; +0.029312389] |
| raw | C | visqol | -0.000530745 | [-0.002920847; +0.001787836] | [-0.003787878; +0.002574499] |
| raw | I | pq | +0.003709704 | [-0.004272863; +0.012225167] | [-0.006751769; +0.015546824] |
| raw | I | visqol | -0.003044396 | [-0.008380625; +0.001668472] | [-0.010308536; +0.003103002] |
| aligned | P | pq | -0.001156047 | [-0.059200478; +0.046250161] | [-0.082243248; +0.057276135] |
| aligned | P | visqol | +0.004397283 | [-0.008547552; +0.016637710] | [-0.012940510; +0.020296193] |
| aligned | C | pq | +0.010456815 | [+0.000202353; +0.023891807] | [-0.001558528; +0.029371501] |
| aligned | C | visqol | -0.000611323 | [-0.002940935; +0.001639697] | [-0.003810905; +0.002419646] |
| aligned | I | pq | +0.002413660 | [-0.005818810; +0.011375330] | [-0.008422438; +0.014760756] |
| aligned | I | visqol | -0.002918447 | [-0.008176023; +0.001742266] | [-0.010060856; +0.003103097] |

Carry OFF có aligned PQ CI95 dương (+0.000202353 đến +0.023891807), nhưng adjusted interval cắt0 và ViSQOL không cùng evidence resolved. Không dùng riêng endpoint này để đổi verdict hoặc chọn cell. Raw carry PQ CI95 cũng cắt0; mean dương không đủ kết luận cơ chế.

P=((R1−Z1)+(R0−Z0))/2; C=((Z0−Z1)+(R0−R1))/2; I=(R0−Z0)−(R1−Z1). Baseline Z1/saved first chunk giữ nguyên; chỉ ba final chunks mới cho mỗi nguồn. H4 kiểm sensitivity có điều kiện của padding và carry trên nominal clock; chưa giải thích trọn hiệu ứng K1+ hoặc tách causal/perceptual mechanisms. Không sửa K1+, tăng cohort, thay pad/carry/endpoint hoặc mở thí nghiệm khác để tìm một contrast resolved.

Whole PQ/ViSQOL/Mel-SSIM/KL và cohort FAD so Z1 chỉ mô tả trade-offs, không chọn cell hoặc WIN. [Bảng đầy đủ](results/H4_AGGREGATE.md) giữ cả hai modes, mọi CI/missingness và runtime records. FAD16 có finite-sample bias; bootstrap adjusted intervals không bảo đảm finite-sample exact FWER. Runtime chỉ48 final-chunk calls mới với first chunk dùng lại; không so thành speedup với full baseline.

Ref `hoangan269/sc203-v30-h4-aggregate-r1`, submission commit `1b65202346fc35fe890f82f1d07b275369ba6951`, result SHA `aba9c0daceb46a549b4bc23dfa1cc010c936ca581f6e3782e06334334c0f069e`. [Proof](../../outputs/v30/provenance/v30-h4-aggregate-r1_verified.json), [readback/hash/draw IDs](../../outputs/v31/provenance/h4_full_readback_20261119T195434Z.json), [render receipt](../../outputs/v30/provenance/h4_report_rendered.json). Sáu collected hashes và10.000 FAD draw IDs cho từng mode đã kiểm; không audio/model/metric/bootstrap mới tại Mac.

Localisation test60 vẫn ưu tiên1. H4 không mở Method B/F8 hoặc nâng readiness. Native settings, cohort TRAIN tái dùng, nominal clock, không listening và quota failure r1 đều được giữ.

## Thiết kế và lịch sử thực thi

Các trạng thái RUNNING/chưa verdict bên dưới là lịch sử trước aggregate này.
Trạng thái ngày19/11/2026: **4/4 scorer đã verified; aggregate RUNNING; chưa verdict cơ chế**. Prereg/cohort khóa tại `9200d9f39c`; implementation tại `ccff0beb55`; gói inference đã kiểm12input hashes/9source files và commit tại `989fb82499`. [Prereg](prereg/H4.md), [implementation](H4_IMPLEMENTATION.md), [package proof](../../outputs/v30/provenance/h4_inference_package_verified.json). Kiểm tại Mac chỉ metadata/hash/AST, không numerical PASS hoặc fixture.

| Cell | Padding | Carry | Nguồn output |
|---|---|---|---|
| Z1 | Zero | ON | S_off pilot đã COMPLETE, giữ nguyên hash |
| Z0 | Zero | OFF | Final chunk mới |
| R1 | Reflect tuần hoàn | ON | Final chunk mới |
| R0 | Reflect tuần hoàn | OFF | Final chunk mới |

Đúng16 TRAIN nguồn đầu K1+, input30s/common1320960, native FP32/Euler10/guidance1/seed0; saved first decoded chunk dùng lại. R2 đã COMPLETE/verified: thực tế48 flow/decode calls mới, không chạy lại first chunk hoặc baseline;21 output hashes được kiểm. Nominal clock, clamp và official stitch giữ; không PR5 geometry hoặc baseline rerun. Accompaniment/localisation và test60 không thuộc nghiên cứu này.

Bảng kết quả cuối phải có P=((R1−Z1)+(R0−Z0))/2, C=((Z0−Z1)+(R0−R1))/2 và I=(R0−Z0)−(R1−Z1), mỗi contrast ở tail PQ/ViSQOL raw/aligned. Giữ source-bootstrap10000/seed20261119, CI95 và adjusted percentile intervals quantiles0.05/12,1−0.05/12. Cả hai metric và hai modes phải đồng dấu loại0 mới resolved; thiếu primary16nguồn giữ `INCOMPLETE_MECHANISM`. Chưa có cell được chọn hoặc kết luận chiều effect.

Whole trade-offs PQ/ViSQOL/Mel-SSIM/KL/FAD chỉ descriptive; không đổi thành method-selection gate. Cost chỉ là ba final chunks mới, không speedup so full baseline vì reuse first chunk và hardware pins không matched. Cơ chế pad×carry có điều kiện không phân rã hết K1+ hoặc chứng minh perceptual causality. H4 không gọi WIN và không mở MethodB/F8.

[AGR48 review](AGR48_REVIEW.md) giữ riêng upstream no-trim, engine SC203 fit-length và native decoded clock; các câu distribution shift/phase cancellation gây hại vẫn là giả thuyết. Correction của A không đổi prereg hoặc code H4 đã khóa.

Remedy quota: r1 CANCEL_ACKNOWLEDGED với requested timeout9s, không result; không gọi là mechanism FAIL hoặc chắc chắn zero calls. R2 `hoangan269/sc203-v30-h4-infer-r2` đã commit6655640fab,13input hashes và toàn bộ worker/scientific spec trùng r1; chỉ owner/ref/commit đổi. [Quyết định trước outcome](H4_QUOTA_REMEDY.md), [proof](../../outputs/v30/provenance/h4_inference_r2_package_verified.json). Scoring/aggregate cùng owner mới; prereg khoa học giữ nguyên.

Inference r2 hoàn tất lúc17:01:58UTC ngày19/11, verified17:03:17UTC; result SHA256 `93ca2f25e9e93cd52a44cbae6ed3ae19cbf9edd7a2aea8ca4e1b85d23c9f28d9`. [Proof](../../outputs/v30/provenance/v30-h4-infer-r2_verified.json). Cả bốn scorer đã COMPLETE/verified, mỗi proof55output hashes; full16 aggregate RUNNING, chưa verdict. Bốn CPU scorer cùng ownerhoangan269 đã commitbcc65a9402 và được sole dispatcher admit. [Package proof](../../outputs/v30/provenance/h4_score_packages_verified.json).

Lịch sử proof đầu tiên: [p1](../../outputs/v30/provenance/v30-h4-score-p1-r1_verified.json), verified17:37:58UTC và pushabd9889f3b. Không diễn giải subset outcome.

Aggregate đã chuẩn bị từ đúng bốn proof/source partitions và cùng evaluator binding, AST/input/source hashes kiểm trước commit1b65202346. Renderer giữ nguyên runtime_records của48calls để báo cost scope; không tính lại timing/CI tại Mac. [Snapshot](../../outputs/v31/provenance/progress_20261119T175252Z.json), [audit25exactrefs](../../outputs/v31/provenance/wake_reconcile_20261119T175017Z.json).
