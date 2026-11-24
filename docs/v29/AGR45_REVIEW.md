# AGR45 — kiểm độc lập về ý nghĩa metric

Đã nhập 2026-11-18T14:26:58.508978+00:00, SHA256 `a6ef18879c634a80a6f5b95b29e27542a821cbd56dae0dab8087d8385f82577c`. Mẫu ngẫu nhiên đã khóa **1/6/3** trước kiểm nguồn; thư mục A chỉ đọc. SELF_CHECK không thay evidence.

| Claim | Kết quả | Nguồn đã mở và giới hạn |
|---|---|---|
| 1: PQ so CE | PARTIAL | [Tjandra v1](https://arxiv.org/html/2502.05139v1), §2.1–2.2: đúng là hai trục, PQ hướng khía cạnh kỹ thuật, CE hướng enjoyment; cả hai được người chấm. Bỏ chữ “khác biệt hoàn toàn” nếu ngụ ý độc lập hoặc PQ không có human judgment. |
| 6: cần CI để suy cảm nhận | UNSUPPORTED | [Tjandra v1](https://arxiv.org/html/2502.05139v1), §5.5 dùng đánh giá cặp bởi người; [ViSQOL Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines) yêu cầu đúng miền input và gộp treatments. Các phần này không thiết lập CI metric như điều kiện đủ hoặc cần của validation cảm nhận. CI SC203 chỉ mô tả bất định của estimator đã đo; đó là suy luận phương pháp của Codex, không kết quả human listening. |
| 3: FAD phụ thuộc embedding/cỡ mẫu | PASS phạm vi hẹp | [Gui v2](https://arxiv.org/html/2311.01616v2), §3.2–3.3 và §4.1: model embedding và cỡ mẫu ảnh hưởng FAD; bias có thể khác giữa models. Không suy độ lớn bias của SC203 hoặc rằng ghép cặp đã loại nó. |

Trong các mục đã mở không tìm thấy ngưỡng chênh PQ/ViSQOL tối thiểu có ý nghĩa cảm nhận cho music restoration ở target3s của SC203. Đây là phạm vi tìm kiếm, không tuyên bố không tồn tại validation ở toàn bộ literature. Các claim2/4/5 chưa được chấp nhận; claim5 không là cơ sở thêm gain-match, normalization hoặc sửa boundary metrics sau outcome. Không đổi metrics, gates, model, cohort hoặc chạy calibration/fixture mới.

Cần đúng một correction1/1: mỗi claim phải có URL/version/section thực mở; tách prediction, human MOS, uncertainty và validity; bỏ lời khuyên normalization không có evidence đúng miền. Output AGR45_METRIC_EFFECT_INTERPRETATION_CORRECTED.md. Yêu cầu này đã được xử lý trong phần dưới, không còn mở vòng sửa.

## Correction 1/1 đã đóng — 18/11/2026, 16:51 UTC

Đã nhập nguyên bytes [bản sửa](../v26/ag_import/20261118_v29/AGR45_METRIC_EFFECT_INTERPRETATION_CORRECTED.md), SHA256 `ffd6fc2fcf746098c2423a31434ff47ebe5fd390a5ff3096e8ab66be078755cb`. Giữ vị trí mẫu **1/6/3**, không chọn lại theo nội dung. A đổi thứ tự: chủ đề FAD từ claim3 thành claim2, CI từ claim6 thành claim4. Kiểm thêm mapping này; không ghi rằng ba chủ đề gốc giữ nguyên vị trí.

| Claim bản sửa | Kiểm độc lập | Phần được giữ và phần bị loại |
|---|---|---|
| 1, mẫu | PASS phạm vi hẹp | [Audiobox v1](https://arxiv.org/html/2502.05139v1), §2.1–2.2: PQ và CE là các trục khác nhau, đều có nhãn do người chấm. Không suy hai trục độc lập thống kê hoặc PQ là MOS đo trực tiếp của SC203. |
| 6, mẫu | PASS phạm vi hẹp | [Ví dụ LSD của AudioSR tại full commit d312fbab9f0e94087d9f2802d03cf184353cc805](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/example/lsd_calculation_pitfall/README.md), Key Concepts/Scaling Approach: gain ảnh hưởng LSD; normalization trong ví dụ dựa vào giả định dải thấp không đổi. Đây không là kết quả SC203 hoặc khuyến nghị áp dụng mọi nơi. |
| 3, mẫu | PARTIAL | [ViSQOL Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines), đọc 18/11: audio48kHz, speech16kHz, downmix nội bộ và gộp nhiều mẫu cùng treatment. Loại câu khẳng định không tồn tại ngưỡng cảm nhận; chỉ ghi chưa tìm thấy ngưỡng đúng miền restoration3s trong phần Guidelines đã đọc. |
| 4, kiểm thêm vì đổi vị trí | PASS phạm vi hẹp | [Audiobox v1](https://arxiv.org/html/2502.05139v1), §5.5: có đánh giá cặp bởi người và CI bootstrap của đánh giá đó. Không nhầm CI human preference với CI điểm dự đoán. Không dùng phần này để xác nhận perceptual validity của gain SC203. |
| 2, đối chiếu chủ đề gốc | Giữ kết luận hẹp đã kiểm ở vòng đầu | [Receipt vòng đầu](../../outputs/v29/provenance/agr45_review.json) đã ghim Gui v2 §3.2–3.3/4.1 về embedding và cỡ mẫu. Không nhận thêm claim debias của SC203; không coi bản sửa là phép kiểm mới. |
| 5, ngoài mẫu | Không nhận làm evidence | “SC203/Methods” không chỉ định file/section và không đủ chứng minh một mệnh đề chung cho LSD/SDR. Không thêm normalization, gain-match hoặc metric. |

Bản sửa vẫn không chứa canonical URLs dù SELF_CHECK báo PASS; Codex bổ sung link trong review để truy vết, không sửa file A hoặc chấp nhận SELF_CHECK. Đóng correction **1/1**, loại phần còn thiếu nguồn, không C2. Các giới hạn metric trong bản thảo giữ nguyên; không đổi gate, cohort, scorer hoặc compute. [Receipt kiểm](../../outputs/v29/provenance/agr45_c1_review.json).
