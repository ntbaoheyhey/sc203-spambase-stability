# Backlog v14 - đối chiếu sau khi hoàn tất gói báo cáo

DONE dưới đây chỉ có nghĩa đầu việc ghi trong dòng đã có sản phẩm hoặc kiểm tra. Không đồng nghĩa tái lập SonicMaster hoặc cải thiện chất lượng đã thành công. Receipt tương đối với `outputs/v14_20261107T161546Z/` trừ khi ghi khác.

| Thứ tự | Mục | Trạng thái | Bằng chứng / giới hạn |
|---|---|---|---|
| 1 | WS0 | DONE | `run-gate-20261107T161546Z.json`, `reminder-process-launch.json`; khóa và quyền đã ghi |
| 2 | WS1.1-1.2 | DONE | `registry-segment-link.json`, `redaction-manifest.json`, `integrity-tests-v2-result.json`; registry local v13 còn ba dòng chưa đẩy, không sửa/xóa |
| 3 | WS2 | DONE | `token-map.json`, `quota-aajayagh.json`, `quota-lquangnhtt.json`, `ledger-plan.json`; quota là snapshot, không bảo đảm quyền input |
| 4 | PREREG_v14 | DONE | `prereg-commit.json`: commit ee1580f có trước kết quả pilot/fingerprint |
| 5 | WS3a/3b/3c full | BLOCKED | `old-owner-403-provenance.json`, `new-private-s1/upload-result.json`, `routes-final-cpu.json`, REPRODUCTION_REPORT.md: s1 403/create TypeError; s2 thiếu input private; MPS float64; CPU 26,937 h >14 h, chỉ 2/8 equivalence |
| 6 | WS1.3-1.5 | DONE | `clap-diagnosis-v2/result.json`, `near-duplicates/report.json`, `full-tests-fixture-fix.redacted.log`: chẩn đoán xong nhưng P13 vẫn FAIL; 299 test PASS |
| 7 | WS4 batch 1 | DONE | `literature/reviewed.json`, LIT_REVIEW_v14.md: tổng 32 nguồn mới; đọc chọn lọc toàn văn, không claim tìm hết citation SonicMaster |
| 8 | WS5.1-5.3 | DONE | `m4/summary.json`, `m4/means.csv`, `m4/pareto.csv`, `m4/noop-subgroups.csv`; cùng 64 nguồn, tất cả nhóm được báo |
| 9 | WS6 draft 1 | DONE | Commit 8f313aa và `monday-build-receipt.json`; bản PDF trước sửa giữ nguyên lịch sử |
| 10 | WS3d | BLOCKED | Không đủ output R2/R2-alt; `routes-final-cpu.json`. Chưa P1-full/FROZEN_SELECTION/test 83; không verdict paper giả |
| 11 | WS5.4-5.6 | DONE | `fad-stability/result.json`, `independent-m4/result.json`, LISTENING_DESIGN.md và listening-form.csv; nghe chỉ thiết kế |
| 12 | WS4 batch 2 | DONE | `literature/reviewed.json`: 22 nguồn 2024-2026; đủ ít nhất hai nguồn cho mỗi trong mười chủ đề; DIRECTIONS_v14.md |
| 13 | WS6 final | DONE | monday/QA_CHECK.json: 266/266 PASS, sáu trang PDF, 426 dòng CSV, sáu hình và outline chín slide. Biên bản visual: `monday-visual-qa.json` |
| 14 | WS7 | DONE | PAPER_ROADMAP.md, DIRECTIONS_v14.md, paper/v14/main.tex; thiết kế tương lai, venue/rank/deadline chưa xác minh được ghi rõ |
| 15 | Final Z kỹ thuật | DONE | REPORT_v14.md, ACCEPTANCE_v14.json và receipt giao Git sau kiểm; không coi các FAIL/BLOCKED thành PASS |
| 16 | Điều kiện chạy liên tục tới 08/11 22:00 VN | BLOCKED - chưa đáp ứng | Gói được bàn giao sớm theo yêu cầu hoàn thành phần dang dở; không có bằng chứng đã chạy đến hạn. Y12 không PASS |

Các nhánh BLOCKED chỉ mở khi điều kiện thay đổi và được ghi nhận: input private hợp lệ và hash cho R2; protocol/người phụ trách nghe; nghiên cứu prospective để xử lý CLAP. Không gửi lại intent cũ, nới tolerance hoặc chấm test để xóa trạng thái này.
