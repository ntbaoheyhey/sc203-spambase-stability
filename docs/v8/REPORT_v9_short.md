# v9 — Phase A hoàn tất, chờ quyết định

07/11/2026, 20:11 Việt Nam. Nhánh `research-v5-panel`, nối từ `f60869e`; output `outputs/v8_20261107T051659Z`. Nguồn cho các kết luận: [reconcile JSON](../../outputs/v8_20261107T051659Z/reconcile-readonly-20261107T131115Z.json) và [bản giải thích](../../outputs/v8_20261107T051659Z/reconcile-readonly-20261107T131115Z.md); SHA256 JSON `fdf0725b986388e386eb71b91926ce9d3519b97792627f8000674f3dd96bb455`.

**Đã xác minh.** Không có `STOP`. Kiểm lại **474/474 nguồn, 474 receipt, 948 FLAC**, SHA256 đều khớp; hai archive còn nguyên và khớp chuỗi intent→build→archive. S1 3.151.064.995 byte, s2 3.121.148.054 byte. Ba khóa R1/adapter/analysis khớp. Năm PID cũ đều vắng; không có script nghiên cứu đang chạy. Hai shard vẫn thiếu `upload.json`/`verified.json`; không có submission-intent GPU local và ledger chưa có attempt v8. Không suy ra trạng thái GPU remote.

**Giả định/chưa xác minh.** Nguyên nhân process kết thúc **không xác minh**: receipt chỉ chứng minh SIGSTOP riêng launcher, không chứng minh OOM/kill/đóng phiên hoặc 403 làm uploader chết. Hash recovery ghi sau khi process bắt đầu không chứng minh code đã nạp trước sửa `finish()`; launcher/analysis có mốc log sau commit nhưng thiếu launch-time hash. Không có bằng chứng R2 driver mới đã chạy. Chưa kiểm remote, chưa giải mã PCM lại, chưa chạy test/aggregate/F/R3/R4/E/train.

**Intent/H9.** Archive/intent hợp lệ để đối soát, không phải quyền gửi lại hay bằng chứng session resume còn sống. S1 có recovery #1: **1/2 H9, guard code 1/1 đã hết**. S2 **0/2 H9**. Cả hai phải đối soát remote trước khi biết có cần recovery; không tạo ref mới hoặc xóa intent.

**GPU.** Ledger **23,693540/36 T4-giờ**; còn **12,306460**, hoặc **10,306460** sau dự phòng 2 giờ/gate 34. R2 ≤7 đã gồm margin 25%; tổng dự toán 30,693540, chưa phải số đã chạy. Ledger/mã hiện vẫn dùng 60/58; **chưa sửa gate hoặc tạo gate-amendment** trong Phase A.

**Blocker cần người dùng.** Chưa có đồng ý dùng API/upload/GPU của `aajayagh` hay `lquangnhtt`. Receipt metadata lịch sử có 403; không xác nhận kết quả upload. Năm lựa chọn và khuyến nghị đã chuẩn bị trong [DECISIONS_v9.md](DECISIONS_v9.md): quyền aajayagh (không cần lquangnhtt), recovery có giới hạn/ref cũ, giữ 36/34, kiểm quyền token, chấp nhận cohort hiện tại là tái lập một phần.

**Bước đề xuất.** Người dùng trả lời 1–5; chưa chạy Task 3 trước đồng ý bằng chữ 1–3. Sau đủ quyền mới đối soát API; 403/429/hash lệch thì dừng. Chỉ triển khai tuần tự và qua gate đã sửa bằng receipt, giữ mọi khóa khoa học.

Lượt này chỉ đọc chứng cứ local và ghi tài liệu/receipt: **0 API Kaggle, 0 upload, 0 GPU submission, 0 pipeline launch/retry/signal**. Không sửa ledger, mã hoặc khóa; dừng sau commit/push và cập nhật body draft PR #4.
