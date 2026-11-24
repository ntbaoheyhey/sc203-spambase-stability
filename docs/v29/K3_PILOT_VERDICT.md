# K3 pilot — SCALE_TO_64 với Z646, chưa WIN

Đã kiểm 2026-11-18T07:27:02.833291+00:00: `aajayagh/sc203-v26-k3-aggregate-pilot-r1` COMPLETE, đủ full16; 30 output hashes và 28 result file pins PASS. Selection8 và confirmation8 đúng cohort đã khóa, giữ raw last3s context trên full1323000 làm primary.

Selection8 chọn Z646 (right-pad8 zero) theo ΔViSQOL rồi ΔPQ và tie rule prereg. Confirm8 Z646−B645: ΔViSQOL +0.009372751 [+0.001716758; +0.018520259], ΔPQ -0.037626684 [-0.095030785; +0.017978919]. Point gate cho **SCALE_TO_64**, nhãn **INCONCLUSIVE_PILOT**. ViSQOL dương trong confirmation nhỏ nhưng PQ point âm, CI cắt 0; chưa có confirmation56/whole NI/FAD CI để gọi WIN.

Scale chỉ B645/Z646 trên48 nguồn đã khóa; confirmation56 loại selection8, all64 mô tả riêng. Giữ EXACT FP32,10 Euler/guidance1/seed0, estimator,10000 source draws/seed20261117 và mọi NI margins. Không chọn lại reflect theo confirmation hoặc metric native0,5s.

Common p0-r1 giữ nguyên SHA `9b3a89939c4c917f26bb6d6c5a002aa006524c74ec10a82b22b1867e6bfc323b`. Pooled common vẫn **INCOMPLETE_COMMON_AGGREGATION** vì ERROR output không mount được; không recompute, transport hoặc subset verdict. Các phần common riêng vẫn có bằng chứng; thiếu aggregate diagnostic không phải kết quả âm. Full16 đủ mở point gate, không đồng nghĩa hoàn tất toàn bộ báo cáo K3. Aligned last3s bị rút dưới3s giữ ViSQOL NA theo contract, không pad/chấm lại.

[Prereg](../v26/prereg/K3.md), [remedy trước release](../v28/K3_MOUNT_REMEDY_v28b.md), [decision gốc](../../outputs/v25/jobs/v26-k3-aggregate-pilot-r1/collected/boundary-aggregate/pilot-decision.json), [receipt độc lập](../../outputs/v29/provenance/k3_pilot_verdict_verified.json). Result SHA256 `4e8e78a8c6b550b89075f4e8a75d4425bec20e447b7b77c3c28748d9289b734a`. Không metric/bootstrap cục bộ hoặc test mới.
