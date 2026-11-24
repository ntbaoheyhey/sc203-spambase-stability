# K3 — khôi phục scorer, không đổi phép đo

17/11/2026. `aajayagh/sc203-v26-k3-score-pilot-p0-r1` ERROR sau khi common support hoàn tất đủ bốn nguồn; full support chưa có metric. Log kết thúc ở `Metrics.__init__` khi mở `metric-setup.json` bằng mode x lần thứ hai. Kết quả common, registry và hash được giữ nguyên; không coi package lỗi là pilot hoàn tất hoặc lấy common thay cho primary full.

Remedy 1: wrapper chuyển setup receipt của từng support vào chính thư mục support sau khi scorer trả kết quả. Không sửa `metric_runtime.py`, `paired_score_worker.py`, evaluator binding, windows, arms, precision, cohort hoặc gate. Fixture Kaggle kiểm hai lượt không đụng file và cả hai receipt được giữ; kiểm reuse không gọi metric; từ chối pin không tồn tại.

Part0 r2 mount kết quả common đã sealed/hash từ r1, sao chép byte nguyên cùng mọi file được result ghim, rồi chỉ chạy full. Parts1–3 r1 chưa submit được giữ với trạng thái SUPERSEDED_PRE_SUBMIT sau exact-ref absence readback; parts mới r2 chạy cả hai support với wrapper sửa. Không hủy hoặc ghi đè ref đang chạy/COMPLETE. Trước prepare r2, fixture mới phải PASS và source hash wrapper khớp. Giữ tối đa ba remedies cho cùng lỗi, không dùng retry để chọn outcome.

Aggregate K3 đọc đúng r2 refs và tiếp tục yêu cầu cả common/full; source hashes scorer/model cũ giữ nguyên. Các scale scorer K3 sau này dùng wrapper sửa và đầy đủ supports. K2 đang RUNNING chỉ có một support nên không bị lỗi này; không chạy lại K2.
