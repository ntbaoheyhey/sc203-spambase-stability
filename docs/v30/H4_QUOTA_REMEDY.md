# H4 — remedy quota, trước mọi outcome

Quyết định19/11/2026 sau16:50UTC. Exact ref `lquangnhtt/sc203-v30-h4-infer-r1` là CANCEL_ACKNOWLEDGED, đã collect; không worker result, outputs rỗng, log chỉ `[]`. Quota_before0.002609498611h khiến job.py đặt session timeout9s; quota_after âm0.003465501389h. Đây là thất bại admission/runtime quota, không quality hoặc mechanism FAIL. Không nhận không có result là bằng chứng chắc chắn zero model calls. Giữ manifest, source package, log và exact ref; không submit lại/cancel ref này.

Remedy vận hành1: tạo `hoangan269/sc203-v30-h4-infer-r2` trên account đã READY/bootstrap_pass và còn3.603679722222quota hours tại16:50:49UTC. Dispatcher đọc quota lại trước submit. Scorers p0–p3 và aggregate mới cùng ownerhoangan269; không có H4 scorer/aggregate cũ đã submit. Giữ localisation nthkhanh/maitvng và supplement routing; không chiếm CPU slots của localisation. Private input grants dùng cơ chế đã được phép; không transport/dataset mới.

Prereg/cohort/source pins khoa học giữ nguyên byte. `h4_inference_worker.py`, entry, model/core/runtime, C/X/Z1 và saved first-chunk hashes không đổi. Chỉ owner/ref/attempt/authority và dependent bindings thay; aggregate owner assertion theo owner mới. Không đổi16nguồn, pad/carry, clock, precision/seed, metrics, estimator/bootstrap, gate hoặc thêm fixture. Owner trong prereg là kế hoạch hạ tầng ban đầu; deviation này không sửa nội dung khoa học đã khóa. Mọi package mới pin thêm văn bản remedy đã commit.

[Audit exact ref/quota](../../outputs/v31/provenance/h4_quota_recovery_audit.json). Không suy available quota thành reservation hoặc actual completion. Nếu môi trường có lỗi khác, giữ evidence và xử lý riêng theo giới hạn remedies; không giảm scientific settings để chạy được.
