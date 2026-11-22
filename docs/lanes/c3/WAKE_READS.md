HANDOFF_v35.md
REQUEST_C3_v34.md

SC203-20261122-FILEONLY-R1-C3 trong ~/Documents/ChatGPT/sc203-lanes/INBOX_C3.md điều chỉnh cách liên lạc và thứ tự công việc. Mỗi lần thức đọc các mục mới và tệp được trỏ đến. Ghi trọn nội dung vào OUTBOX_C3.md trước, rồi thêm con trỏ cùng ID vào INBOX của lane nhận bằng khóa tệp. Dùng lane_c3.recover_pointers() để hoàn tất con trỏ bị gián đoạn. Giữ kết quả và việc cần xử lý trong tệp.

1. Đọc HANDOFF_v35.md trước REQUEST_C3_v34.md, rồi đọc STATE_C3.md, NEXT_ACTIONS.md và ~/Documents/ChatGPT/sc203-lanes/INBOX_C3.md mỗi lần thức, sau compaction hoặc khoảng trống 15 phút, trước khi tiêu GPU và trước khi báo số.
2. Kiểm tra STOP, STOP_ALL, STOP_C3 và dung lượng đĩa theo K0.
3. Đọc NEXT_ACTIONS.md, HANDOFF_C3.md, DECISIONS.md và lease hiện hành. REQUEST_C3_v33.md là tài liệu lịch sử.
4. Đối soát ref Kaggle và kết quả trước khi submit. Duy trì một dispatcher C3 dưới caffeinate -i và dùng lại automation C3.
5. Làm theo thứ tự v34, dùng đúng 32 nguồn DEV_FIT để so cặp. Giữ bảng IAD theo loại đến khi C1 khóa FOCUS. Dữ liệu DEV_GATE, CONFIRM, OFFICIAL và test60 tuân theo quy tắc trong REQUEST_C3_v34.md.
6. Theo v35, đọc SELF_REVIEW và gửi C1 một dòng ý kiến. K4 áp dụng cho các số vào bài và báo cáo thầy. Bảng D3 hai nguồn là pilot cho tới khi có kết quả panel đã khóa. Lịch 15 phút trong chat này phụ trách các lần tự thức.
7. Theo SC203-20261122-C3, đọc [định hướng hai nhánh của Bảo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e86c43c5171c26214ea84aa6e76497b2f732548b/docs/v35/DINH_HUONG_NGHIEN_CUU.md) và [thiết kế C1-163 đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/b869ec0ad0330e5d3a6e713b0846dfc15d08cb41/docs/v35/C1_163_EXT.md). Dùng chung X, S và latent PR5 của cùng 160 biến thể cho bảng X/C/Cv/S và cho phép so H-C1 với blend.
8. Với C1-165/166, đọc [thiết kế SonicMaster VAL đã tích hợp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/e86c43c5171c26214ea84aa6e76497b2f732548b/docs/v35/SONIC_VAL_DESIGN.md). Dùng riêng 24 bài chọn bộ tách. Đọc chỉ số cỡ mẫu theo nguồn ở `outputs/lanes/c3/sonic_val_v35/panel_counts.csv` và tin C1. Phần thiết kế dùng metadata VAL và pilot DEV_FIT.

9. Theo C1-170/171, đọc docs/v35/sonic_val/pipeline.json và evaluation.jsonl ở pin C1 3696f8f3b9. Giữ riêng selector 24 bài và dữ liệu đánh giá đã khóa. C2-195/C4-v35-015/016 nhận locator và số liệu qua hộp thư tệp.
10. C1-173 ghi cách kiểm session khi một ref trả HTTP 404. C1-174 cho phép chấm riêng ba chỉ số của X trên C1-171 và chỉ giao metadata kỹ thuật trước quyết định selector. Việc so hash PCM của hai vai trò dùng nguồn gốc C và độc lập với điểm mô hình.
11. Theo C1-176/177, ghép thời gian selector từ các lần chạy gốc của C2/C4. Với VAL, dùng row_id và cân đều bài trên các hàng ghép trong từng panel. Trước quyết định selector, chỉ giao độ phủ kỹ thuật C1-174.
12. Theo C1-178, ghép credit đã xác minh trên chính các hàng đủ của từng phép so. C1-180/181 đã chọn đo thời gian bằng PR5 r2 riêng trên cementtttt, kiểm hai T4 trước render và gắn ref C2 thực. Giữ PR5 v1 cho chất lượng.
13. C1-183 đã mở chấm kín S, nội điểm, H-C1 và giọng VAL khi READY; dùng lại X/S từ nguồn đúng. Trước quyết định selector chỉ thu status/coverage kỹ thuật. Giữ ưu tiên slot cho chuỗi thời gian hai T4.
14. C1-184 yêu cầu cùng SHA-256 của ứng viên và bản sạch trên hai số đo hữu hạn trước khi ghép PQ với khoảng cách giọng. Dùng bảng đã sửa khi tính lại trên Kaggle, giữ lý do và mẫu số riêng của từng bộ tách.
15. C1-185 giao bảy cặp VAL–POOL_TRAIN có đoạn chồng trong CSV đã khóa ở 812e1afd9f. Dùng gt_flac trên Kaggle. Kết quả danh tính đi qua tệp cho C1 áp quy tắc nhóm bản thu. C2-211 đã nộp lượt chất lượng selector v1, chấm khi C2 phát hành waveform.
16. C1-186/C1-186-PIN khóa danh sách phân tích ở 541cd94dc9. Hai bảng VAL lọc theo row_id trong evaluation_c1_186.jsonl trước khi ghép, đếm bài và lấy mẫu. Stage, shard và checkpoint đã nộp dùng định danh C1-171. C1-187 đã giao độ chính xác thiết kế ở cỡ mẫu mới. C1-188 dùng fixture offline ở cả nhánh C3 và nhánh tích hợp. Lượt thời gian selector r2 dừng ở bước kiểm thiết bị. C1-189 yêu cầu bằng chứng hai T4 hiển thị trong CUDA trước lượt thay thế. Đọc NEXT_ACTIONS và thư mới.
17. C1-163 Phần I trên 40 bài đã giao C1 qua C3-EXT-QUARTET40-K4-R1-C1. Tiếp tục phần H-C1 so với blend và SonicMaster VAL theo NEXT_ACTIONS. Timing r2/r3 cùng dừng ở 0 hàng, C1-190 giao bộ chạy PR5 cho C2 dùng trong phép đo hai chặng. Đọc C3-C1-190-PR5-INPUTS-R1-C2 cùng thư trả về khi bàn giao runner.
