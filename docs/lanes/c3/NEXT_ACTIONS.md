# Công việc C3-v34

- DONE. Đã khóa split theo nguồn, gom DEV_FIT32, giao baseline 19 loại và năm nhóm, bảng nguồn × arm × metric, E0 theo mask FOCUS, bốn biên NI, K4 oracle E2 tại PQ khớp và pilot power. C, X, Cv_FLOAT, S có PQ trên cả 224 cặp. Gói mới nhất đã giao C1 nằm trong `outputs/lanes/c3/devfit32_v34/sc203-c3-v34-refpq-summary-r1/`.
- IN PROGRESS. Thu `e3-pq-fast32-r2`, `e3-visqol-clap32-r1`, `blend32-r1`, `reference32-complements-r1` của vanthinhh và `blend32-recovery-r1` của cementtttt. Có checkpoint ở cả session ERROR thì giữ từng thành phần đã ghi. E3 PQ/fast r1 đã thu, có 0 điểm. Reference32-r1 đã ghép đủ 1.204 bản ghi.
- IN PROGRESS. C2-105 ở 1771d7feed bổ sung IAD-shuffle trên cùng 224 cặp. Thu `shuffle32-r1` và `shuffle-donor-r1` của cementtttt. Ghép E3 đúng X từng w, dùng lại điểm ở các cặp có PCM đồng nhất. Phép chiếu nguồn cho và hai hiệu MSE dùng support stereo [0, 1320960). Giao bảng theo nguồn và CI95.
- IN PROGRESS. Dùng `refresh_scores_v34.py --e3` để xuất bảng paired và bảng loại khi có kết quả. Đường blend dùng đủ alpha trên cùng nguồn, dựng lại từng draw và ghi số draw thiếu giao. Chạy FAD riêng khi có embedding, rồi joint-GO khi đủ DFT0 và các guard. Các mốc 90 và 256 chưa phải cỡ mẫu G1.
- IN PROGRESS. Endpoint vocal ba separator đã pin. Số liệu r2 gồm 333 khoảng cách. Khi đủ tài nguyên, bổ sung E3 đúng X, shuffle, blend và các tham chiếu trên 17 nguồn theo checkpoint đã lưu.
- IN PROGRESS. Đầu vào DEV_GATE đã stage đủ 300 nguồn. Có 123 latent từ r1/r2, 17 nguồn đủ bảy biến thể. Làm tiếp phần còn thiếu theo thứ tự FOCUS khi xác minh được GPU. C1 chưa khóa G1_RULE và chưa mở gate.
- IN PROGRESS. Thu `ext-resume-r1` trên vanthinhh, cập nhật license theo từng track mới. EXT chỉ đánh giá. Hiện đã đối chiếu 58 track theo SigSep. Ba yêu cầu cho A đã gửi và các đính chính đã nhập.
- NOT STARTED. Chấm DFT0 thực dụng, IAD-S và POST mở rộng khi lane tạo arm giao đủ input. Giữ bản nháp MUSHRA cho P3. CONFIRM và OFFICIAL theo điều kiện đã khóa.
