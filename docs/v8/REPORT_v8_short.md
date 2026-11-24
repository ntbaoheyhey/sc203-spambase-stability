# v8-AUTO — trạng thái bị chặn, chưa có kết luận R2

Snapshot cuối 07/11/2026, **20:02:55 giờ Việt Nam (13:02:55 UTC)**. Nhánh `research-v5-panel`; output `outputs/v8_20261107T051659Z`.

**(a) Đã xác minh.** Worktree thực tế `sc203/.worktrees/research-v5-panel`; đường dẫn được nêu ban đầu hiện ở `orchestrator-sc203`. Không có `STOP` tại gốc đang làm. Lúc 15:26 đã đếm **474/474 nguồn**, 474 receipt và tính lại SHA256 **948 FLAC, hai archive**, đều khớp; mỗi shard local 237 nguồn. Các khóa R1/adapter/analysis vẫn khớp khi kiểm lại 20:02; không giải mã PCM hay tính lại hash audio lần nữa sau gián đoạn.

- Lúc 15:27: uploader **99120/4531**, launcher **9210**, analysis **11544** mỗi loại một bản; helper s2 **99579** là cha của 4531. Đã SIGSTOP riêng 9210 theo đồng ý trong chat, kiểm **Ts**, giữ uploader chạy khi đó.
- **Lúc 20:02: cả năm PID đều không còn tồn tại**, không tìm thấy process script nghiên cứu. Không tự khởi động lại. Chưa biết nguyên nhân/thời điểm kết thúc.
- Hai dataset vẫn thiếu `upload.json`/`verified.json`; hai `r2-s*/verification.json` cũng thiếu. Vị trí đọc local lịch sử s1 **90,58%**, s2 **83,66%** không chứng minh máy chủ nhận đủ.

**(b) Giả định/chưa làm.** Chưa xác minh kết quả upload hoặc inventory GPU remote. Không có submission-intent GPU local; ledger chưa có attempt v8. Chưa chạy audit 1422 dòng, sáu bootstrap FAD, aggregate/report, F, quyết định R3 cuối hoặc hoàn tất R4; không chạy test mới/E/train. `COHORT_DIAGNOSTIC` chỉ mô tả, chưa giải thích nguyên nhân. Chưa có kết luận R2.

**(c) GPU.** Ledger **23,693540 T4-giờ**; trần có hiệu lực **36**, còn **12,306460**; với dự phòng 2 giờ, còn **10,306460** tới gate 34. R2 tối đa 7 giờ đã gồm margin 25%; tổng dự toán 30,693540. Đây là dự toán, không phải số đã chạy. Ledger/code vẫn ghi 60/58: chưa được dùng làm quyền gửi GPU.

**(d) Blocker cần quyết định.** B4: probe metadata lúc 15:00:17 ghi **403 cả hai dataset**; không chứng minh dataset vắng mặt hay upload thất bại. B5: chưa có đồng ý dùng tài khoản `aajayagh`/`lquangnhtt`, gate cũ 60/58 trái trần 36. B6: uploader/launcher/analysis đã không còn sống nhưng không có receipt hoàn tất. Không retry, SIGCONT hay tạo process thay thế; mọi intent/partial được giữ.

**(e) Đề xuất tiếp theo.** Đối soát chỉ đọc kết quả hai intent cũ trước mọi quyết định recovery; không gửi lại. Cần quyết định người dùng về recovery, quyền tài khoản và gate 36 trước GPU. Chỉ sau hai shard R2 được công nhận mới analysis → F → R3/R4.

Bằng chứng mới nhất: `post-interruption-check-20261107T130255Z.json`, SHA256 `68040554da886185c2ec6cb8768da43c864393e223dcd5868e87ac8ea2242975`. Kiểm hash lịch sử: `status-check-20261107T082626Z.json`; phần process phải đọc kèm `process-check-20261107T082701Z.json` sửa bộ lọc `ps comm` bị cắt ngắn. Receipt SIGSTOP: `launcher-suspended-20261107T082531Z.json`. Tất cả trong output; không sửa/xóa receipt cũ.
