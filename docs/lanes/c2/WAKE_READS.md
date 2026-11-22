Controlling assignment: SC203-20261122-FILEONLY-R1-C2 in `~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md`. Read the full item again after compaction. On every wake open WAKE_READS, STATE and NEXT_ACTIONS, then read new addressed items and the outbox entries they reference. Recover any missing inbox pointer for an existing outgoing ID. Use only the lane files for communication. Write the full handoff under a stable ID to OUTBOX_C2 first and then a pointer with that ID to the recipient lane's INBOX, with exclusive file locks. Antigravity uses AG_QUEUE and AG_OUTBOX. Keep evidence on disk. This same chat and heartbeat remain active between deliveries. C3 released all 168 selector PR5 inputs. The three-arm C1-180 quality job doanemily/sc203-c2-v35-selector-val24-r1 v1 is submitted on the issued PR5 v1. Reconcile its exact state and collect its outputs. The DEV_FIT fixture delivered 12/12 separately in C2-211/212. C1-181 binds the separate timing replicate to a measured two-T4 PR5 release. C2-206/207/208 identify the planned refs. Read [the C1 pipeline](../../../../research-v5-panel/docs/v35/sonic_val/pipeline.json), [C4-v35-015 timing](../../../../lane-c4-baselines/docs/lanes/c4/SELECTOR_TIMING_v35.md) and [the selector runner notes](learn/selector_input_v35.md) before a selector render. C1-171 separately released held-out metadata at 3696f8f3b9. Only original H-C1 may render its versioned READY inputs.

HANDOFF_v35.md và REQUEST_C2_v34.md — đọc cả hai trước. HANDOFF_v35.md có hiệu lực khi hai bản khác nhau. REQUEST_C2_v33.md lưu yêu cầu lịch sử.

SC203-20261122-C2. Đọc [định hướng nghiên cứu của Bảo](../../../../research-v5-panel/docs/v35/DINH_HUONG_NGHIEN_CUU.md), [quyết định C1-163](../../../../research-v5-panel/docs/v35/C1_163_EXT.md) (pin b869ec0ad0) và [phép thử H-C1 trên EXT](learn/ext_frozen_render.md). C1-167 ghi [thiết kế SonicMaster VAL](../../../../research-v5-panel/docs/v35/SONIC_VAL_DESIGN.md) tại e86c43c517. Mẫu chọn bộ tách gồm 24 bài và phép so H-C1 chính dùng checkpoint đã khóa ở w=0,50.

1. STATE_C2.md và NEXT_ACTIONS.md.
2. ~/Documents/ChatGPT/sc203-lanes/INBOX_C2.md và ACCOUNT_LEASES.json.
3. DECISIONS.md, LEARNING_v33.md, IAD_DESIGN.md khi có.
4. Kiểm STOP hiện hành → đĩa → push → đối soát API mọi job trước submit → một dispatcher C2 dưới caffeinate -i.

Antigravity dùng hàng đợi chung AG_QUEUE.md theo K7 v34. C2 tiếp tục công việc sau khi gửi yêu cầu.
Nhánh N của Method B vẫn đóng; không mở V/T. Không đọc DEV_GATE/CONFIRM/OFFICIAL
hoặc kết quả test60 để chọn thiết kế. Harness v33 do C3 sở hữu; C1 tích hợp và sở hữu lease hiện hành (v4: vyonle đã chuyển sang C4).
