# Tài liệu hiện hành v15

## Verified

Đây là chỉ mục để đọc đúng phiên bản sau khi người dùng cấp quyền bổ sung. Các tài liệu và kết quả cũ được giữ nguyên làm lịch sử. Công việc vẫn đang tiếp tục; chỉ mục này không phải Final Z.

| Tài liệu | Phiên bản nên đọc | Phạm vi |
|---|---|---|
| Trạng thái công việc | [HANDOFF_v15.md](HANDOFF_v15.md) và [BACKLOG_STATUS.md](BACKLOG_STATUS.md) | Bàn giao đang cập nhật; đọc giờ snapshot |
| R2 | [REPRODUCTION_REPORT_v3.md](REPRODUCTION_REPORT_v3.md) và [đối chiếu từng ô](R2_COMPARISON_DETAILS.md) | Đủ474 R2-alt; bảng1/2 khớp định tính, bảng3 không khớp; MPS/CPU DEVICE DEVIATION |
| Bản thảo nội bộ | [PDF bản 3](../../output/pdf/sc203_paper_v15_draft_v3.pdf) và [Markdown](../../paper/v15/draft-v3/manuscript_vi.md) | 7 trang; thêm R2-alt474, tách validation64; chưa có kết quả nghe |
| Kiểm bản thảo | [review.json](../../paper/v15/draft-v3/review.json) | 177 liên kết số liệu đạt kiểm nguồn; đã xem cả7 trang |
| Lộ trình bài | [PAPER_ROADMAP_v2.md](PAPER_ROADMAP_v2.md) | Claim-status và ranh giới baseline/test sau cấp quyền |
| Phụ lục thứ Hai | [ADDENDUM.md](monday_addendum/ADDENDUM.md) | Snapshot đã giao trước các quyền R2 mới; không thay bằng số đang chạy |
| Pilot nghe | [PILOT_START_HERE.md](listening_kit/PILOT_START_HERE.md) | Bộ hiện tại sẵn; chưa có dữ liệu người nghe hoặc lịch thật |

Bản thảo 1 có đoạn R2 lỗi thời và không còn là bản hiện hành. Báo cáo R2/lộ trình không có hậu tố phiên bản vẫn được giữ để truy vết, không dùng các câu thiếu quyền trong đó làm trạng thái mới nhất. Quyền hiện hành nằm trong PREREG_v15_R2_AUTHORIZED.md và PREREG_v15_R2_BASELINE_AUTHORIZED.md, đã commit trước bước tương ứng.

## Assumed / chưa xác minh

Bản thảo chưa đủ bằng chứng để nộp như một nghiên cứu xác nhận. Chưa có kết quả nghe thật; R2-alt không thay Kaggle R2. Những kết quả đang chạy chỉ được thêm bằng phiên bản mới sau khi có receipt và QA đầy đủ.

Trạng thái R2 trong PAPER_ROADMAP_v2 đã cũ; báo cáo R2 bản3 và handoff mới là căn cứ hiện hành. P1 còn đang chạy, chưa suy thành gate đạt.

## Đính chính và hoàn tất controller theo v16

R2/P1 controllers đã hoàn tất; receipt đã được kiểm hash trong `outputs/v16_20261108T162135Z/v15-completion-ingestion/result.json`. P1 đã đủ329 nguồn; PASS oracle lịch sử chỉ là mô tả/thăm dò trên **official test**, vì train247/val82 của v11 là chia nội bộ test. Không fit/tune/freeze từ P1. Trạng thái vận hành hiện hành nằm trong `docs/v16/HANDOFF_v16.md`; snapshot v15 phía trên được giữ làm lịch sử. Không thay phụ lục Monday v15.
