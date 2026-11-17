# Blocker v26 và nhánh tiếp tục

- 17/11 12:23 VN — Sampling frame K1+/K6: receipt fresh_pool_audit với hợp toàn bộ cohort metadata/registry chỉ còn2 nguồn unknown (kiểm selected-only trước đó:68 nguồn, chỉ3 no_vocal), không đủ pilot16 mới. Phương án cụ thể ở prereg/TRAIN_POOL_EXTENSION.md; người dùng đã duyệt mở rộng sampling frame §5.1, receipt train_pool_extension_approval.json. Tiếp bổ sung metadata/label trong khi K4 archived TRAIN và Phase A/M1 chạy; không reuse nguồn cũ để gọi fresh.
- 17/11 12:22 VN — RESOLVED dispatcher start1: resolve symlink interpreter làm mất virtualenv, thiếu requests trước API. Giữ sys.executable của `.qa/v15-remote/bin/python`, PID9371 đã chạy và gửi shard cũ; queue/rules/model không đổi, không hủy remote. Không phải lỗi khoa học hoặc lần Kaggle attempt mới.
- K4 validity: SSIM2048samples không đủ7 time bins, ViSQOL<3s NA; CLAP/PQ có preprocessing10s. Học/prereg sẽ ghi native/context/NA riêng, không sửa scorer để tạo điểm giả.

- 17/11 15:28 VN — RESOLVED importance packaging: verified() chỉ đọc JSON đơn, đã thay bằng pin/hash rõ cho per_item.jsonl; bỏ codec-controls khỏi timing scan bằng config_ids disjoint với40 joint. Hai lỗi metadata cục bộ trước package, chưa submit/compute nên không phải Kaggle attempts. Full40 factory đã PASS coverage2.560 identities, summary40/40 và timing64/config; không thay statistics/fixture đã PASS.
