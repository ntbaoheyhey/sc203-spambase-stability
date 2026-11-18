# Bản nháp tóm tắt — chính sách suy luận và giới hạn định vị vocal

Bản nội bộ ngày 19/11/2026 giờ Việt Nam, dựa trên evidence đã khóa của vòng v29. Đọc cùng [mở đầu](PAPER_INTRO_DRAFT.md), [phương pháp](PAPER_METHODS_DRAFT.md), [kết quả](../v28/PAPER_RESULTS_DRAFT.md) và [thảo luận](PAPER_DISCUSSION_DRAFT.md). Đây chưa phải bản nộp venue; đánh giá hiện hành vẫn là [NOT_READY_FOR_TARGET_SUBMISSION](PAPER_READINESS.md).

## Tóm tắt

Các chính sách chia đoạn, giải mã, điều chỉnh biên độ và truyền thông tin giữa các đoạn có thể thay đổi đầu ra của một mô hình phục hồi âm nhạc dù weights giữ nguyên. Chúng tôi kiểm toán các chính sách này trong implementation SonicMaster đã ghim, bằng đối chứng ghép cặp theo nguồn trên official TRAIN, cohort và quy tắc quyết định khóa trước kết quả. Phân tích báo các metric tự động, runtime và khoảng tin cậy bootstrap theo nguồn; raw quyết định, aligned là phân tích độ nhạy.

Kết quả chính là việc dừng xử lý khi chunk đã phủ hết input. Trên 64 nguồn TRAIN, so với vòng lặp còn xử lý chunk dư, chính sách này tăng PQ ở đuôi +0,307 [CI95: +0,230; +0,396] và ViSQOL +0,221 [+0,185; +0,258]; runtime có delta −5,234 [−5,668; −4,733] giây/nguồn. Cả năm điều kiện không kém hơn trên toàn clip đều đạt. Contrast đo hệ quả đầy đủ của chính sách dừng trong pipeline, chưa cô lập zero padding như nguyên nhân duy nhất. [Evidence K1+](../v28/K1PLUS_SCALE_VERDICT.md).

Trên các cohort xác nhận 56 nguồn, peak scaling và lưới Euler được chọn đạt gain metric nhỏ kèm runtime tăng; bỏ carry conditioning đạt gain PQ nhỏ trên proxy ghép variants, chưa xác nhận gain ViSQOL hoặc speedup. Can thiệp decode support và latent consensus không đạt quy tắc WIN. Các CI là pointwise và chưa hiệu chuẩn cho toàn bộ quá trình lựa chọn, tiếp tục từ pilot hoặc nhiều phép kiểm; các gain metric không được diễn giải thành lợi ích cảm nhận. [Evidence các scale](PAPER_EVIDENCE_INDEX.md).

Để xét khả năng định vị lỗi vocal, chúng tôi sàng lọc ba separator trên TRAIN theo tiêu chí downstream đã khóa. Chỉ một separator đạt, thiếu điều kiện tối thiểu hai để mở tập test cố định; vì vậy chưa quy được lỗi cho VAE hoặc transformer. Generality ở model thứ hai chưa có phép đo chất lượng. Bằng chứng hiện tại hỗ trợ một audit có đối chứng về hành vi implementation, với kết quả âm và giới hạn nhận dạng rõ ràng; chưa xác lập khả năng tổng quát, cải thiện cảm nhận hoặc giảm giọng robotic. [Localisation](LOCALISATION_REPORT.md), [phạm vi generality](AUDIOSR_COST_VERDICT.md).

## Ghi chú biên tập

Các số K1+ được làm tròn từ receipt đã kiểm, không tính lại metric hoặc CI. “Xác nhận 56” loại selection 8 nhưng vẫn chứa confirmation 8 đã dùng quyết định mở scale; không gọi đây là một holdout hoàn toàn độc lập. Clock geometry đã có upstream PR5; phần có thể biện luận ở SC203 là cô lập chunk dư và bằng chứng ghép cặp. [Phạm vi đối chứng và prior art](PAPER_METHODS_DRAFT.md), [đối chiếu PR5](../v27/UPSTREAM_PRIOR_ART.md). Tóm tắt không thay verdict, estimator hoặc scientific gate.
