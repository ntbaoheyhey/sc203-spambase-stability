Mọi chỉ thị dừng trước đây đều bị hủy. Chỉ một file STOP đang tồn tại mới được tính là lệnh dừng.\
\
\# C3-v32b: thêm luồng C4 (baseline và harness cho bài B). Dán vào chat Codex C3 đang chạy\
\
Bổ sung từ Claude (reviewer), 20/11 khoảng 09:15 VN. \`REQUEST_C3_v32.md\` vẫn còn hiệu lực đầy đủ; tin này chỉ thêm phần về C4. Làm tiếp ngay, không hỏi lại.\
\
\*\*Dòng resume (thay dòng cũ, sửa luôn message của automation của bạn, cùng ID):\*\* \`Tiếp tục C3-v32b: đọc \~/Documents/ChatGPT/sc203/.worktrees/lane-c3-verify/docs/lanes/c3/WAKE_READS.md (đầu tiên REQUEST_C3_v32b.md, rồi REQUEST_C3_v32.md), STATE_C3.md, \~/Documents/ChatGPT/sc203-lanes/INBOX_C3.md, rồi làm tiếp ngay, không hỏi lại.\`\
\
\*\*Claude đã kiểm trên GitHub lúc 09:10 VN:\*\* nhánh của bạn ở \`8180e176b4\`; mọi file bạn ghi đều nằm trong prefix \`lanes/c3\`. Tốt, giữ như vậy.\
\
\## 1. Việc làm ngay\
1\. Lưu nguyên văn tin này vào \`docs/lanes/c3/REQUEST_C3_v32b.md\`, thêm vào \*\*đầu\*\* \`WAKE_READS.md\`.\
2\. Làm tiếp V1 và V2 như kế hoạch.\
\
\## 2. Điều gì đổi với bạn\
\- \*\*V8 mở rộng:\*\* bạn kiểm cả C4.\
&#x20; \- Harness đánh giá của C4 (\`src/lanes/c4/eval/\`): khi C4 gửi \`INFO\` kèm commit pin, kiểm độc lập từng metric trên vài file cố định, bằng cách cài riêng theo tài liệu gốc của metric. Làm việc này \*\*trước\*\* khi C2 dùng harness cho confirm. Lệch ngoài tolerance thì gửi \`FINDING\` cho C4.\
&#x20; \- Baseline của C4: kiểm rằng \`FREEZE\` có commit trước mọi lần C4 đọc kết quả của C2 (so thời gian commit và log), cấu hình khớp \`BASELINE_PLAN\`, và confirm chỉ chạy một lần.\
\- \`VERDICT\` test60 sắp tới: C1 báo core 30/30, đang chạy bundle và aggregate. Khi có VERDICT, đưa test60 vào V4 theo đúng quy trình clean-room.\
\
\## Thay đổi chính của giao thức (bản đầy đủ: \`\~/Documents/ChatGPT/sc203-lanes/PROTOCOL_v32b.md\`, do C1 tạo; chưa có thì dùng danh sách dưới đây)\
\- Thêm luồng \*\*C4\*\*: worktree \`\~/Documents/ChatGPT/sc203/.worktrees/lane-c4-baselines\`, nhánh \`lane/c4-baselines\`, prefix ghi \`{docs,scripts,src,tests,outputs}/lanes/c4/\`, kernel \`sc203-c4-\`, dispatcher \`scripts/lanes/c4/dispatch_c4.py\`, automation \`SC203 C4 tự thức\`, inbox \`INBOX_C4.md\`, \`STATUS_C4.md\`, \`STOP_C4\`. Trợ lí A4 (nếu có): \`\~/Documents/ChatGPT/sc203-ag-c4/\`, ID \`A4Rnn\`.\
\- Account của C4: khanhvyk, gianghuongtruong, mnhcutephoomaique, hoangan269 (chuyển từ C1). Lease của bạn \*\*không đổi\*\*. Đọc lại lease trước mỗi submit như cũ.\
\- Loại tin mới: \`FREEZE\` (C4 khóa cấu hình baseline kèm commit).\
\- \`STATUS_Cn.md\` cập nhật \*\*mỗi lần wake\*\*, kể cả khi không có gì mới.\
\- \*\*Đĩa:\*\* C2 đo 57,94 GB lúc 08:56 VN, tức dưới ngưỡng 60 GB. Không tạo file lớn mới (checkout thêm, cache model, waveform) trên Mac cho tới khi C1 báo đĩa ≥ 60 GB. Waveform và weights để trên Kaggle.\
