# SC203 - Báo cáo thứ Hai

## 1. Kết luận để thảo luận với TA

**Đã hoàn tất phần phân tích dữ liệu hiện có và gói báo cáo; chưa hoàn tất tái lập SonicMaster hay chứng minh phương pháp cải thiện.** Hướng chính nên là M4: kiểm độ tin cậy đánh giá. M3: điều khiển residual bảo toàn nội dung chỉ tiếp tục nếu có headroom và dữ liệu độc lập.

Mục tiêu ban đầu là phục hồi âm nhạc bằng mô hình mạnh, ghi đủ run/siêu tham số, phân tích importance, hướng tới paper có đóng góp và chứng minh khoảng cách cải thiện thực. Kết quả hiện có làm rõ một câu hỏi trước khi thêm mô hình: metric đang thưởng đầu vào giữ nguyên đến mức nào, và điều đó có phù hợp với người nghe?

**Verified:** validation có tín hiệu bất đồng giữa độ khớp reference và PQ; kiểm số học mới đạt; vẫn tồn tại lỗi embedding CLAP. **Assumed:** no-op reward phản ánh over-processing hoặc lệch metric. Chưa có nghe thử để phân biệt.

Phạm vi: v5-64, F1 và M3 dùng lại cùng 64 nguồn. Không gộp chúng thành nhiều cohort độc lập; kết quả HPO/OOF có selection bias. R2 nhắm “partial reproduction on the locked 474-source cohort”, hiện mới có device pilot. Test 83 chưa chấm, chưa FROZEN_SELECTION.

Cách đọc: trang 2 xem số; trang 3 đọc giới hạn; trang 4 xem blocker; trang 5 chọn hướng; trang 6 đối chiếu TA và quyết định. Các bảng, hình và nguồn SHA256 nằm trong QA_CHECK.json/FIGURE_MANIFEST.json đi kèm.

<!-- PAGEBREAK -->

## 2. Kết quả chính: fidelity và điểm cảm nhận chưa thống nhất

|Chỉ số|Copy-input|SonicMaster|M3 OOF pilot|
|---|---:|---:|---:|
|mel_ssim|0.9242|0.6314|0.8671|
|mr_stft|0.6759|0.8861|0.7047|
|lsd|8.7155|14.5544|9.6649|
|si_sdr|7.4354|2.3346|7.0533|
|pq|7.6885|7.7808|7.8332|
|fad_clap **P13 FAIL**|0.0970|0.3623|0.1324|

mel-SSIM, SI-SDR và PQ càng cao càng tốt; MR-STFT, LSD, FAD càng thấp càng tốt. PQ là predictor tự động, không phải điểm người nghe. FAD-CLAP **P13 FAIL**, chỉ trình bày có cờ, không dùng làm bằng chứng xác nhận.

Copy tốt hơn trên bốn chỉ số reference từng nguồn; CLAP cấp tập cũng theo hướng đó nhưng chưa qua kiểm embedding. SonicMaster có PQ cao hơn copy. M3 cải thiện nhiều trục so SonicMaster song vẫn kém copy ở các reference, và gain PQ so SonicMaster dưới ngưỡng 0,10 đã khóa. Vì vậy chưa có cải thiện Pareto thực tiễn.

![Đường blend](figures/02_blend.png)

Hình: blend cố định, CI 95% bootstrap nguồn; không phải inference mới. Oracle dùng target không là phương pháp có thể triển khai. Hình đầy đủ frontier ở figures/01_pareto.png tách từng panel dữ liệu.

<!-- PAGEBREAK -->

## 3. No-op reward và bằng chứng phủ định

|Chỉ số|Copy thắng / nguồn|CI xác suất thắng|
|---|---:|---|
|mel_ssim|64/64|[1.0000; 1.0000]|
|mr_stft|48/64|[0.6406; 0.8438]|
|lsd|53/64|[0.7344; 0.9219]|
|si_sdr|47/64|[0.6250; 0.8438]|
|pq|28/64|[0.3125; 0.5625]|

Đây là empirical bootstrap CI, không xác suất bảo đảm cho quần thể. 64/64 thắng mel tạo CI[1,1] suy biến; không diễn giải thành model luôn thua trên dữ liệu mới. FAD là cấp tập nên không đưa vào bảng xác suất từng nguồn.

F1 không tìm được cấu hình qua gate trong 48 cấu hình; M3 đã thử 150 trial và không đạt gain PQ thực tiễn. Không kết luận mọi cấu hình khả dĩ đều thất bại. Importance giải thích biến thiên trong miền đã thử, không nói thay tham số đó sẽ cải thiện. Các nhóm suy giảm đều được báo trong M4_REPORT.md, gồm cả nhóm có lợi cho model và nhóm ít nguồn.

FAD đổi thứ hạng khi đổi CLAP sang MFCC. MFCC chỉ diagnostic; không đổi metric để chọn kết quả tốt. Độ nhạy theo n dùng resampling từ chính validation, chưa sửa bias dân số. Điều đáng kiểm tiếp là tính ổn định của lời kết luận, không chọn embedding sau khi xem số.

![Độ nhạy FAD](figures/05_fad_stability.png)

<!-- PAGEBREAK -->

## 4. Đã làm gì từ F1 đến v14, và điều gì còn bị chặn

|Giai đoạn|Bằng chứng đã có|Giới hạn|
|---|---|---|
|F1|Sweep 48 cấu hình, blend và importance|Cùng validation; chưa có gain qua gate|
|v11-v12|ARM/M3 pilot, HPO 150, seed/ablation, audit waveform/PQ, hash 948 FLAC|OOF không held-out; CLAP độc lập FAIL|
|v14|32 nguồn tài liệu mới; M4 nguồn-bootstrap; FAD hai embedding; kiểm thống kê độc lập; near-duplicate; gói trình bày|Không R2 đầy đủ, không nghe, không scoring test|

**R2 s1:** ref cũ owner-token 403; ref mới upload blob 200 nhưng tạo dataset TypeError, chưa được coi là verified. Intent đã dùng, không gửi lại. **s2:** account thứ hai chưa có đường input private hợp lệ. Không tự cấp quyền hoặc chuyển chủ sở hữu.

**R2-alt:** MPS lỗi float64; CPU pilot hai nguồn đạt tolerance đã khóa, dự toán 26,937 giờ vượt giới hạn 14 giờ. Không suy hai nguồn thành equivalence 8/8, không full run. Thiếu R2 làm P1-full, lựa chọn cuối và test vẫn bị chặn.

**Kiểm mới:** 200/4000 giá trị FAD và hơn 5% dòng M4 được đối chiếu độc lập, đạt phần số học. CLAP gốc chạy ba lần CPU tất định nhưng sai khác T4 vượt 1e-4; nguyên nhân primitive chưa xác minh. Near-duplicate kiểm 538 nguồn, 8 ứng viên, 0 cờ theo heuristic khóa; không chứng minh không còn mọi loại trùng.

**Compute:** aajayagh 22,236672; lquangnhtt 1,456868; tổng 23,693540/60 T4-h, gate 58. V14 không thêm GPU. Quota và quyền dataset là điều kiện riêng. Chi tiết receipt: REPRODUCTION_REPORT.md, CLAP_DIAGNOSIS.md và LEDGER_PLAN.md.

<!-- PAGEBREAK -->

## 5. Hai hướng mạnh nhất và cách kiểm

**M4 - đánh giá có đáng tin:** dùng copy-input, frontier fidelity/PQ, kiểm embedding và sample size, rồi đối chiếu người nghe trên clip mới. MusicPrefs/“Aligning Text-to-Music Evaluation” [V14-02] cho cách meta-evaluation; Close và cộng sự [V14-16] cảnh báo hallucination khi tối ưu metric; Agarwal và cộng sự [V14-27] hỗ trợ báo uncertainty đúng đơn vị. Khác biệt domain và novelty phải được kiểm, không lấy negative result làm đủ đóng góp.

**M3 - chỉ sửa phần hỏng:** gate residual theo vùng, giữ phần không suy giảm, chỉ mở sau oracle-band có headroom. RESTORE [V14-09], PASE [V14-03] và DDRM [V14-28] cung cấp cơ chế cần đối chiếu; chưa có bằng chứng chúng chuyển trực tiếp sang dataset và recipe này. Scalar pilot hiện không đủ để tiếp tục tuning vô hạn.

Rubric v14: M4 đạt 18/21, M3 đạt 13/21; đây là đánh giá hướng nghiên cứu, không phải kết quả thực nghiệm hay thay đổi selection khóa. Chi tiết sáu hướng và chi phí giả định ở DIRECTIONS_v14.md. Literature có 32 nguồn mới, 22 nguồn 2024-2026, đọc chọn lọc toàn văn; không tuyên bố tìm hết công trình trích dẫn SonicMaster.

Nghe thử mới chỉ thiết kế: hidden reference, anchor, copy, model, blend, M3 nếu hợp lệ; nguồn ngoài cohort/pilot/test. Dự kiến 36 người × 24 clip cần pilot phương sai và power sensitivity trước khóa N; không tự coi đủ power. Không tuyển người trong phiên này. Quy trình, form và điều kiện triển khai ở LISTENING_DESIGN.md.

<!-- PAGEBREAK -->

## 6. Đối chiếu TA, rủi ro và quyết định

|Tiêu chí|Mức hiện tại|Bằng chứng cần bổ sung|
|---|---|---|
|TA1: run và tham số trung gian|Có registry, hash, receipt cho phân tích; lịch sử lỗi giữ lại|R2 đầy đủ và registry mọi inference; local legacy registry còn giới hạn đóng gói|
|TA2: hyperparameter importance|Có phân tích và uncertainty, thấy instability|Không diễn giải importance là gain/nhân quả; bổ sung robustness ngoài miền|
|TA3: hướng paper hạng tốt|Có literature, hai story, roadmap|Novelty, dữ liệu độc lập, nghe; hạng/deadline venue chưa đủ kiểm cho kỳ tới|
|TA4: baseline mạnh và gap khả thi|SonicMaster/copy/target đã có; pilot âm minh bạch|Chưa chứng minh method improvement; cần model thứ hai và headroom xác nhận|

Rủi ro lớn nhất là dùng repeated validation như held-out, coi PQ là cảm nhận thật, hoặc bỏ qua CLAP FAIL. Các giới hạn này được giữ ở bảng và hình. Sửa điều kiện vận hành không tự sửa một kết luận khoa học.

Khuyến nghị TA: chốt M4 làm câu chuyện chính; để M3 sau gate; quyết định đường input private cho account thứ hai và người phụ trách nghe thử. Kế hoạch sáu tuần trong PAPER_ROADMAP.md có go/no-go và fallback; không coi dự toán là ngân sách đã chi.

Tài liệu đi kèm: ONE_PAGE_SUMMARY.md để gửi TA; SLIDES_OUTLINE.md gồm 9 slide; M4_REPORT.md chứa tất cả nhóm; QA_CHECK.json liên kết số/CSV/hash; FIGURE_MANIFEST.json nối sáu hình với nguồn registry. Nguồn đầy đủ: LIT_REVIEW_v14.md; venue chính ISMIR kỳ tới, dự phòng ICASSP kỳ còn mở, deadline chưa xác minh. ICASSP2027 full-paper đã đóng, không dùng hạn journal làm hạn bài mới.

**Kết luận có thể bảo vệ:** hoàn tất báo cáo phần đã đo và các kiểm CPU; chưa hoàn tất tái lập hay chứng minh cải thiện chất lượng nghe.
