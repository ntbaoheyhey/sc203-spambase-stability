# K2 — định danh feature mô tả trước khi chấm pilot

Ngày 17/11/2026, sau submit inference nhưng trước mọi scorer K2. Đây là sửa ánh xạ tên feature bằng code, không đổi cohort, arms, lựa chọn biến thể hoặc gate chính trong K2.md.

Đã kiểm `src/v25/toolkit/artifact_features.py:109–114`: E3 của implementation cũ là 1 trừ trung bình tương quan envelope tám dải tần 2–20 kHz. Nó không phải bộ đếm impulsive crackle. E5 tại :126–137 dùng derivative peak count, quiet-HF flatness và crest; feature tổng hợp E5 mới gần với ý “crackle” trong REQUEST. Không sửa implementation hoặc gọi E3/E5 là nhãn được xác thực; 0 ears đã adopted vẫn giữ nguyên.

Chấm cả E3 và E5 nguyên byte bằng `basic_compare(candidate, C, codes=['E3','E5'])` trên raw common support1320960 của hard/peak/L1/L5 và carry variants. Lưu source-level score, availability, derivative counts, flatness và SHA code; không dùng feature này để chọn variant. Factory phải đối chiếu SHA với các gói ear-pair full40 đã hoàn tất.

Aggregate mô tả Pearson và Spearman giữa tỷ lệ over-range trước policy và từng feature E3/E5 theo source, riêng arm/chunk/whole hoặc carry-tail. Báo n và missing; variance bằng0 hoặc n<3 thì NA. Không p-value, không claim nguyên nhân hoặc nhãn “present”, không làm thêm injection/ear/threshold. Primary PQ/ViSQOL và nửa chọn/xác nhận không đổi. Tất cả numerical work trên Kaggle.
