# Dàn ý trình bày thứ Hai

Các slide dùng hình thật trong figures/, số lấy từ báo cáo/QA. Dàn ý chưa phải slide deck được dựng.

## Slide 1: Câu hỏi cần bảo vệ

- Phục hồi đúng tín hiệu và nghe tốt là hai trục.
- Mục tiêu trước mắt: kiểm evaluation.
- Chưa claim phương pháp cải thiện.

Hình: `figures/01_pareto.png`

Lời dẫn: Nói rõ phạm vi validation; bắt đầu bằng câu hỏi, không trình bày như SOTA.

## Slide 2: Dữ liệu và dấu vết

- Các panel dùng lại cùng nguồn.
- F1 là cấu hình inference; M3 là pilot.
- R2 chưa có output đầy đủ.

Hình: `figures/06_gpu_ledger.png`

Lời dẫn: Phân biệt dữ liệu, số cấu hình và số seed; không cộng chúng thành cỡ mẫu.

## Slide 3: Copy-input là baseline cần có

- Copy tốt hơn nhiều trục reference.
- SonicMaster nhỉnh hơn PQ.
- PQ không là đánh giá của người.

Hình: `figures/03_noop.png`

Lời dẫn: CI empirical có thể suy biến khi mọi sample cùng chiều; không suy chắc chắn quần thể.

## Slide 4: Blend và frontier

- Đường blend cho thấy tradeoff.
- Oracle chỉ là cận dùng target.
- Raw frontier không là significance.

Hình: `figures/02_blend.png`

Lời dẫn: Đối chiếu gate khóa; kết quả âm không được sửa bằng đổi metric.

## Slide 5: Importance không phải cải thiện

- Thừa kế phân tích F1, không fit lại.
- Hai cách importance có thể khác thứ hạng.
- Biên độ lớn có thể chỉ do làm xấu.

Hình: `figures/04_importance.png`

Lời dẫn: Nêu surrogate quality, inactive parameters, và hạn chế nguyên nhân.

## Slide 6: FAD và kiểm độc lập

- CLAP vẫn P13 FAIL.
- MFCC là diagnostic khác thang.
- Số học đạt không xác thực embedding.

Hình: `figures/05_fad_stability.png`

Lời dẫn: Không chọn MFCC vì kết quả thuận lợi; không có FAD từng nguồn.

## Slide 7: R2 và compute

- Mỗi route có receipt blocker.
- CPU full vượt giới hạn khóa.
- Không thêm GPU trong v14.

Hình: `figures/06_gpu_ledger.png`

Lời dẫn: Trình bày đây là lịch sử ghi ledger, không timeline thời gian GPU chính xác.

## Slide 8: Hai hướng tiếp theo

- M4: meta-evaluation có người nghe.
- M3: gate theo vùng sau headroom.
- Clip mới, protocol và power trước tuyển.

Hình: `figures/01_pareto.png`

Lời dẫn: Nguồn: MusicPrefs, Close, RESTORE, PASE; novelty chưa được bảo đảm.

## Slide 9: Quyết định với TA

- Chốt M4 chính và gate M3.
- Giải quyền input của account thứ hai.
- Chốt người phụ trách và nguồn nghe.

Hình: `figures/03_noop.png`

Lời dẫn: Đưa ONE_PAGE_SUMMARY; không gọi completion của báo cáo là completion của tái lập.

