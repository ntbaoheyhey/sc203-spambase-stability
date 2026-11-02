# RUBRIC CỨNG (ĐỀU PHẢI ĐẠT MỚI "DONE")
A. Tái lập
 A1. `make test` (hoặc lệnh tương đương) chạy sạch trên máy mới, tất cả test pass, không đường dẫn tuyệt đối nào trong repo (kiểm bằng kiểm tra prefix thư mục người dùng bằng scanner trong scripts/final_check.py trả rỗng).
 A2. `make reproduce` tái tạo mọi bảng và hình của báo cáo từ dữ liệu thô; so sánh hash/giá trị với bản trong báo cáo, sai khác < 1e-6 hoặc có giải thích.
 A3. Có `environment.lock` (phiên bản đóng băng) và manifest hash của dữ liệu/checkpoint.
B. Thống kê
 B1. Mọi so sánh chính có CI 95% bootstrap theo cụm bài hát và p đã hiệu chỉnh Holm.
 B2. Có kiểm tra công suất: nếu CI chứa 0 thì kết luận là "không phân biệt được", không phải "có tác dụng".
 B3. Có phân tích độ nhạy với seed và với việc loại 1 bài hát (leave-one-song-out).
C. Chống rò rỉ và gian lận
 C1. Test tự động chứng minh không trùng bài hát giữa val và test.
 C2. PREREGISTRATION.md có commit trước log chạy xác nhận (kiểm bằng git log, thời gian commit).
 C3. Test chỉ được chạy một lần cho cấu hình chốt; ghi hash của cấu hình.
D. Báo cáo (Word + nguồn LaTeX/Markdown)
 D1. Cấu trúc: tóm tắt, giới thiệu và câu hỏi, giả thuyết, phương pháp, kết quả, phân tích thất bại, hạn chế, kết luận. Tóm tắt phải nêu cả kết quả validation và test, kể cả khi xấu.
 D2. Mỗi giả thuyết ghi rõ: đạt / không đạt / không kết luận được, kèm CI.
 D3. Mục "Hạn chế" nêu thật: kích thước mẫu, chỉ CPU hay GPU, checkpoint có sẵn, khác biệt dữ liệu.
 D4. Mọi hình có trục, đơn vị, chú thích; mọi con số có nguồn CSV.
 D5. Tối thiểu 12 tài liệu tham khảo thật, kiểm tra từng cái tồn tại (DOI hoặc URL); không bịa trích dẫn.
E. Demo
 E1. Xuất đủ 8 nguồn từ ít nhất 3 bản phối khác nhau; mỗi stem có kiểm tra tự động (độ dài, tần số lấy mẫu, không im lặng, không trùng stem khác với tương quan > 0,98).
 E2. Stem keyboards (hoặc stem nào lỗi) phải được xử lý hoặc ghi nhận lỗi có số liệu.
F. Chất lượng mã
 F1. Độ phủ test >= 80% cho `src/`, lint không lỗi.
 F2. Có test hồi quy cho các số liệu then chốt của pilot cũ để chứng minh không vô tình làm đổi kết quả gốc.
G. Tự phản biện
 G1. Viết `docs/RED_TEAM.md`: liệt kê >= 10 cách kết quả của bạn có thể sai hoặc gây hiểu lầm, và với mỗi cách đã kiểm tra gì.
 G2. Ghi rõ các tiêu chí đã trượt (nếu có) và lý do; không được sửa rubric để đạt.

# CHỈ ĐƯỢC BÁO DONE KHI
Chạy `scripts/final_check.sh` in ra bảng A1..G2 với PASS/FAIL cho từng mục, tất cả PASS, kèm hash commit. Nếu có FAIL thì trạng thái là "CHƯA DONE", liệt kê mục FAIL và kế hoạch. Bản báo cáo cuối phải liệt kê: file đã đổi, việc đã chạy thật, việc chưa chạy, và thời gian chạy từng thí nghiệm.
