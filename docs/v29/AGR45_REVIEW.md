# AGR45 — kiểm độc lập về ý nghĩa metric

Đã nhập 2026-11-18T14:26:58.508978+00:00, SHA256 `a6ef18879c634a80a6f5b95b29e27542a821cbd56dae0dab8087d8385f82577c`. Mẫu ngẫu nhiên đã khóa **1/6/3** trước kiểm nguồn; thư mục A chỉ đọc. SELF_CHECK không thay evidence.

| Claim | Kết quả | Nguồn đã mở và giới hạn |
|---|---|---|
| 1: PQ so CE | PARTIAL | [Tjandra v1](https://arxiv.org/html/2502.05139v1), §2.1–2.2: đúng là hai trục, PQ hướng khía cạnh kỹ thuật, CE hướng enjoyment; cả hai được người chấm. Bỏ chữ “khác biệt hoàn toàn” nếu ngụ ý độc lập hoặc PQ không có human judgment. |
| 6: cần CI để suy cảm nhận | UNSUPPORTED | [Tjandra v1](https://arxiv.org/html/2502.05139v1), §5.5 dùng đánh giá cặp bởi người; [ViSQOL Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines) yêu cầu đúng miền input và gộp treatments. Các phần này không thiết lập CI metric như điều kiện đủ hoặc cần của validation cảm nhận. CI SC203 chỉ mô tả bất định của estimator đã đo; đó là suy luận phương pháp của Codex, không kết quả human listening. |
| 3: FAD phụ thuộc embedding/cỡ mẫu | PASS phạm vi hẹp | [Gui v2](https://arxiv.org/html/2311.01616v2), §3.2–3.3 và §4.1: model embedding và cỡ mẫu ảnh hưởng FAD; bias có thể khác giữa models. Không suy độ lớn bias của SC203 hoặc rằng ghép cặp đã loại nó. |

Trong các mục đã mở không tìm thấy ngưỡng chênh PQ/ViSQOL tối thiểu có ý nghĩa cảm nhận cho music restoration ở target3s của SC203. Đây là phạm vi tìm kiếm, không tuyên bố không tồn tại validation ở toàn bộ literature. Các claim2/4/5 chưa được chấp nhận; claim5 không là cơ sở thêm gain-match, normalization hoặc sửa boundary metrics sau outcome. Không đổi metrics, gates, model, cohort hoặc chạy calibration/fixture mới.

Cần đúng một correction1/1: mỗi claim phải có URL/version/section thực mở; tách prediction, human MOS, uncertainty và validity; bỏ lời khuyên normalization không có evidence đúng miền. Output AGR45_METRIC_EFFECT_INTERPRETATION_CORRECTED.md.
