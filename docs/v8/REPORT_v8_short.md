# v8-AUTO — trạng thái bị chặn, chưa có kết luận R2

Snapshot 07/11/2026, 15:27 giờ Việt Nam (08:27 UTC). Nhánh `research-v5-panel`; output `outputs/v8_20261107T051659Z`.

**(a) Đã xác minh.** Worktree thực tế là `sc203/.worktrees/research-v5-panel`, theo cwd của bốn PID; đường dẫn `~/sc203-spambase-stability` hiện ở nhánh `orchestrator-sc203`. Không có `STOP` tại hai gốc. Đủ **474/474 nguồn**, 474 receipt; tính lại SHA256 của **948 FLAC và hai archive**, khớp receipt/build. Mỗi shard local có 237 nguồn; các khóa R1 (12 file), adapter (3), analysis (5) đều khớp. Không giải mã PCM lại trong lượt này.

- Uploader s1 **99120**, s2 **4531**, launcher **9210**, analysis **11544**: mỗi loại một bản. Helper s2 **99579** là cha của 4531. Không có downloader hoặc `continue_r2.py` đang chạy trong kiểm kê.
- Đã SIGSTOP riêng **9210**, xác minh trạng thái **Ts**, theo đồng ý rõ ràng trong chat lúc 15:25. Hai uploader còn sống; analysis đang chờ. Không khởi tạo upload/GPU/process pipeline mới, không sửa code/ledger/khóa.
- Cả hai dataset vẫn thiếu `upload.json` và `verified.json`; cũng chưa có hai `r2-s*/verification.json`. Vị trí đọc file local lúc 15:26: s1 **90,58%**, s2 **83,66%** — không phải tỷ lệ máy chủ đã nhận.

**(b) Giả định/chưa làm.** Chưa xác minh upload thành công hoặc inventory GPU remote trong lượt này. Không có submission-intent GPU trong output local; ledger chưa có attempt v8. Chưa chạy audit 1422 dòng, sáu bootstrap FAD, aggregate/report, phán F, quyết định R3 cuối hoặc hoàn tất R4; không chạy test mới, E hay train. `COHORT_DIAGNOSTIC` chỉ mô tả thành phần, chưa giải thích được nguyên nhân sai khác metric. Chưa có kết quả R2 để phán khớp/không khớp.

**(c) GPU.** Ledger **23,693540 T4-giờ**; trần có hiệu lực **36**, còn **12,306460**; với dự phòng 2 giờ, còn **10,306460** tới gate 34. R2 tối đa 7 giờ đã gồm margin 25%; tổng dự toán 30,693540. Đây là dự toán, không phải số đã chạy. Ledger/code vẫn ghi 60/58: chưa được dùng làm quyền gửi GPU.

**(d) Blocker cần quyết định.** B4: receipt đọc metadata lúc 15:00:17 ghi **403 cho cả hai dataset**; không phải lỗi mới từ uploader, không chứng minh dataset không tồn tại. Không retry. B5: chưa có đồng ý dùng tài khoản `aajayagh`/`lquangnhtt`, đồng thời gate cũ trái trần hiện tại. Launcher đã bị treo, **không SIGCONT** trước khi có quyết định về quyền tài khoản và phương án gate 36 được kiểm chứng. Chưa có đồng ý nâng trần.

**(e) Đề xuất tiếp theo.** Để hai uploader hiện tại hoàn tất intent cũ; lượt sau chỉ đọc receipt. Giữ launcher treo; giải quyết B4/B5 trước GPU. Chỉ khi R2 hai shard được công nhận mới tiếp tục analysis → F → R3/R4 theo khóa.

Bằng chứng: `status-check-20261107T082626Z.json` (SHA256 `b9c2a3271f7faa5f61e97c1f2dc34d738f39471b6303130df7e3dc8637ff7cad`), `process-check-20261107T082701Z.json`, `launcher-suspended-20261107T082531Z.json` trong output. **Phải đọc process-check kèm status-check:** bộ lọc cột `ps comm` bị cắt ngắn đã trả sai số process bằng 0; receipt bổ sung sửa phần process bằng full args/cwd, giữ nguyên receipt gốc và các kiểm hash.
