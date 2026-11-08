# Backlog v15 - chưa Final Z

Cập nhật UTC: 2026-11-08T08:42:06.590167+00:00. DONE cần receipt; chưa Final Z.

| Thứ tự | Mục | Trạng thái | Bằng chứng / bước tiếp theo |
|---|---|---|---|
| 1 | WS0 + PREREG | DONE | run-gate, 3267680; ba khóa gốc giữ nguyên |
| 2 | WS1 s1 | DONE_WITH_LIMITATION | s1-create-attempt2/result.json; private create thành công; thiếu traceback v14 |
| 3 | WS2 s2 | BLOCKED | new-private-s2/verify-result.json: 403; không retry |
| 4 | WS3 | DONE | CLAP_V2.md; P13v2 PASS, core + 48 F1 |
| 5 | WS5.1-5.2 | DONE | listening/delivery-qa.json; 26 nguồn/156 audio |
| 6 | WS2 s1/R2-alt | ANALYZED | Đủ474 baseline; kiểm độc lập đạt; xem REPRODUCTION_REPORT_v3, DEVICE DEVIATION |
| 7 | WS4 | DONE | SECOND_MODEL.md; Apollo + DSP đủ 64, CPU metrics, Pareto/no-op; không đạt improvement gate |
| 8 | WS6 | DONE | statistics-band/result.json; K 4/8/16, CI, exploratory |
| 9 | WS5.3-5.4 | DONE | operator-package/result.json; synthetic QA; pilot quickstart và nhật ký; chưa có dữ liệu người |
| 10 | WS8 | DONE | monday_addendum/QA_CHECK.json; Đã xác minh push trong outputs/v15_20261107T234821Z/checkpoint3-push-verified.json |
| 11 | WS2 analysis/P1/freeze | IN_PROGRESS | R2 review đã đọc; P1metric 92/329, P1review pending_or_running; chưa mở test phương pháp mới |
| 12 | WS7 | DONE | LIT_REVIEW, CITATION_AUDIT, PAPER_ROADMAP; CFP 2027 chưa xác minh |
| 13 | Final Z | WAITING_DEADLINE | sau 00:00Z 09/11 hoặc STOP thật |

## Đính chính và hoàn tất controller theo v16

R2/P1 controllers đã hoàn tất; receipt đã được kiểm hash trong `outputs/v16_20261108T162135Z/v15-completion-ingestion/result.json`. P1 đã đủ329 nguồn; PASS oracle lịch sử chỉ là mô tả/thăm dò trên **official test**, vì train247/val82 của v11 là chia nội bộ test. Không fit/tune/freeze từ P1. Trạng thái vận hành hiện hành nằm trong `docs/v16/HANDOFF_v16.md`; snapshot v15 phía trên được giữ làm lịch sử. Không thay phụ lục Monday v15.
