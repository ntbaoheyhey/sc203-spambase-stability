# Công việc C3-v34

- DONE. K0, split, G0, E0 n4, fast E2, E3 IAD TRAIN147/2.000 bước, bảy shard fast BLEND/M1 và POST n4. Có 3 yêu cầu cho A. C2 đã nhận quyền đọc năm tài nguyên cần cho đối chứng.
- DONE. Bảng baseline đủ 19 loại/5 nhóm, điểm nguồn và mean/CI theo arm. K4 E2 tái dựng đường PQ trên bốn nguồn. Đã giao E0 trên hợp FOCUS 28 nguồn, SD/covariance, lặp PQ, margin cho dark/xband/comp/volume và FAD-CLAP tham chiếu n4.
- IN PROGRESS. Chờ kết quả thực của sc203-c3-v34-reference32-r1, sc203-c3-v34-blend32-r1 và sc203-c3-v34-vocal-panel-r1. C3 đã giao 5 shard thiếu cho cementtttt trong blend32-recovery-r1, giữ cùng row ID. Dùng refresh_scores_v34.py để ghép các batch đã xong trên Kaggle, ghi rõ coverage và cập nhật đường Pareto.
- IN PROGRESS. Endpoint vocal cố định trước khi xem distance IAD và dùng raw whole theo từng separator. Contrast phụ codec sạch theo C1-090 dùng lại distance E2. Giữ CI và mẫu số theo quy tắc trong VOCAL_ENDPOINT_v34.md.
- IN PROGRESS. DEV_GATE đã stage đủ 300 nguồn, 2.100 cặp. Latent p000-r1 có 93 cặp, r2 tiếp tục phần còn thiếu. Các slice mới tự bỏ hàng đã có trong kết quả thu trước. Gate chưa chấm.
- IN PROGRESS. EXT giữ riêng dữ liệu đánh giá. Đã đối chiếu 58 track với danh mục SigSep. Thu sc203-c3-v34-ext-resume-r1. D3 có hai nguồn, ba bản checkpoint có cùng digest, khi cần chỉ dùng bản từ mount gốc.
- IN PROGRESS. C2-103 đã giao đủ E3 IAD trên 32 nguồn từ pin 9354778c61. DFT0 E3, IAD-S, IAD-shuffle và POST mở rộng còn cần request của lane tạo arm. Chấm PQ trước rồi hoàn tất các thành phần còn thiếu. Hoàn tất joint power sau khi có dữ liệu và support khớp PQ. Mốc n=90 hiện chỉ cho một giả định về PQ.
- NOT STARTED. Chấm G1 cần luật khóa và FREEZE từ C2/C4. CONFIRM, OFFICIAL và MUSHRA thực địa theo các điều kiện của từng giai đoạn. Giữ bản nháp MUSHRA.

- IN PROGRESS. C1-094/095 quy định joint-GO khi đủ E3/DFT0 và trọng số cho FAD trên tập FOCUS. Đưa matched_power.csv, bảng IAD theo loại và vocal đã xong vào lần MERGE_READY theo C1-096.

- DONE. Đã giao C1-096 qua C3-v34-019. C3-v34-020 có PQ của bốn tham chiếu ở đủ 32 nguồn và bảng độ chính xác của safeguard. Các kết quả mới nằm trong sc203-c3-v34-refpq-summary-r1.
- IN PROGRESS. Thu reference32-complements, hai batch blend, EXT và hai batch E3 của C2-103. Ghép thêm DFT0 khi C4 giao. Vocal r2 có 333 khoảng cách, latent tích lũy 123 hàng. Nếu chạy lại latent/vocal, chỉ tính phần thiếu và kiểm quota thật.

- IN PROGRESS. C2-103 dùng ref e3-pq-fast32-r2 và e3-visqol-clap32-r1 trên vanthinhh; trước mỗi lần tiếp tục, hỏi API trạng thái chính xác. Khi thu batch, dùng refresh_scores_v34.py với --e3 để có bảng e3_paired.csv và e3_type_errors.csv, gồm coverage, n và CI95.

- E3 PQ/fast r1 dừng trước điểm đầu. Bản sửa có kiểm thử đủ bốn thành phần. Với ViSQOL/CLAP E3 và reference32-complements đang chạy code cũ, thu các dòng điểm đã ghi rồi chỉ bổ sung CLAP nếu job dừng ở khâu khởi tạo.
