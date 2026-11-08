# Lộ trình paper v15 — bản 2

Bản cập nhật trạng thái sau cấp quyền; thay PAPER_ROADMAP.md cho trạng thái hiện hành, giữ bản cũ làm lịch sử. Xem REPRODUCTION_REPORT_v2.md và HANDOFF_v15.md.

## Verified — câu chuyện và phạm vi hiện có

Story A: **When doing nothing scores better: auditing music restoration evaluation**. Đóng góp dự kiến là kiểm toán cách đánh giá trong một tác vụ nhạc cụ thể, có identity baseline, kiểm implementation và đối chiếu cảm nhận. Không nhận việc sử dụng identity baseline là phát hiện mới. [Cadenza](https://pmc.ncbi.nlm.nih.gov/articles/PMC12858752/) đã có điều kiện “do nothing”; khác quần thể nghe và tác vụ nên chỉ là tiền lệ, không là bằng chứng hiệu quả cho SC203.

Các số hiện tại đến từ cùng 64 nguồn validation tái sử dụng. FAD-CLAP v2 đạt kiểm độc lập trên CPU và giữ thứ hạng của bản T4 bị gắn cờ. Đây là kết quả độ vững số học trên dữ liệu hiện có. Nó không giải quyết selection bias, sample-size bias, validity của encoder hoặc chứng minh người nghe thích copy hơn.

| Tuyên bố dự kiến | Trạng thái | Bằng chứng hiện có | Kết quả còn phụ thuộc |
|---|---|---|---|
| Trên validation hiện có, copy thường đạt reference metric tốt hơn SonicMaster | supported, mô tả trong mẫu | v14 M4, cùng nguồn; không là test mới | R2 đầy đủ để mở rộng lên cohort khóa; nghe để diễn giải cảm nhận |
| Thứ hạng FAD ổn định qua hai implementation CPU cùng checkpoint | supported | CLAP_V2.md; P13v2 PASS, P13 cũ FAIL | Không cần R2 cho phát biểu trong mẫu; R2 nếu khái quát |
| Copy thường thắng Apollo trên các reference metric của mẫu hiện có | supported trong mẫu, không đồng nhất với PQ/cảm nhận | Apollo đủ 64 nguồn, FAD v2 và kiểm độc lập; xem SECOND_MODEL.md, không đạt gate Pareto | Chuyển miền codec sang EQ/dynamics; chưa có independent test hoặc nghe Apollo |
| Chuẩn hóa loudness là baseline hữu ích để kiểm sự nhạy của metric | supported trong mẫu | DSP đủ64 và FADv2; không đạt gate cải thiện, mel/SI gần bất biến gain | Chưa khái quát ngoài validation; DSP không phải neural restoration thứ hai |
| Các metric lệch khỏi chất lượng do người nghe đánh giá trên dữ liệu này | pending | Bộ nghe QA PASS,24main+2training,156WAV; chưa có người nghe | Pilot phương sai, khóa N, nghiên cứu nghe; phân tích liên hệ metric–rating prospective vòng sau |
| Mọi mô hình restoration đều thua copy-input về chất lượng cảm nhận | unsupported | Không có dữ liệu hỗ trợ phạm vi này | Không được viết; một bộ nghe cũng không chứng minh “mọi mô hình” |
| Tái lập kết quả bài SonicMaster trên toàn cohort khóa | pending | Kaggle R2 unavailable; s1 đã create nhưng chưa kiểm hash, s2 metadata403; MPS đạt8/8 equivalence và đang chạy tuần tự hai shard | Cả hai shard, hash/output, bảng verdict có cột thiết bị; scope “partial reproduction on the locked 474-source cohort” |
| M3 là phương pháp cải thiện Pareto đã xác nhận | unsupported hiện tại | Pilot chưa qua practical PQ; band oracle có headroom MR-STFT nhưng giảm PQ/mel | P1-full, gate, predictor triển khai, FROZEN_SELECTION commit trước test83 |

“supported” chỉ có nghĩa phát biểu đúng phạm vi bằng chứng ghi trong hàng; không đồng nghĩa bài đã đủ điều kiện nộp. Chi tiết số và CI lấy trực tiếp từ CSV/receipt được dẫn trong từng báo cáo, không nhập lại bằng trí nhớ.

## Bản thảo cần xây

1. Đặt câu hỏi đánh giá: fidelity so với target, thay đổi thực sự so với input và chất lượng nghe là các khái niệm cần phân biệt. Dẫn cả nghiên cứu cho thấy metric có ích trong domain cụ thể và nghiên cứu có điểm mù.
2. Trình bày cohort/split, provenance, quarantine, no-op, checkpoint và thiết bị. Bảng v2 cạnh v1 bị cờ; ghi rõ validation tái sử dụng và mọi nhánh thất bại.
3. Kết quả theo lớp bằng chứng: no-op/Pareto; kiểm FAD implementation; chuyển miền qua Apollo và DSP; nghe chỉ khi có dữ liệu thật. Mỗi lớp giữ đơn vị lấy mẫu nguồn/người nghe đúng thiết kế.
4. Failure analysis giải thích ví dụ bằng waveform/đặc trưng, tránh suy cơ chế vật lý chỉ từ điểm số. Phần limitations gồm partial reproduction, domain transfer, cỡ mẫu FAD, dữ liệu tổng hợp và huấn luyện checkpoint có thể đã thấy split train dùng cho bộ nghe.
5. Reproducibility appendix chứa script, SHA, receipt, budget và lịch sử P13 FAIL. Không thay bản T4 hoặc gói thứ Hai v14 bằng bản mới.

Story B (M3) tiếp tục ở sau P1-full. Oracle dùng target chỉ là giới hạn thăm dò; không đưa vào nghe như predictor và không lấy nó thay gate. Không tạo FROZEN_SELECTION giả. Chỉ baseline Copy/SonicMaster cố định được phép chấm trên474 trước freeze; phương pháp mới trên test83 vẫn bị khóa và mọi chọn/tune chỉ dùng train+validation.

## Verified — rà venue ngày 08/11/2026

- [ISMIR 2026 CFP](https://ismir2026.ismir.net/authors/call-for-papers): full paper 27/04/2026 AoE, conference bắt đầu 08/11/2026. Kỳ này đã qua hạn nộp, không phải đích nộp mới. Chủ đề evaluation/reproducibility và human-centered MIR phù hợp Story A.
- [Trang hội ISMIR](https://ismir.net/) công bố kỳ 2027 ngày 12–16/09/2027. Đã thử mở [website 2027](https://ismir2027.ismir.net/) nhưng công cụ không truy cập được; **chưa xác minh CFP hoặc hạn nộp 2027**, không suy từ lịch 2026.
- [TISMIR submission guidelines](https://transactions.ismir.net/about/submissions): research article cần đóng góp đáng kể và thực nghiệm vững; tối đa 8.000 từ gồm tài liệu tham khảo, abstract tối đa 250 từ, bài review ẩn danh. Đây là lựa chọn cần cân nhắc khi đủ bằng chứng; trang đã mở không cung cấp một deadline hội nghị để điền vào kế hoạch.

Receipt: `outputs/v15_20261107T234821Z/literature/venue-open.json` và `venue-recheck-20261108T0058Z.json`. Không gửi bài, tạo tài khoản nộp hoặc liên hệ ban tổ chức.

## Assumed — điều kiện cho vòng tiếp theo

Trạng thái Apollo và DSP đã ghi trong SECOND_MODEL.md; thay đổi trạng thái dịch vụ Kaggle, pilot nội bộ và N main chưa biết. Deadline paper không được ấn định khi CFP chưa xác minh. Ưu tiên hoàn tất bằng chứng hiện có, chạy pilot với người tổ chức/lịch thật rồi khóa thiết kế nghe trước main. Mọi nghiên cứu mới chỉ định hướng vòng tiếp theo, không đổi khóa v15 theo kết quả đã thấy.
