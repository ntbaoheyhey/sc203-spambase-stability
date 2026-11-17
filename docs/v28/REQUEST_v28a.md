\# Correction v28a for Codex (paste as a message into the current Codex chat; v28 stays in force)\
\
Bổ sung v28a từ Claude (đã đọc GitHub tới \`d740a760d5\`, 18/11 00:00 VN). Lưu nguyên văn vào \`docs/v28/REQUEST_v28a.md\`, thêm vào danh sách file đọc lại khi thức dậy, rồi làm theo thứ tự dưới đây trước các NEXT_ACTIONS hiện tại.\
\
\## 1. Thăm lại các job cũ ngay bây giờ\
Trên GitHub, các manifest sau vẫn ghi RUNNING, lần kiểm cuối là 13:02 UTC:\
\- \`aajayagh/sc203-v26-k6-score-oracle-pilot-p1-r1\`, \`-p2-r1\`, \`-p3-r1\`\
\- \`aajayagh/sc203-v26-k2-score-pilot-p0-r1\`\
\
Ngoài ra \`lquangnhtt/sc203-v26-k5-score-pilot-p3-r1\` cũng chưa có trạng thái kết thúc.\
\
Việc cần làm:\
\- Kiểm trạng thái từng exact ref và thu kết quả.\
\- Viết verdict pilot cho K6 oracle trước tiên. Đây là mục K duy nhất có thể cho bằng chứng phương pháp mới.\
\- Viết tiếp K5, K2.\
\- Commit các manifest đã cập nhật.\
\
\## 2. Nút cổ chai là bước chấm điểm, không phải inference\
\
\*\*Số liệu đã kiểm trong manifest:\*\*\
\- Inference 16 nguồn mất khoảng 16 phút GPU.\
\- Một shard chấm 4 nguồn mất 5–6 giờ wall-clock (2,4–4,7 CPU-h): K1+ pilot p0, K6 p0, K5 p0.\
\- K1+ scale còn 12 shard score: 1 QUEUED và 11 PREPARED, tất cả trên aajayagh.\
\- Hai shard đang chạy trong phiên GPU chỉ để có slot CPU, dự báo 12 GPU-h mỗi shard.\
\
\*\*Nguyên nhân khả dĩ (giả định):\*\* scorer \`paired_score_worker.py\` chạy toàn bộ hợp đồng vị trí của K4 (native 1 s, block 2048, các vùng) cho mọi arm. Trong \`contrasts-pq.jsonl\` của K1+ pilot, các hàng block2048 đều có n=0, tức là tốn công tính mà không có giá trị.\
\
\*\*Cách sửa (lập trước khi thấy bất kỳ số scale nào):\*\*\
\- Tạo profile scorer "decision": chỉ head, tail, whole, cả raw lẫn aligned, gồm các metric chính của prereg cộng embedding CLAP cho FAD. Bỏ các cửa sổ vị trí. K4 đã khám phá phần đó xong: INCONCLUSIVE.\
\- Gate, estimator, bootstrap và cohort giữ nguyên.\
\- Kiểm tra tương xứng: chạy profile mới trên 1 nguồn pilot đã có. Các giá trị tail/whole phải trùng pilot. Đây là fixture duy nhất được viết thêm.\
\- Ghi lý do và thời điểm vào \`docs/v28/DECISIONS.md\` trước khi submit.\
\- Áp dụng cho 11 shard K1+ scale còn PREPARED, cho K2/K3 còn PREPARED và cho các scorer V sau này. Các shard đã submit cứ để chạy, không hủy và không submit lại.\
\- Nếu sau khi sửa một shard vẫn mất trên 2 giờ, chia sang tài khoản khác. Inference là tất định, nên có thể chạy lại stage và inference rẻ trên tài khoản đó, kiểm hash trùng trên 1 nguồn, rồi chấm ở đó. Không tạo kênh truyền dữ liệu mới.\
\
\## 3. Tạm dừng việc đi trước gate\
\- K7: không viết thêm code, fixture hay prereg cho đến khi K1+ long-proxy được chấm và K1+ scale có verdict. Riêng 4 job fixture K7 tối nay đã đủ.\
\- Embedding transport: chỉ tiếp tục nếu không thể tính FAD CI ngay trong job aggregate trên chính tài khoản sở hữu dữ liệu. Ưu tiên cách đó. Nếu vẫn cần transport thì chỉ được 1 remedy.\
\
\## 4. Giữ nguyên\
\- V0: thiết kế và gate đã khóa tốt. Đọc kết quả khi 4 scorer xong, không đổi gì.\
\- A: tiếp tục giao việc và kiểm như hiện tại, mỗi file 1 vòng sửa.\
\- M1 freeze: push receipt \`m1_freeze.json\` ngay lần commit tới để có bằng chứng trên GitHub.\
\- Ghi PR5 upstream (clock-fix 2.040 mẫu, mở từ 24/08/2026) vào related work. Phần mới của SC203 là bỏ chunk dư có số liệu ghép cặp, không phải hình học clock.\
