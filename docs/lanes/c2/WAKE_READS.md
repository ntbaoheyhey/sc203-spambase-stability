Đọc REQUEST_C2_v34.md, HANDOFF_v35.md và toàn văn SC203-20261122-FILEONLY-R1-C2 trong ~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md khi khởi động hoặc sau compaction. Mỗi lần thức đọc STATE, NEXT_ACTIONS, tin đến và mục gốc được trỏ tới. Bàn giao qua OUTBOX_C2 và pointer cùng ID dưới khóa tệp. Giữ heartbeat 15 phút trong chat này. C2-232 đã giao đủ 504 waveform của ba bộ tách trên 24 bài cho C3. C2-233 giao bảng gốc cho C4. Thời gian toàn chuỗi còn phụ thuộc upstream PR5 đủ phần cứng theo C1-190, hỏi qua C2-234. Đối soát s007-r2 và E002–E004 trên doanemily, rồi s008-r1 và các gói held-out còn chờ. C2-216 giao E001, C2-224 giao đủ EXT tới s006. Chỉ mục bốn lô của C1-198 tại e283c4a1e1 và primary_coverage.py giữ 1.580 khóa chạy, 1.562 khóa phân tích cùng lý do trùng bản thu. Giữ đóng G1. [Quy ước thời gian C4](../../../../lane-c4-baselines/docs/lanes/c4/SELECTOR_TIMING_v35.md) · [Ghi chú bộ tách](learn/selector_input_v35.md)

HANDOFF_v35.md và REQUEST_C2_v34.md — đọc cả hai trước. HANDOFF_v35.md có hiệu lực khi hai bản khác nhau. REQUEST_C2_v33.md lưu yêu cầu lịch sử.

SC203-20261122-C2. Đọc [định hướng nghiên cứu của Bảo](../../../../research-v5-panel/docs/v35/DINH_HUONG_NGHIEN_CUU.md), [quyết định C1-163](../../../../research-v5-panel/docs/v35/C1_163_EXT.md) (pin b869ec0ad0) và [phép thử H-C1 trên EXT](learn/ext_frozen_render.md). C1-167 ghi [thiết kế SonicMaster VAL](../../../../research-v5-panel/docs/v35/SONIC_VAL_DESIGN.md) tại e86c43c517. Mẫu chọn bộ tách gồm 24 bài và phép so H-C1 chính dùng checkpoint đã khóa ở w=0,50.

1. STATE_C2.md và NEXT_ACTIONS.md.
2. ~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md và ACCOUNT_LEASES.json.
3. DECISIONS.md, LEARNING_v33.md, IAD_DESIGN.md khi có.
4. Kiểm STOP hiện hành → đĩa → push → đối soát API mọi job trước submit → một dispatcher C2 dưới caffeinate -i.

Antigravity dùng hàng đợi chung AG_QUEUE.md theo K7 v34. C2 tiếp tục công việc sau khi gửi yêu cầu.
Nhánh N của Method B vẫn đóng; không mở V/T. Không đọc DEV_GATE/CONFIRM/OFFICIAL
hoặc kết quả test60 để chọn thiết kế. Harness v33 do C3 sở hữu; C1 tích hợp và sở hữu lease hiện hành (v4: vyonle đã chuyển sang C4).
