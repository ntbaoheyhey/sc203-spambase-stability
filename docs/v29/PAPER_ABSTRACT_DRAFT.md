# Bản nháp tóm tắt — chính sách suy luận và giới hạn định vị vocal

Bản nội bộ cập nhật ngày 20/11/2026 giờ Việt Nam, theo evidence v31. Đọc cùng [mở đầu](PAPER_INTRO_DRAFT.md), [phương pháp K](PAPER_METHODS_DRAFT.md), [phương pháp v30](../v30/PAPER_METHODS_v30.md), [kết quả](../v28/PAPER_RESULTS_DRAFT.md) và [thảo luận](PAPER_DISCUSSION_DRAFT.md). PDF16 trang là snapshot18/11 riêng; hồ sơ hiện hành vẫn [NOT_READY_FOR_TARGET_SUBMISSION](PAPER_READINESS.md).

## Tóm tắt

Các chính sách chia đoạn, giải mã, điều chỉnh biên độ và truyền thông tin giữa các đoạn có thể thay đổi đầu ra của một mô hình phục hồi âm nhạc dù weights giữ nguyên. Chúng tôi kiểm toán các chính sách này trong implementation SonicMaster đã ghim, bằng đối chứng ghép cặp theo nguồn trên official TRAIN, cohort và quy tắc quyết định khóa trước kết quả. Phân tích báo các metric tự động, runtime và khoảng tin cậy bootstrap theo nguồn; raw quyết định, aligned là phân tích độ nhạy.

Kết quả chính là việc dừng xử lý khi chunk đã phủ hết input. Trên 64 nguồn TRAIN, so với vòng lặp còn xử lý chunk dư, chính sách này tăng PQ ở đuôi +0,307 [CI95: +0,230; +0,396] và ViSQOL +0,221 [+0,185; +0,258]; runtime có delta −5,234 [−5,668; −4,733] giây/nguồn. Cả năm điều kiện không kém hơn trên toàn clip đều đạt. Contrast đo hệ quả đầy đủ của chính sách dừng trong pipeline, chưa cô lập zero padding như nguyên nhân duy nhất. [Evidence K1+](../v28/K1PLUS_SCALE_VERDICT.md).

Trên các cohort xác nhận 56 nguồn, peak scaling và lưới Euler được chọn đạt gain metric nhỏ kèm runtime tăng; bỏ carry conditioning đạt gain PQ nhỏ trên proxy ghép variants, chưa xác nhận gain ViSQOL hoặc speedup. Can thiệp decode support và latent consensus không đạt quy tắc WIN. Các CI là pointwise và chưa hiệu chuẩn cho toàn bộ quá trình lựa chọn, tiếp tục từ pilot hoặc nhiều phép kiểm; các gain metric không được diễn giải thành lợi ích cảm nhận. [Evidence các scale](PAPER_EVIDENCE_INDEX.md).

Đối chứng PR5 cho thấy strict stopping trên native clock có cùng execution plan với PR5 ở cả64 input30s; không có incremental gain ở miền cấu trúc này, PR5 so baseline đã đạt WIN trên64 nguồn với tail PQ+0,251 [0,184;0,328], ViSQOL+0,197 [0,163;0,232] và đủ năm whole NI. Census duration FMA ghi khoảng49–50% catalog có extra starts theo hai clock; đó là prevalence hình học, không tỉ lệ bài được cải thiện. H3 AudioSR đủ16 TRAIN cho quality NULL raw/aligned: tail ViSQOL −0,0340 [−0,0505;−0,0181], dù cả năm whole NI đạt và runtime giảm20,20 [10,56;29,75] giây/nguồn. Resemble cũng NULL raw/aligned và không đạt whole ViSQOL NI, dù runtime giảm16,54 [16,18;17,05] giây/nguồn. Apollo là structural alias NULL. H3 hoàn tất không cho replicated quality benefit ở hai implementation đã cấu hình. [H1](../v30/H1_REPORT.md), [H2](../v30/H2_REPORT.md), [H3](../v30/H3_REPORT.md).

Factorial pad×carry trên16 TRAIN cho NO_RESOLVED_MECHANISM: cả ba contrasts chưa qua quy tắc adjusted intervals và đồng thuận PQ/ViSQOL raw/aligned. Kết quả chưa giải thích trọn hiệu ứng chính sách dừng và không chứng minh hai yếu tố vô tác động. [H4](../v30/H4_REPORT.md).

Localisation giữ native TRAIN FAIL, đồng thời ghi deviation v29b trước test: native vocal không đổi, accompaniment dựng residual và resum là identity. Cả ba separator đã chạy test60 khóa trước outcome; chưa có aggregate đủ cohort để quy lỗi cho VAE/restoration path. Bằng chứng hiện tại hỗ trợ audit implementation có đối chứng; chưa xác lập generality chất lượng, causal attribution hoặc cải thiện cảm nhận. [Localisation và giới hạn](LOCALISATION_REPORT.md).

## Ghi chú biên tập

Các số K1+ được làm tròn từ receipt đã kiểm, không tính lại metric hoặc CI. “Xác nhận 56” loại selection 8 nhưng vẫn chứa confirmation 8 đã dùng quyết định mở scale; không gọi đây là một holdout hoàn toàn độc lập. Clock geometry đã có upstream PR5; phần có thể biện luận ở SC203 là cô lập chunk dư và bằng chứng ghép cặp. [Phạm vi đối chứng và prior art](PAPER_METHODS_DRAFT.md), [đối chiếu PR5](../v27/UPSTREAM_PRIOR_ART.md). Tóm tắt không thay verdict, estimator hoặc scientific gate.
