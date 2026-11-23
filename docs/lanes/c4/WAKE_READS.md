Read SC203-20261123-FOUR-LANES-C4 in `~/Documents/ChatGPT/sc203-lanes/INBOX_C4.md` and the same-ID assignment in `OUTBOX_DIEU_PHOI.md`. Open `../research-v5-panel/docs/v35/FOUR_LANE_HANDOFF_20261123.md` from the C4 worktree. The transfer from C1 and the receipt C4-FOUR-LANE-TAKEOVER-20261123 establish C4 as the sole comparator operator. Keep C1’s nine forwarded releases with their original publisher and ID.

docs/lanes/c4/HANDOFF_v35.md
docs/lanes/c4/REQUEST_C4_v34.md

Yêu cầu hiện hành là **SC203-20261123-FOUR-LANES-C4** trong `~/Documents/ChatGPT/sc203-lanes/INBOX_C4.md`. Sau mỗi lần thức hoặc gián đoạn, đọc các mục mới sau dòng `Đã xử lý` trong STATE và mở mục cùng ID ở OUTBOX của người gửi. Chạy `python3 scripts/lanes/c4/notify_lane.py recover` từ gốc C4 để nối lại con trỏ còn thiếu. Các lần bàn giao mới đi từ OUTBOX_C4 đến INBOX_C3. Đối chiếu `.qa/c4/dispatch.lock`, `.qa/c4/val-blend-sender.lock`, hai log hiện hành và phiên bản Kaggle của lô trước khi tiếp quản một tiến trình. Bộ nộp hữu hạn dùng chung khóa tài khoản, dispatcher chỉ thu kết quả.


C4 đã giao đủ 86 gói VAL trên 84 lô và tám shard EXT. Hai chỉ mục trong outputs/lanes/c4/requests giữ toàn bộ locator theo ID gốc. C3 đã nhận v083/v084 theo C3-VAL-E001-E011-INPUTS-C4. Sau mỗi lần thức, kiểm thư mới và đầu ra timing gốc của C2. Khi có phần đo mới, dùng [hợp đồng timing](SELECTOR_TIMING_v35.md) và giao bảng đủ điều kiện cho C1 qua file. [Bàn giao cuối của VAL](SONIC_VAL_BLEND_v35.md#bàn-giao-e012-và-toàn-bộ-val) · [Bàn giao EXT](EXT_BLEND_v35.md)

C1-186 và C1-186-PIN chốt mẫu phân tích tại `541cd94dc9a4ac648ef8da477e4a5c164ccd1180`, SHA-256 `34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d`. Đối chiếu cả mẫu số lưới chạy 25.280 của C1-171 và 24.992 khóa của C1-186 khi bàn giao VAL. [Cách đọc chỉ mục và bốn lô liên quan](SONIC_VAL_BLEND_v35.md#quần-thể-phân-tích-c1-186)

C2-233 cung cấp 504 bản phối chất lượng. C1-214 ghi cả ba arm qua các ngưỡng chất lượng. C2-260 giao r6, có 0/168 hàng PR5 đủ chuẩn. Khi xuất lại, truyền đủ các hardware_check đến r6 và giữ tệp gốc đi kèm từng lượt. R6 có thêm khoảng ở cha trước đồng hồ kiểm cấp phát. C4 giao bảng thời gian cho C1 khi các chặng dùng đúng manifest PR5 đủ điều kiện. [Lệnh tái tạo](SELECTOR_TIMING_v35.md) · [Lịch sử chín phiên bản](../../../outputs/lanes/c4/sonic_val_v35/selector_pr5_attempts.json)

SC203-20261122-C4 · [Định hướng hai câu hỏi của Bảo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/DINH_HUONG_NGHIEN_CUU.md) · [Thiết kế và giao diện C1-163](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/C1_163_EXT.md) · [BLEND trên EXT](EXT_BLEND_v35.md)

Lịch sử: docs/lanes/c4/REQUEST_C4_v33.md
1. Đọc STATE_C4.md, NEXT_ACTIONS.md, HANDOFF_C4.md.
2. Đọc ~/Documents/ChatGPT/sc203-lanes/INBOX_C4.md và ACCOUNT_LEASES.json.
3. Kiểm STOP tác nghiệp, đĩa, push, đối soát mọi job active qua API, đúng một dispatcher C4.
4. Đọc BASELINE_FREEZE_v34.md, BASELINE_PLAN_v33.md, DECISIONS.md và LEARNING_v33.md trước compute.
5. AT2 và AT3 đã có trong AG_OUTBOX.md. Dùng SEPARATOR_NOTE_v34.md và STRONG_FOCUS_v34.md.
6. C3 sở hữu harness sau C1 merge; C4 dùng pin. DFT0 dùng code C2 --no-x cùng ngân sách.
7. Không đọc DEV_GATE trước FREEZE; không OFFICIAL/test60; không tải audio/latent/checkpoint về Mac.
8. Giữ automation sc203-c4-t-th-c và prefix C4; luật dừng lịch sử trong handoff không còn hiệu lực.

Git remote chỉ fetch main mặc định. Dùng `git fetch origin refs/heads/lane/c3-verify:refs/remotes/origin/lane/c3-verify refs/heads/research-v5-panel:refs/remotes/origin/research-v5-panel` trước khi đối chiếu delivery; không suy thiếu pin từ tracking ref cũ.
