# Kế hoạch 7 ngày tiếp theo — nhóm SC203

**Thời gian đề xuất:** 23–29/10/2026 (giờ Việt Nam). Đây là tuần làm việc tiếp theo tính từ hôm nay, không phải hạn nộp chính thức. Nếu bắt đầu muộn hơn, dịch toàn bộ lịch, giữ thứ tự công việc.

**Nguồn lực:** 3 người; khoảng 2 giờ/người/ngày, ngày ghép báo cáo có thể 3 giờ. Phân công theo tên hiện có, chưa giả định ai giỏi R hơn. Có thể đổi người phụ trách nhưng mỗi đầu việc phải có một người chịu trách nhiệm cuối cùng.

## 1. Đích đến cuối tuần

Nhóm tự chạy lại được baseline, giải thích được quy trình và bảo vệ được kết luận trước giảng viên. Bổ sung một kiểm tra độ nhạy theo seed, hoàn thiện báo cáo và bài trình bày. Không mở thêm TF-IDF, dataset mới hoặc metric mới trong tuần này.

Điểm xuất phát đã có:

- 100 bootstrap × 7 cấu hình trên Spambase; 57 đặc trưng.
- LASSO stability 0,5135; sáu cấu hình SS khoảng 0,7236–0,8226.
- Kiểm tra hàm đo và tái tạo mẫu đã đạt; chưa có kiểm định chênh lệch chính thức.
- Có mã, dữ liệu, báo cáo Markdown và biểu đồ. Chưa có slide trình chiếu hoàn chỉnh.
- Chưa có bằng chứng cài đặt sạch và chạy lại toàn bộ trên máy một thành viên khác.

Cuối tuần cần có: một bản chạy độc lập có nhật ký; bảng đối chiếu phương pháp với bài gốc; hai lượt seed bổ sung; báo cáo cuối; bộ 8 slide; bảng câu hỏi–trả lời; nhật ký đóng góp và dùng AI.

## 2. Phân công và kiểm tra chéo

| Người | Trách nhiệm chính | Kiểm tra đầu ra của ai | Không được giao hết cho AI |
|---|---|---|---|
| Bảo | Điều phối, đọc paper, xác nhận rubric, ghép báo cáo và slide | Phân tích của Thảo | Tự đối chiếu trích dẫn; hiểu và chịu trách nhiệm câu kết luận |
| Nhật | Môi trường, mã chạy, seed bổ sung, lưu kết quả | Đặc tả phương pháp của Bảo | Thực sự chạy lệnh; đọc log; xác minh cấu hình trước khi chạy |
| Thảo | Chạy lại độc lập, phân tích CSV, kiểm tra hình và giới hạn | Mã và kết quả của Nhật | Tự kiểm tra dữ liệu đầu vào và một phép tính; không chỉ đọc tóm tắt AI |

Bảo giữ danh sách việc chung. Nhật giữ thư mục chạy chính. Thảo dùng bản sao riêng khi kiểm tra. Không để hai người hoặc hai phiên AI sửa cùng một file đồng thời.

## 3. Lịch hằng ngày

### Ngày 1 — 23/10: hiểu bài và khóa phạm vi

**Bảo (2 giờ)**

1. Đọc abstract, phần định nghĩa stability, Section 6.2 và Figure 12; không cần đọc toàn bộ 54 trang trong một lượt.
2. Viết `method-audit.md`: câu hỏi nghiên cứu, dataset, thuật toán, chỉ số, cấu hình, điều biết chắc và điều chưa xác nhận.
3. Tự gửi giảng viên/mentor một câu hỏi gộp: baseline một dataset có phù hợp không; có yêu cầu năm xuất bản, cải tiến, số trang/slide và hạn nộp chính xác không. AI chỉ soạn nháp nếu cần, không gửi thay khi chưa được yêu cầu.

**Nhật (2 giờ)**

1. Đọc README, config.R, R/core.R và scripts/run.R.
2. Vẽ bằng văn bản luồng: dữ liệu → bootstrap ngoài → LASSO/SS → tập đặc trưng → ma trận 100×57 → stability/CI.
3. Kiểm tra đúng family=binomial, lambda.1se, B=100, 100 bootstrap ngoài, cùng dữ liệu ngoài cho bảy cấu hình.
4. Ghi vị trí mã thực hiện từng bước vào `code-map.md`.

**Thảo (2 giờ)**

1. Đọc summary.csv, biểu đồ và report.md.
2. Viết bảng giải nghĩa các cột; phân biệt stability với accuracy, khoảng tin cậy với độ lệch chuẩn, tính lặp lại với độ nhạy seed.
3. Kiểm tra một cấu hình: đếm số đặc trưng trung bình trực tiếp từ ma trận selections.csv, đối chiếu summary.csv.

**Họp 20 phút:** mỗi người giải thích phần mình trong 3 phút, sau đó hỏi chéo. Đạt khi cả ba giải thích được hai vòng lấy mẫu và đầu ra 100×57. Các câu chưa giải thích được đưa vào danh sách học tiếp.

### Ngày 2 — 24/10: chạy lại độc lập

**Thảo (2–3 giờ)**

1. Giải nén bản ZIP vào một thư mục mới trên máy mình; giữ riêng các kết quả tham khảo để đối chiếu.
2. Cài môi trường theo README; ghi hệ điều hành, R và phiên bản thư viện.
3. Trong bản sao này, đổi tên thư mục results có sẵn thành results-reference. Tạo results trống trước khi chạy. Bước này bắt buộc để tránh chương trình chỉ bỏ qua checkpoint cũ rồi tưởng là đã chạy lại.
4. Chạy setup, test, pilot; lưu lệnh và log. Nếu pilot đạt thì chạy full 100 bootstrap và summarize.
5. Đối chiếu các ma trận chọn đặc trưng và bảng tổng hợp với bản tham khảo, không chỉ so hình.

**Nhật (2 giờ)**

1. Hỗ trợ lỗi cài đặt bằng log thực tế.
2. Nếu phải sửa mã, giữ bản gốc, ghi lỗi–cách sửa–ảnh hưởng; chạy lại kiểm tra cần thiết.
3. Nếu hệ điều hành khác dẫn đến khác biệt số học, ghi lại khác biệt và điều tra; không ép tiêu chí trùng tuyệt đối giữa hai môi trường khác nhau.

**Bảo (2 giờ)**

1. Đối chiếu paper, script Housing gốc và code hiện tại.
2. Hoàn thiện bảng ba cột: “bài/script công bố”, “nhóm triển khai”, “ảnh hưởng/chưa biết”.
3. Ghi rõ logistic adaptation, CV theo nhãn, seed theo bootstrap, phiên bản thư viện, số đọc từ hình chỉ xấp xỉ; kiểm định dấu xanh chưa tái lập.

**Đầu ra:** `reproduction-log.md`, log chạy mới, bảng đối chiếu phương pháp. Nếu mất hơn 90 phút cho cài đặt, ghi lỗi cụ thể và dùng phiên hỗ trợ; nếu buộc chạy cùng máy thì gọi đúng là “chạy sạch cùng máy”, không gọi là tái lập trên máy khác.

### Ngày 3 — 25/10: kiểm tra chất lượng và chuẩn bị seed bổ sung

**Nhật (2 giờ)**

1. Bổ sung cách nhận seed và thư mục đầu ra qua tham số, hoặc tạo hai bản sao tách biệt chỉ đổi seed. Ưu tiên tham số nếu có thể kiểm tra rõ ràng.
2. Giữ nguyên seed 1 và kết quả full gốc. Dùng seed 2 và 3 cho hai lượt bổ sung.
3. Với mỗi seed, giữ M=100, B=100, CV=10, bảy cấu hình và mọi thiết lập khác như baseline. Không chỉnh tham số theo kết quả.
4. Chạy pilot nhỏ để kiểm tra routing thư mục, sau đó chạy đủ 100 cho mỗi seed. Kết quả đặt tại results/seed-2 và results/seed-3, mỗi nơi có manifest/log riêng.

**Thảo (2 giờ)**

1. Rà soát các kiểm tra: chọn cố định → 1; rỗng/toàn bộ → NA; đối chiếu hàm tác giả; kích thước/giá trị ma trận.
2. Kiểm tra khả năng resume trên một bản sao pilot: chạy xong, chạy lại, xác nhận không sửa checkpoint. Dùng checksum trước/sau, không dùng thời gian chạy nhanh làm bằng chứng duy nhất.
3. Kiểm tra không lẫn kết quả giữa seed 1, 2 và 3; manifest phải phản ánh seed tương ứng.

**Bảo (2 giờ)**

1. Viết trước câu hỏi của kiểm tra bổ sung: “Xu hướng SS có stability cao hơn LASSO có giữ qua ba seed đã định trước không?”
2. Ghi rõ đây là kiểm tra độ nhạy ngẫu nhiên trên cùng dataset; không phải ba dataset độc lập và không phải thuật toán mới.
3. Chuẩn bị bảng nghiệm thu và khung Results, để trống số chưa có.

**Đầu ra:** cấu hình đã khóa, ba tập kết quả riêng, nhật ký kiểm tra. Nếu sửa runner làm thay đổi thuật toán thì dừng phân tích bổ sung, rà soát và ghi nhận trước khi tiếp tục.

### Ngày 4 — 26/10: phân tích, không chọn kết quả đẹp

**Thảo (2–3 giờ)**

1. Tạo bảng 21 hàng = 3 seed × 7 cấu hình, gồm seed, method, stability, CI, số đặc trưng trung bình và thời gian.
2. Trong từng seed, tính hiệu số điểm stability của mỗi SS so với LASSO cùng seed.
3. Vẽ một hình thể hiện ba điểm seed của từng cấu hình, dùng cùng thứ tự cấu hình giữa mọi hình.
4. Viết 5–8 câu: xu hướng có giữ không, khoảng dao động, cấu hình nào thay đổi nhiều, số đặc trưng khác nhau ra sao.
5. Giữ nguyên mọi seed, kể cả kết quả trái giả thuyết. Không gộp 300 hàng rồi tuyên bố CI của một thí nghiệm duy nhất; báo cáo riêng từng lượt.

**Nhật (2 giờ)**

1. Đối chiếu bảng 21 hàng với từng summary.csv và manifest.
2. Kiểm tra đủ 100 checkpoint mỗi seed, đúng 57 cột, không có cảnh báo bị bỏ qua.
3. Ghi thời gian chạy mới bằng cơ chế ghi log đã sửa; giữ nguyên thông tin lỗi ghi thời gian của lượt đầu.

**Bảo (2 giờ)**

1. Viết Results và Limitations dựa trên bảng đã kiểm tra.
2. Không đổi “cao hơn về điểm ước lượng” thành “có ý nghĩa thống kê”.
3. Không dùng số đặc trưng ít hơn hay stability cao hơn để kết luận accuracy tốt hơn.

**Đầu ra:** bảng 21 hàng, hình seed, đoạn kết quả đã kiểm tra chéo. Nếu hai seed bổ sung chưa hoàn tất, báo rõ thiếu; không trộn dữ liệu pilot vào bảng chính.

### Ngày 5 — 27/10: báo cáo phiên bản hoàn chỉnh

**Bảo (2–3 giờ)**

Ghép bản báo cáo theo cấu trúc: mục tiêu → paper nền → dữ liệu → thiết kế → kết quả baseline → kiểm tra seed → giới hạn → kết luận → tài liệu tham khảo. Theo template môn học nếu có; nếu chưa có, dùng bản nội bộ khoảng 5–7 trang, không coi đây là quy định của giảng viên.

**Nhật (2 giờ)**

Hoàn thiện README: setup, chạy baseline, chạy seed bổ sung, summarize, resume, vị trí output và lỗi thường gặp. Ghi chính xác phần code nhóm viết và phần tham khảo tác giả. Kiểm tra hướng dẫn từ thư mục mới.

**Thảo (2 giờ)**

Rà từng số, nhãn trục và caption. Tất cả số trong Results phải truy được về một file CSV và hàng tương ứng. Tất cả giá trị tham khảo Figure 12 phải có chữ “xấp xỉ”. Kiểm tra tài liệu tham khảo có nguồn truy cập được, không chỉ dựa trên câu trả lời AI.

**Đầu ra:** report-v1, README cập nhật, danh sách lỗi đã sửa hoặc còn mở. Không coi văn phong mượt là bằng chứng nội dung đúng.

### Ngày 6 — 28/10: slide và tập bảo vệ

**Bảo:** làm 8 slide từ báo cáo: (1) câu hỏi, (2) paper và phạm vi, (3) dữ liệu, (4) quy trình hai vòng lấy mẫu, (5) kết quả baseline, (6) kiểm tra seed, (7) sai khác và giới hạn, (8) kết luận. Mỗi slide có một ý chính; dùng biểu đồ đã kiểm tra.

**Nhật:** chuẩn bị trình diễn ngắn: mở config, chạy test, chỉ checkpoint và bảng tổng hợp. Không cần chạy 100 bootstrap trực tiếp khi thuyết trình. Có log dự phòng.

**Thảo:** lập Q&A tối thiểu 10 câu; kiểm tra slide không có claim vượt dữ liệu.

Tập thuyết trình 10 phút nếu chưa biết thời lượng chính thức: Bảo 3 phút, Nhật 4 phút, Thảo 3 phút; sau đó 10 phút hỏi chéo. Mỗi người phải trả lời được cả câu hỏi ngoài phần mình.

### Ngày 7 — 29/10: nghiệm thu và đóng gói

**Thảo:** kiểm tra một bản đóng gói sạch: đủ code, config, data/source, phiên bản, log, bảng, hình, báo cáo và slide; mở được file; chạy test được.

**Nhật:** tạo gói cuối loại bỏ thư viện cài cục bộ và file tạm; giữ dữ liệu/kết quả cần thiết, checksum và hướng dẫn. Không xóa bản thực nghiệm gốc.

**Bảo:** rà checklist, xác nhận mỗi thành viên hiểu kết luận, ghép nhật ký đóng góp và AI. Chỉ nộp theo kênh và hạn giảng viên đã xác nhận.

**Cả nhóm:** tập lần cuối; chốt điểm đã làm, điểm chưa làm và công việc tiếp theo. Nếu còn lỗi ảnh hưởng số liệu, sửa trước khi trau chuốt slide; không giấu lỗi trong phần trình bày.

## 4. Cách dùng AI mỗi ngày

Dùng nhịp 4 bước: **đưa bằng chứng → giao việc nhỏ → chạy/đối chiếu → người khác kiểm tra**.

Mỗi người dự kiến 15 phút đọc mục tiêu, 60–75 phút làm với AI, 20–30 phút tự kiểm tra, 10 phút ghi nhật ký. Họp nhóm 15 phút cuối ngày; báo “đã xong / bằng chứng / vướng / bước tiếp theo”.

### Prompt chung cho mọi phiên

> Bạn hỗ trợ dự án SC203 về độ ổn định chọn đặc trưng trên Spambase. Chúng tôi đã có baseline Nogueira 2018 với logistic LASSO và sáu cấu hình Stability Selection, M=100, B=100. Hãy đọc các file tôi cung cấp trước. Phân biệt dữ kiện đã xác minh, giả định và đề xuất. Không bịa kết quả hoặc nguồn. Không thay đổi kết quả baseline gốc. Trước khi sửa code, nêu thay đổi và ảnh hưởng; sau khi sửa, chạy kiểm tra phù hợp và báo log thật. Nếu bạn không có quyền đọc/chạy file, nói rõ và đưa lệnh để tôi chạy. Không khẳng định kiểm tra đã đạt khi chưa có kết quả thực tế.

### Bảo — prompt đọc paper và báo cáo

> Đọc Section 6.2, Figure 12, script Housing và phương pháp nhóm. Lập bảng đối chiếu gồm: chi tiết thực nghiệm, bằng chứng trong nguồn, cách nhóm triển khai, khác biệt, điều chưa biết. Dẫn đúng trang/đoạn hoặc file. Đừng suy ra cấu hình Spambase chỉ từ script Housing. Sau đó hỏi tôi 5 câu để kiểm tra tôi hiểu phương pháp.

> Dùng bảng kết quả đã kiểm chứng để soạn Results và Limitations. Mỗi số phải ghi file/hàng nguồn. Không dùng “significant”, “state of the art”, “cải tiến” hoặc “tái lập chính xác” nếu dữ liệu chưa chứng minh. Hãy liệt kê câu nào tôi phải kiểm tra thủ công.

### Nhật — prompt kỹ thuật

> Kiểm tra runner hiện tại và bổ sung chạy seed 2,3 vào hai thư mục riêng, giữ seed 1 nguyên vẹn. Chỉ seed thay đổi; M=100, B=100 và bảy cấu hình giữ nguyên. Manifest phải kiểm tra seed, code, data và môi trường. Kiểm tra pilot, resume, thư mục kết quả và khả năng tái tạo trước khi chạy full. Báo file sửa, lệnh chạy, log và kết quả; không ghi đè output cũ.

> Đây là log lỗi và sessionInfo. Hãy xác định nguyên nhân từ bằng chứng, đề xuất sửa nhỏ nhất, giải thích ảnh hưởng lên thí nghiệm và cho tôi cách xác minh. Đừng đổi thuật toán hoặc hạ số bootstrap để làm lỗi biến mất.

### Thảo — prompt phân tích và kiểm tra

> Đọc summary.csv, manifest và selections.csv của từng seed. Xác minh 100 mẫu và 57 cột; tính lại số đặc trưng trung bình từ ma trận. Tạo bảng 21 hàng cho seed 1,2,3. So sánh SS với LASSO trong cùng seed. Không gộp ba seed thành bằng chứng về ba dataset, không tự suy ra p-value từ CI. Xuất bảng/hình cùng đoạn diễn giải chỉ nói điều dữ liệu hỗ trợ.

> Đóng vai người phản biện báo cáo này. Tìm lỗi số liệu, nguồn, khái niệm, khả năng tái tạo và kết luận quá mức. Với mỗi lỗi, chỉ ra vị trí, bằng chứng và cách sửa. Hỏi tôi 10 câu bảo vệ, chờ tôi trả lời trước khi đưa đáp án.

### Nhật ký AI và đóng góp

Mỗi đầu việc ghi một hàng: ngày, người, mục tiêu, file đầu vào, AI đã hỗ trợ gì, thay đổi thực tế, lệnh/bằng chứng kiểm tra, người duyệt, điểm chưa chắc. Không cần lưu mọi câu chat; giữ prompt và quyết định quan trọng. Theo chính sách môn học về khai báo AI nếu có. Mọi thành viên phải giải thích được phần dùng trong báo cáo.

## 5. Checklist kết thúc tuần

- [ ] Cả ba giải thích được LASSO, Stability Selection, hai vòng lấy mẫu, ma trận chọn và stability.
- [ ] Có log chạy sạch; phân biệt cùng máy và máy khác.
- [ ] Baseline seed 1 không bị ghi đè.
- [ ] Seed 2,3 có đủ 100 bootstrap và cùng cấu hình ngoài seed; hoặc ghi rõ phần chưa hoàn thành.
- [ ] Bảng 21 hàng và biểu đồ truy được về đầu ra thực tế.
- [ ] Kiểm tra hàm đo, dữ liệu, resume và tái tạo có bằng chứng.
- [ ] Không gọi số đọc hình là số chính xác; không gọi CI là kiểm định chênh lệch.
- [ ] Báo cáo có sai khác với bài gốc, giới hạn và nguồn.
- [ ] Có 8 slide và cả ba đã tập trình bày.
- [ ] Có nhật ký đóng góp/AI và một người khác kiểm tra từng đầu ra chính.
- [ ] Rubric, kênh nộp và hạn nộp được xác nhận, hoặc ghi rõ đang chờ.

## 6. Khi thiếu thời gian

Ưu tiên theo thứ tự: chạy sạch và kiểm tra → giải thích đúng baseline → báo cáo có nguồn → slide → seed bổ sung. Nếu bị lỗi môi trường kéo dài, giảm phạm vi kiểm tra seed trước; không giảm số bootstrap rồi trình bày như kế hoạch 100 mẫu đã hoàn tất. Nếu giảng viên yêu cầu cải tiến thực sự, báo rằng kiểm tra seed là kiểm tra độ tin cậy, chưa phải đóng góp thuật toán; lập kế hoạch mở rộng riêng sau khi chốt yêu cầu.
