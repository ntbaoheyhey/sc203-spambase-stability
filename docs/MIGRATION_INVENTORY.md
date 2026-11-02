# Rà soát toàn bộ repo trước khi chuyển MSR

Commit gốc: `f6259bd534db1cc3d2d3e46923162878c1befc55`. Tag lưu trữ đã xác minh trước khi xóa.

| File gốc | Xử lý | Lý do |
|---|---|---|
| `.github/workflows/checks.yml` | Giữ đường dẫn, viết lại | Thay CI R bằng test Python CPU (giữ 12 gốc, bộ v2 tổng 29) |
| `.gitignore` | Giữ đường dẫn, viết lại | Cập nhật ignore cho Python MSR |
| `CONTRIBUTING.md` | Giữ đường dẫn, viết lại | Giữ quy trình PR, cập nhật cho MSR |
| `R/core.R` | Xóa | Mã hoặc dependency riêng của Spambase |
| `README.md` | Giữ đường dẫn, viết lại | Viết lại mục tiêu và cách chạy MSR |
| `config.R` | Xóa | Mã hoặc dependency riêng của Spambase |
| `data/spambase.DOCUMENTATION` | Xóa | Dữ liệu Spambase, đã lưu ở tag |
| `data/spambase.data` | Xóa | Dữ liệu Spambase, đã lưu ở tag |
| `data/spambase.names` | Xóa | Dữ liệu Spambase, đã lưu ở tag |
| `data/spambase.zip` | Xóa | Dữ liệu Spambase, đã lưu ở tag |
| `docs/checksums.sha256` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `docs/presentation-outline.md` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `docs/report.md` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `docs/setup-session.txt` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `docs/tasks.md` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `docs/week-2-plan.md` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `docs/work-log.md` | Xóa | Tài liệu hoặc checksum đề tài cũ |
| `package-lock.csv` | Xóa | Mã hoặc dependency riêng của Spambase |
| `results/full-summary.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/LASSO-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/SS_c0.60_q1.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/SS_c0.60_q1.5-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/SS_c0.60_q2.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/SS_c0.90_q1.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/SS_c0.90_q1.5-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/SS_c0.90_q2.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-001.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-002.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-003.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-004.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-005.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-006.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-007.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-008.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-009.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-010.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-011.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-012.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-013.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-014.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-015.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-016.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-017.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-018.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-019.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-020.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-021.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-022.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-023.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-024.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-025.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-026.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-027.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-028.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-029.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-030.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-031.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-032.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-033.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-034.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-035.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-036.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-037.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-038.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-039.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-040.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-041.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-042.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-043.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-044.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-045.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-046.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-047.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-048.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-049.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-050.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-051.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-052.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-053.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-054.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-055.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-056.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-057.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-058.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-059.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-060.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-061.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-062.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-063.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-064.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-065.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-066.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-067.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-068.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-069.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-070.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-071.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-072.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-073.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-074.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-075.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-076.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-077.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-078.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-079.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-080.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-081.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-082.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-083.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-084.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-085.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-086.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-087.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-088.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-089.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-090.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-091.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-092.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-093.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-094.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-095.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-096.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-097.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-098.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-099.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/bootstrap-100.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/comparison.png` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/comparison.svg` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/config.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/invocations.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/manifest.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/paper-visual-estimates.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/per-bootstrap.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/session-info.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/stability.png` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/stability.svg` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/stabs-defaults.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/summary.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/wall-time.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/full/warnings.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot-summary.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/LASSO-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/SS_c0.60_q1.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/SS_c0.60_q1.5-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/SS_c0.60_q2.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/SS_c0.90_q1.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/SS_c0.90_q1.5-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/SS_c0.90_q2.0-selections.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/bootstrap-001.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/bootstrap-002.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/bootstrap-003.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/bootstrap-004.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/bootstrap-005.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/comparison.png` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/comparison.svg` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/config.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/manifest.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/paper-visual-estimates.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/per-bootstrap.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/session-info.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/stability.png` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/stability.svg` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/stabs-defaults.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/summary.csv` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/wall-time.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/pilot/warnings.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay/bootstrap-001.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay/config.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay/manifest.rds` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay/session-info.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay/stabs-defaults.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/replay/wall-time.txt` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/resume.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/tests.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `results/verification.log` | Xóa | Kết quả hoặc checkpoint R cũ, đã lưu ở tag |
| `scripts/report.py` | Xóa | Mã hoặc dependency riêng của Spambase |
| `scripts/run.R` | Xóa | Mã hoặc dependency riêng của Spambase |
| `scripts/setup.R` | Xóa | Mã hoặc dependency riêng của Spambase |
| `scripts/summarize.R` | Xóa | Mã hoặc dependency riêng của Spambase |
| `tests/test.R` | Xóa | Test riêng của bài toán R cũ |
| `tests/verify_runs.R` | Xóa | Test riêng của bài toán R cũ |
| `vendor/PROVENANCE.md` | Xóa | Mã tham khảo cho Spambase |
| `vendor/getStability.R` | Xóa | Mã tham khảo cho Spambase |
| `vendor/lasso_vs_stabilityselection_Housing.R` | Xóa | Mã tham khảo cho Spambase |
