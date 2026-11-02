# Đóng góp của khử nhiễu và khử vang trong khôi phục nguồn nhạc

Phiên bản 1 — ngày 1 tháng 11 năm 2026. Chốt trước khi xem kết quả pilot. Đây là thiết kế đề xuất cho SC203, không phải yêu cầu mới của giảng viên.

## Mục tiêu

Xây dựng chương trình nhận một bản phối và xuất tám tệp ước lượng nguồn thô; đồng thời kiểm tra khi nào hai bước phục hồi trong một pipeline công khai cải thiện hoặc làm giảm chất lượng. Phần thực nghiệm chính giới hạn ở vocals để một người có thể vận hành trong một tuần. Chương trình demo vẫn hỗ trợ đủ tám nhóm nguồn.

Bài toán là ước lượng, không bảo đảm lấy lại chính xác tệp gốc. Một phép nén có mất dữ liệu có thể biến nhiều tín hiệu gốc khác nhau thành cùng một quan sát. Với các nguồn s_i, ta xét y = g(Σ f_i(s_i)), trong đó f_i là xử lý từng stem và g là xử lý bản phối. Vì vậy không ép tổng các đầu ra thô bằng bản phối đã xử lý.

## Câu hỏi và giả thuyết

RQ1: Thêm khử nhiễu trước tách nguồn có cải thiện vocals trong điều kiện nhiễu môi trường hơn trong điều kiện codec không?

RQ2: Thêm khử vang sau tách nguồn có làm tăng độ khớp waveform với vocals thô, và mức tăng có tương xứng chi phí suy luận không?

H1 dự kiến: ΔSI-SDR của bước khử nhiễu lớn hơn ở DT4 so với DT6 trên MSRBench. Đây là kiểm tra thăm dò trên validation; bộ test công khai không có target cho subset live nên không thể xác nhận H1 trên subset đó.

H2 xác nhận dự kiến: trên phần non-blind có target của challenge, pipeline đầy đủ có SI-SDR trung bình cao hơn pipeline chỉ tách vocals. Đặt trước ngưỡng thực dụng +0,5 dB; nếu kết quả thấp hơn ngưỡng hoặc âm, báo cáo giả thuyết không được dữ liệu hỗ trợ. Không sửa giả thuyết sau khi thấy điểm.

H3 tùy chọn: một hệ số trộn toàn cục được chọn trên validation giảm tổn thất so với bật toàn bộ phục hồi. Đây là hiệu chỉnh một tham số, không phải một kiến trúc mới. Chỉ làm sau khi ablation chính chạy ổn.

## Thiết kế đối chứng

Giữ nguyên checkpoint, input, resampling, precision, chunk, overlap, máy và phép đo cho các nhánh.

| Ký hiệu | Khử nhiễu trước | Tách vocals | Khử vang sau |
|---|---|---|---|
| base | Không | X-LANCE | Không |
| pre | Có | X-LANCE | Không |
| post | Không | X-LANCE | Có |
| full | Có | X-LANCE | Có |

Thêm mixture làm đối chứng không xử lý và U-Former vocals làm mốc tham chiếu giữa mô hình. So sánh giữa U-Former và X-LANCE không cô lập kiến trúc vì dữ liệu và quy trình tiền huấn luyện khác nhau. Đóng góp của nhóm nằm ở thí nghiệm, kiểm soát biến, phân tích lỗi và khả năng tái lập; kiến trúc và trọng số phải ghi công tác giả.

Giữ quy tắc bảo vệ của hệ thống X-LANCE: bỏ đầu ra khử vang nếu RMS giảm trên 10 dB. Báo cáo số lần quy tắc được kích hoạt. Tác động đo được của post/full bao gồm cả quy tắc này.

## Dữ liệu và chống rò rỉ

RawStems dành cho huấn luyện nếu sau này mở rộng; không cần tải toàn bộ trong nhánh ablation dùng trọng số có sẵn. MSRBench dùng kiểm tra cách chạy và chọn hệ số α. Challenge 2025TestSet chỉ dùng đánh giá. Không fine-tune bằng target test.

Pilot: bốn source clip MSRBench × ba điều kiện DT0, DT4, DT6; tám clip challenge gồm bốn non-blind và bốn streaming. Chọn bằng seed 203 trước khi xem điểm. Pilot chỉ xác nhận pipeline và ước lượng chi phí; không phải kết quả đủ sức khái quát.

Lượt cuối dự kiến: 20–40 source clip MSRBench × DT0, DT4, DT6 cho validation; dùng toàn bộ vocals có target của challenge nếu thời gian cho phép. Chạy tất cả tám nhóm ở lượt mở rộng riêng. Giữ manifest và SHA256 của từng tệp. Không tự coi các biến thể của cùng source clip là mẫu độc lập.

Metadata challenge không công bố song ID. Target SHA256 chỉ nhận diện tệp giống hệt, không chứng minh khác bài hát. Kết quả chính báo cáo mô tả và chênh lệch ghép cặp; bootstrap theo hash chỉ là thăm dò. Muốn suy luận ở cấp bài hát phải bổ sung mapping song ID từ nguồn có thẩm quyền hoặc giới hạn kết luận ở tập clip này. Không dùng CI clip để tuyên bố ý nghĩa thống kê ở cấp bài hát.

Không chọn đoạn nghe minh họa theo điểm đẹp nhất. Chọn trước clip đầu trong manifest hoặc dùng cả một trường hợp tốt và một trường hợp xấu, ghi rõ cách chọn. Các clip chỉ có mixture chỉ dùng nghe định tính.

## Phép đo

Chính: SI-SDR zero-mean với một hệ số chiếu chung cho stereo, tính trên toàn clip sau resample về 44.1 kHz. Không tự căn chỉnh độ trễ hoặc tối ưu gain theo target trong phép đo.

Bổ sung: SNR nhạy với gain, log-spectral distance với cửa sổ 2048 và hop 512, và real-time factor. SI-SDR bất biến theo gain nên không đủ để đánh giá toàn bộ việc phục hồi âm sắc và loudness. LSD không phải thước đo cảm nhận đã được xác nhận riêng cho MSR. Không gọi bất kỳ metric nào ở đây là MMSNR hay FAD.

Target có RMS dưới 1e-5 hoặc năng lượng sau bỏ DC gần bằng không được đánh dấu không hoạt động, không tính vào trung bình chính; báo số lượng loại. Không chuẩn hóa peak riêng cho prediction hoặc target. Xuất WAV float để không clip âm thầm. Các nhánh xử lý dùng cùng 50% overlap và context padding; giữ nguyên độ dài.

Đo thời gian không bao gồm tải và nạp checkpoint. Lượt CPU chạy đồng thời có thể bị tranh tài nguyên: RTF pilot chỉ chẩn đoán, lượt benchmark chi phí cuối phải chạy riêng trên cùng GPU, warm-up trước và lặp ba lần. Nếu giảm chunk để tránh OOM, tạo run mới và chạy lại mọi nhánh.

## Phân tích và tiêu chí hoàn thành

Bảng chính: trung bình SI-SDR, SNR, LSD theo phương pháp và điều kiện; chênh lệch ghép cặp full−base, pre−base, post−base và full−pre; số clip tốt hơn/xấu hơn; chi phí. Tương tác hai mô-đun ở cấp clip là full−pre−post+base, có thể bổ sung sau.

Thành công của dự án là một kết luận có bằng chứng, kể cả cải tiến bị bác bỏ. Mục tiêu kỹ thuật: tám WAV đúng nhãn, đồng bộ độ dài, không NaN; có script tái chạy, phiên bản nguồn/trọng số, manifest, điểm từng clip và báo cáo đúng số liệu.

Không đối chiếu trực tiếp điểm pilot với bảng xếp hạng vì khác tập đánh giá, metric, chunking và quy trình suy luận. Không tuyên bố đã tái lập điểm chính thức nếu chưa dùng đúng bộ đánh giá của ban tổ chức.

## Rủi ro thực tế

Checkpoint công khai có thể học từ dữ liệu mà ta không kiểm tra được toàn bộ; nghiên cứu này đo hành vi của hệ thống phát hành. Mô hình có thể bỏ mất backing vocals khi khử vang, hoặc khử nhầm transient khi denoise. Các stem vắng mặt vẫn có thể xuất hiện rò rỉ. Chất lượng nghe phải được xem cùng metric, không suy diễn chỉ từ một số dB.

Nếu tới ngày thứ ba chưa chạy được ablation lớn, giữ nguyên pilot và mở rộng số clip từng bước; không đổi sang huấn luyện một mô hình lớn từ đầu. Việc học máy từ đầu không phải điều kiện bắt buộc suy ra từ syllabus SC203 được cung cấp.
