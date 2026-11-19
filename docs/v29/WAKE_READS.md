# Đọc lại mỗi wake / sau compaction / trước compute

Đọc theo thứ tự: REQUEST_v29b.md; REQUEST_v29.md; LEARNING_v29.md; PREREG_LOCALISATION.md (cả phụ lục deviation); TEST_SUBSET_RULING.md; ../v26/STATE.md và BLOCKED.md. Các REQUEST_v28/v28a/v28b giữ hiệu lực khi tương thích. Đọc OUTBOX_AG read-only. Ruling v29b mới nhất hủy chỉ thị dừng cũ; kiểm STOP hiện tại.

Không chạy lại K đã COMPLETE; ưu tiên localisation test60. Không dùng lịch sử NEXT_ACTIONS để thay trạng thái hiện tại.
