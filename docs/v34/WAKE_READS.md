Read SC203-20261123-TWO-LANES-C1 in ~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md and the current two-lane handoff at ~/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/docs/v35/TWO_LANE_HANDOFF_20261123.md before using the historical assignments below.

~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md — SC203-20261122-FILEONLY-R1-C1, mục tiếng Anh ngày 22/11 13:41:43 UTC; đọc nguyên văn khi khởi động và sau compact.
docs/v35/HANDOFF_v35.md
docs/v35/DINH_HUONG_NGHIEN_CUU.md
docs/v34/REQUEST_C1_v34.md
docs/v33/STATE_C1.md
docs/v33/NEXT_ACTIONS.md
docs/v33/DECISIONS.md
~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md
~/Documents/ChatGPT/sc203-lanes/OUTBOX_C1.md
~/Documents/ChatGPT/sc203-lanes/ACCOUNT_LEASES.json
~/Documents/ChatGPT/sc203-lanes/AG_OUTBOX.md

Đọc tiếp `docs/v35/SELF_REVIEW.md` và `docs/v35/BLOCKED_FOR_BAO.md` để theo dõi review và quyết định cần người. Bàn giao v35 ưu tiên khi khác v34. Khi cần bàn giao, đọc thêm `docs/v33/HANDOFF.md`. Yêu cầu v33 được lưu tại `docs/v33/REQUEST_C1_v33.md`; v34 có hiệu lực khi hai bản khác nhau.

Hợp đồng đang chạy cho hai hướng là [C1-163](../v35/C1_163_EXT.md).

Đọc [thiết kế cỡ mẫu trên SonicMasterDataset](../v35/SONIC_VAL_DESIGN.md) khi xử lý C1-165, trước khi dùng kết quả VAL.

Theo SC203-20261123-TWO-LANES-C1, mỗi lần thức đọc mục mới gửi C1 và mở cùng ID trong outbox bên gửi. Đọc thêm các địa chỉ C2/C4 cũ để thu hồi công việc producer. Ghi toàn văn bàn giao mới trong OUTBOX_C1 trước con trỏ cùng ID ở INBOX_C3, dưới khóa tệp. Dùng `python3 scripts/v34/c1_file_mail.py repair` để khôi phục con trỏ. Không tái kích hoạt các chat hoặc lịch C2/C4. Tiếp tục heartbeat 15 phút hiện có của C1.
