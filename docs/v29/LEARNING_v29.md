# Học trước thí nghiệm định vị lỗi v29

Trạng thái: đang đọc nguồn; chưa chọn separator, chưa khóa cohort và chưa viết mã thí nghiệm. V0 KILL giữ nguyên. K-track giữ gate/seed cũ. Nguồn và phần thực đọc sẽ được ghi cho từng kết luận; output A chỉ là ứng viên trước kiểm độc lập.

## L1 — Separator mở, weights, license và triển khai
AGR37 đang crawl năm họ model; Codex kiểm nguồn quyết định, không coi model name hoặc SDR ranking là lựa chọn.

## L2 — Robustness downstream trên dữ liệu degraded
Cần phân biệt chất lượng MUSDB clean-mixture với stability trên degradation SC203; chưa có tiêu chí chọn được khóa.

## L3 — Pseudo-reference và sàn lỗi separator
Câu hỏi thiết kế phải giải quyết: resum error và disagreement đo được gì khi không có stem thật? Không giả định residual sum identity chứng minh separator đúng; không quy causal error chỉ từ đồng thuận hai model.

## L4 — Codec vocal và đặc trưng tự động
AGR38 đang crawl; chỉ dùng đặc trưng có định nghĩa, validity domain và missingness rõ. Không dùng E1 như nhãn robotic đã validated hoặc human listening.
