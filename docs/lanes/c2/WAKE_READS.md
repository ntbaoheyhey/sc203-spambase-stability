Đọc REQUEST_C2_v34.md và HANDOFF_v35.md, rồi toàn văn SC203-20261122-FILEONLY-R1-C2 trong ~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md khi khởi động hoặc sau compaction. Mỗi lần thức đọc STATE, NEXT_ACTIONS, tin đến mới và mục gốc được trỏ tới. Bàn giao bằng OUTBOX_C2 và pointer cùng ID dưới khóa tệp. Giữ lịch 15 phút trong chính chat này giữa các đợt. E001 đã giao qua C2-216. H-C1 E002–E004 v1 đã nộp trên 418 hàng. C2-224 giao EXT s006, cộng dồn 120/160 hàng. Đối soát E002–E004 và lượt chất lượng 24 bài trên doanemily. C1-193 đã cấp khóa chia sẻ. S007 v1 trên sirvesta128 dừng trước H-C1 vì 0 CUDA. S008 chưa nộp ở đó. C2-227/228 ghi ba JSON gốc và gói chạy tiếp trên doanemily (s007-r2, s008-r1). Khi có chỗ, kiểm ref và luôn giữ locator đã bàn giao. C1-190 cho phép chạy PR5 riêng. R2/r3 của C3 và r1 của C2 đều dừng trước mô hình ở 0/168. C2-220/221/222 giao phép kiểm C2 và manifest ban đầu. Cần đủ hai T4 ở driver lẫn CUDA, sau đó mới dùng digest upstream thật cho downstream. Đọc [quy ước C4](../../../../lane-c4-baselines/docs/lanes/c4/SELECTOR_TIMING_v35.md) và [ghi chú bộ tách](learn/selector_input_v35.md). C1-171/186 giữ số thứ tự shard gốc, ghi riêng độ phủ thực thi và đủ điều kiện bằng primary_coverage.py.

HANDOFF_v35.md và REQUEST_C2_v34.md — đọc cả hai trước. HANDOFF_v35.md có hiệu lực khi hai bản khác nhau. REQUEST_C2_v33.md lưu yêu cầu lịch sử.

SC203-20261122-C2. Đọc [định hướng nghiên cứu của Bảo](../../../../research-v5-panel/docs/v35/DINH_HUONG_NGHIEN_CUU.md), [quyết định C1-163](../../../../research-v5-panel/docs/v35/C1_163_EXT.md) (pin b869ec0ad0) và [phép thử H-C1 trên EXT](learn/ext_frozen_render.md). C1-167 ghi [thiết kế SonicMaster VAL](../../../../research-v5-panel/docs/v35/SONIC_VAL_DESIGN.md) tại e86c43c517. Mẫu chọn bộ tách gồm 24 bài và phép so H-C1 chính dùng checkpoint đã khóa ở w=0,50.

1. STATE_C2.md và NEXT_ACTIONS.md.
2. ~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md và ACCOUNT_LEASES.json.
3. DECISIONS.md, LEARNING_v33.md, IAD_DESIGN.md khi có.
4. Kiểm STOP hiện hành → đĩa → push → đối soát API mọi job trước submit → một dispatcher C2 dưới caffeinate -i.

Antigravity dùng hàng đợi chung AG_QUEUE.md theo K7 v34. C2 tiếp tục công việc sau khi gửi yêu cầu.
Nhánh N của Method B vẫn đóng; không mở V/T. Không đọc DEV_GATE/CONFIRM/OFFICIAL
hoặc kết quả test60 để chọn thiết kế. Harness v33 do C3 sở hữu; C1 tích hợp và sở hữu lease hiện hành (v4: vyonle đã chuyển sang C4).
