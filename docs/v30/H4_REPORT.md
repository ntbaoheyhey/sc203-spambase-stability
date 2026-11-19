# H4 — sensitivity của padding và carry ở chunk cuối

Trạng thái ngày19/11/2026: **4/4 scorer đã verified; aggregateSUBMITTED; chưa verdict cơ chế**. Prereg/cohort khóa tại `9200d9f39c`; implementation tại `ccff0beb55`; gói inference đã kiểm12input hashes/9source files và commit tại `989fb82499`. [Prereg](prereg/H4.md), [implementation](H4_IMPLEMENTATION.md), [package proof](../../outputs/v30/provenance/h4_inference_package_verified.json). Kiểm tại Mac chỉ metadata/hash/AST, không numerical PASS hoặc fixture.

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

Inference r2 hoàn tất lúc17:01:58UTC ngày19/11, verified17:03:17UTC; result SHA256 `93ca2f25e9e93cd52a44cbae6ed3ae19cbf9edd7a2aea8ca4e1b85d23c9f28d9`. [Proof](../../outputs/v30/provenance/v30-h4-infer-r2_verified.json). Cả bốn scorer đã COMPLETE/verified, mỗi proof55output hashes; full16 aggregateSUBMITTED, chưa verdict. Bốn CPU scorer cùng ownerhoangan269 đã commitbcc65a9402 và được sole dispatcher admit. [Package proof](../../outputs/v30/provenance/h4_score_packages_verified.json).

Lịch sử proof đầu tiên: [p1](../../outputs/v30/provenance/v30-h4-score-p1-r1_verified.json), verified17:37:58UTC và pushabd9889f3b. Không diễn giải subset outcome.

Aggregate đã chuẩn bị từ đúng bốn proof/source partitions và cùng evaluator binding, AST/input/source hashes kiểm trước commit1b65202346. Renderer giữ nguyên runtime_records của48calls để báo cost scope; không tính lại timing/CI tại Mac. [Snapshot](../../outputs/v31/provenance/progress_20261119T175252Z.json), [audit25exactrefs](../../outputs/v31/provenance/wake_reconcile_20261119T175017Z.json).
