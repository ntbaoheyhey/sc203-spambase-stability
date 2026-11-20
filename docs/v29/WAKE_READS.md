Đọc đầu tiên: `docs/v32/REQUEST_v32_LANES.md`, rồi `docs/v31/REQUEST_v31_WAKE.md`.

Tiếp tục v32: đọc docs/v29/WAKE_READS.md, docs/v26/STATE.md và `~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md`. Kiểm STOP root/W, STOP_ALL và STOP_C1; chỉ đọc lease C1 cho package mới. C1 tích hợp, Method B thuộc C2.

Đọc đầu tiên: `docs/v31/REQUEST_v31_WAKE.md`.

Tiếp tục v31: đọc docs/v29/WAKE_READS.md (đầu tiên là docs/v31/REQUEST_v31_WAKE.md), docs/v26/STATE.md, rồi làm tiếp ngay, không hỏi lại.

# Đọc lại mỗi wake / sau compaction / trước compute

Đọc theo thứ tự: REQUEST_v29b.md; ../v30/REQUEST_v30.md; REQUEST_v29.md; LEARNING_v29.md; PREREG_LOCALISATION.md (cả phụ lục deviation); TEST_SUBSET_RULING.md; ../v26/STATE.md và BLOCKED.md. Các REQUEST_v28/v28a/v28b giữ hiệu lực khi tương thích. Đọc OUTBOX_AG read-only. Ruling v29b mới nhất hủy chỉ thị dừng cũ; kiểm STOP hiện tại.

Không chạy lại K đã COMPLETE; ưu tiên localisation test60. Không dùng lịch sử NEXT_ACTIONS để thay trạng thái hiện tại.

Tiếp tục v30: đọc docs/v29/WAKE_READS.md (gồm REQUEST_v29b và REQUEST_v30), docs/v26/STATE.md, rồi làm tiếp ngay, không hỏi lại.

Account expansion 2026-11-19: đọc thêm `docs/KAGGLE_POOL.md` và pool receipt trước khi chọn account cho package mới; chỉ dùng account READY, không đổi job đã chạy.

v32: đọc `docs/v32/DECISIONS.md` và inbox từ offset trong STATE; ACK/FINDING trước khi tiếp P1. Không dùng hold cũ đã bị REQUEST_v32 hủy.
