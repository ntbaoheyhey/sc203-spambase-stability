# Bản nháp tóm tắt — audit chính sách suy luận với đối chứng upstream

Cập nhật20/11/2026 theo v32. Đây là phần audit A, dự kiến tích hợp trong bài B chính do C2 phụ trách hoặc thành bài ngắn riêng; chưa là abstract của phương pháp B. [Quyết định](../v32/DECISIONS.md), [kế hoạch](../v30/PAPER_PLAN_v30.md). Hồ sơ vẫn NOT_READY_FOR_TARGET_SUBMISSION, F8 trống.

## Tóm tắt

Chính sách chia đoạn có thể thay đổi đầu ra và chi phí của một mô hình phục hồi âm nhạc dù weights không đổi. Chúng tôi kiểm toán implementation SonicMaster đã ghim bằng can thiệp ghép cặp theo nguồn trên TRAIN, với cohort, support và quy tắc quyết định khóa trước kết quả. Đối chứng upstream làm thu hẹp kết luận: PR5 đã cải thiện chất lượng so với baseline trên64 nguồn, còn thêm K1+ vào PR5 có cùng execution plan trên toàn bộ input30s. Vì vậy dữ liệu này không xác lập một phương pháp cải thiện thêm trên PR5. [H1](../v30/H1_REPORT.md).

So với vòng lặp baseline còn xử lý chunk dư, K1+ tăng tail PQ+0,307 [CI95:0,230;0,396], ViSQOL+0,221 [0,185;0,258] và đạt năm whole non-inferiority gates trên64 nguồn. Contrast đo toàn bộ hệ quả của stopping policy, chưa cô lập padding hay carry. H2 trên16 TRAIN tái dùng đạt WIN_SHORT_GRID ở hai trong ba độ dài mới:25s và29,9s WIN,20,1s NULL;10/20s là controls identity. Census FMA ghi khoảng49–50% catalog có chunk dư theo hai clock, nhưng prevalence hình học không là tỷ lệ bài được cải thiện hoặc speedup. [K1+](../v28/K1PLUS_SCALE_VERDICT.md), [H2](../v30/H2_REPORT.md).

Kiểm tra hai implementation khác cho AudioSR và Resemble đều NULL theo quality gate, dù paired runtime giảm; Resemble còn không đạt whole ViSQOL non-inferiority. Apollo là đối chứng structural NULL. Factorial pad×carry trên16 TRAIN cho NO_RESOLVED_MECHANISM, chưa phân giải nguyên nhân của hiệu ứng SonicMaster. Những kết quả âm là phần chính của audit, không được thay bằng claim generality chất lượng hoặc causal attribution. [H3](../v30/H3_REPORT.md), [H4](../v30/H4_REPORT.md).

Các phân tích bổ sung báo gain nhỏ và trade-off ở những nhánh K khác, cùng multiplicity và metric concordance có phạm vi giới hạn. TRAIN được tái dùng, CI chủ yếu pointwise, FAD còn bias hữu hạn và không có human listening. Test60 chỉ dùng định vị vocal theo prereg; native TRAIN FAIL và residual-mode deviation được giữ minh bạch. Full test60 cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE: cả hai path vượt envelope nhưng paired distance A−B CI chứa0 ở cả ba separator/raw-aligned, nên chưa xác định được tầng trội. Bằng chứng hỗ trợ audit implementation có đối chứng và miền hiệu lực hẹp; chưa hỗ trợ phương pháp mới, xác nhận cảm nhận hoặc đánh giá official test. [Evidence](PAPER_EVIDENCE_INDEX.md), [localisation](LOCALISATION_REPORT.md).

## Ghi chú biên tập

Số làm tròn được chép từ report đã verified, không tính lại metric/CI trên Mac. NULL không là equivalence; identity execution plan khác kiểm định equivalence. Runtime đo đường chạy gồm export, không hardware-matched causal speedup. PR5 giữ credit upstream cho clock geometry. Verdict/gate/cohort K và H không đổi; C3 kiểm độc lập qua protocol v32.
