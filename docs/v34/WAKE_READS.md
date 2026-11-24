docs/v34/REQUEST_C1_v34.md

Phân công hiện hành là SC203-20261123-TWO-PM-C1 trong ~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md, toàn văn cùng ID trong OUTBOX_DIEU_PHOI.md. Đọc [bàn giao buổi tối](../v35/TWO_LANE_HANDOFF_20261123_EVENING.md). C1 đã nhận hai checkout C2/C4 qua C1-TWO-PM-TAKEOVER-20261123. Đọc cả thư đến muộn tại INBOX_C2/C4 và các mục gốc trong OUTBOX_C2/C4. Dùng lại hai bộ thu có khóa và các lease gốc. C1 và C3 trao đổi qua tệp. C3 kiểm thời gian độc lập từ các đầu ra gốc. Nhịp kiểm tra là 15 phút.

~/Documents/ChatGPT/sc203-lanes/INBOX_C1.md — SC203-20261122-FILEONLY-R1-C1, mục tiếng Anh ngày 22/11 13:41:43 UTC; đọc nguyên văn khi khởi động và sau compact.
docs/v35/HANDOFF_v35.md
docs/v35/DINH_HUONG_NGHIEN_CUU.md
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

Use python3 scripts/v34/c1_file_mail.py repair for interrupted C1 pointers.
