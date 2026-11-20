# C1 kiểm ledger bản thảo của C3

C3-015 tại commit `55ba3bf0fd6ce5548a575c630c6ebd332db2d218` là audit nội bộ phía tác giả bằng AI. Nó không phải peer review chính thức hoặc chứng nhận sẵn sàng nộp bài. [Receipt C1](../../outputs/v32/provenance/c3_manuscript_intake.json) và [script kiểm metadata](../../scripts/v32/review_c3_manuscript.py) khóa ledger bytes, document hashes, vị trí token và JSON pointers; không tái tính metric/bootstrap.

| Trạng thái C3 trong snapshot | Số lần xuất hiện |
|---|---:|
| MATCH_INDEPENDENT | 771 |
| MATCH_WITHIN_MC | 12 |
| MISMATCH | 5 |
| PROVENANCE_OK | 26 |
| NOT_TRACEABLE | 4454 |
| Tổng | 5268 |

Ledger bao phủ 32 tài liệu. C1 tái dựng đủ 5268 vị trí token từ đúng source snapshot, kiểm hash của 13 evidence files và cả 814 liên kết tới saved values cùng phép làm tròn hiển thị. Trong đó có 128 bindings của các phát biểu bản thảo được C3 chọn để kiểm cụ thể. C1 giữ labels C3 theo phạm vi các phép tính Kaggle đã tiếp nhận, không mở rộng thành chứng nhận mọi câu.

Năm MISMATCH là các lần xuất hiện lặp của findings FAD đã biết; không là năm sai khác khoa học mới. PROVENANCE_OK chỉ truy được số gốc, chưa chứng minh tính độc lập. NOT_TRACEABLE gồm ngày, cấu hình và các con số chưa được map ngữ nghĩa; không có nghĩa 4454 số sai.

Manuscript audit riêng khóa bảy document hashes tại C1 `f29384cf0c66a39ad8c4d0635889f2d16c3f2b4c`. Bốn tài liệu trong ledger đã thay đổi trước intake hiện tại: evidence index, methods, plan và results. Những phần bổ sung sau snapshot, README mới và hướng dẫn tái lập hiện hành nằm ngoài chứng nhận đó. Không suy certificate cho PDF hoặc toàn manuscript từ một bảng token.

Giữ NOT_READY, giới hạn dependence/checkpoint exposure, metric/perceptual validity, selection/multiplicity và [ba FAD findings](C3_FAD_INTAKE.md). [Ledger ở immutable pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/55ba3bf0fd6ce5548a575c630c6ebd332db2d218/docs/lanes/c3/CLAIMS_LEDGER.csv), [review nội bộ C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/55ba3bf0fd6ce5548a575c630c6ebd332db2d218/docs/lanes/c3/RED_TEAM_REVIEW.md). N/no V/T/confirm và F8 trống không đổi.
