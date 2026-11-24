# Kiểm tra bản cập nhật 04/11/2026

**64 passed / 8,92 giây**, gồm 23 tests Kaggle + 41 legacy regression. Đây là macOS/Python 3.11/torch 2.8 CPU, không phải T4 và không phải kết quả nghiên cứu. Receipt mới: `validation_receipt.json`; receipt trước: `validation_receipt_20261103.json`.

- 25 Python files AST-parse; 4 notebook nbformat-valid, code cells compile.
- Ruff 0.14.2 E9,F và format pass; git whitespace check pass.
- Regression: running receipt thiếu seconds, budget tính cả job hoàn thành về sau, heartbeat/resume, tie rule, scalar blend không đổi khi test constraint thất bại, partial campaign checkpoint bị từ chối.
- Thống kê: signed ranks/zero effects, cluster counts không tăng do duplicate hoặc seed, rule H1–H3 cần đủ effect/CI/Holm/constraint.
- Pairwise: hàm cộng cho zero interaction, hàm tích cho interaction đúng cặp; constant surrogate trả undefined fraction.
- Synthetic 32-trial campaign: overall + EQ/Dynamics fANOVA/PED, 45 pairwise surrogate, 200 bootstrap mỗi phân tích, zero bootstrap failures, 79,32 giây; fixture được lưu ở `.qa`, không đưa số quality giả vào deliverable.
- Gói ZIP thử được giải nén độc lập: 58 file khớp SHA256, 23 tests Kaggle pass khi tắt pytest config của repo (không mượn source tree). Lần inline verifier đầu lỗi newline trước giải nén; đã sửa rồi mới kiểm thành công.
- Report integration xuất Markdown/CSV/PNG/hypotheses từ synthetic run; PNG đã xem trực tiếp để kiểm layout. Không dùng hình fixture làm hình nghiên cứu.
- Audit metadata kiểm toàn bộ SHA256 sidecar, tái sinh cả hai manifest khớp, 0 source overlap trong split; starter test nằm trong research test. Audit mới tại `data_audit/`.

Các lỗi trong lượt phát triển: Ruff chưa có trong environment nên cài riêng vào `.qa/lint`; literal newline trong script report đã sửa trước AST/tests; hai unused imports đã dọn. Một lượt 64 tests trước thay thứ tự encode OOF đã pass 10,88 giây; lượt cuối sau đồng bộ encode surrogate pass 8,92 giây. Không coi các lượt lỗi là kiểm chứng thành công.

Chưa kiểm chứng trong image Kaggle thật: dependency installation/CUDA compatibility, VRAM/RTF T4, pretrained outputs, chất lượng head, HPO thực hoặc held-out scores. Pairwise là approximate partial dependence, không phải exact ConfigSpace/fANOVA; bootstrap không đo integration error. Không dùng software tests để kết luận H1–H3.

---

# Lịch sử kiểm tra 03/11/2026

Ngày 03/11/2026. Receipt máy đọc: `validation_receipt.json`. Môi trường kiểm tra là macOS/Python 3.11/torch 2.8 CPU, dependencies phụ trong `.qa/deps` của worktree; không sửa environment hoặc kết quả nghiên cứu cũ.

| Nội dung | Kết quả |
|---|---|
| Suite mới | 16 passed; gồm geometry/prefix và integration train/resume/evaluate/lock/export/restore/report |
| Legacy regression subset | 41 passed; runlog, audio runlog, pipeline, numerics, order |
| Lần chạy chung trước bổ sung restore helper | 55 passed / 9,78 s |
| Suite mới sau bổ sung restore helper | 14 passed / 2,86 s; sau sửa VAE support là 16 tests |
| Lượt cuối sau sửa VAE support | 57 passed / 9,09 s gồm 16 mới + 41 legacy |
| Python source / notebook | 21 file AST parse; 4 notebook nbformat-valid và mọi code cell compile |
| Lint | Ruff E9,F pass; code tự viết được format |
| Default head | 79.110 tham số, output ban đầu đúng baseline; correction cap/tail/gradient được kiểm |
| Train ngắt/resume | Synthetic 4 update CPU; weights sau resume khớp bit-exact với chạy liền |
| Test guard | Sai official role/checkpoint/precision/manifest/code bị chặn; fake lock bị chặn trước audio |
| Export/restore | Hash toàn bộ file; archive nguyên tử; lặp restore không ghi đè progress mới |
| Data audit | 1.894 sidecar / 175.000 rows / 25.000 sources; zero official split overlap |
| Transport thực | 1 input+target train: PCM bằng Parquet, max difference 0; tải từng mẫu và resume qua hash thành công |
| Vendor | Import TangoFlux/diffusers/transformers với pin thành công; chưa load trọng số |
| Importance | 32 synthetic trial, fANOVA/PED và 200 bootstrap chạy hết, zero bootstrap failure; không là nghiên cứu thực |

Các lỗi đã gặp và sửa: thiếu dependency trong environment local; race đọc manifest cũ trước khi thêm global_index; cột Parquet dạng binary khác representation viewer; lỗi literal newline của script generation; kỳ vọng test cũ chưa phù hợp identical-lock resume. Review cuối phát hiện VAE output ngắn hơn input 2.040 samples: đã sửa common-prefix policy và thêm test hình học/tail trước bàn giao. Có một lần integration restore fail vì syntax của helper, sau đó sửa và suite mới pass. Không dùng những lượt lỗi làm evidence thành công.

Chưa kiểm chứng: cài/chạy toàn notebook trong image Kaggle thực, CUDA T4 fit, RTF/VRAM, baseline output thực, loss/SSIM trên audio chính thức, HPO thật, final test. Receipt địa phương không thay thế `preflight/environment.json` và `calibration.json` của phiên Kaggle.

Không lấy điểm synthetic làm số báo cáo. Không có tải/chấm từng audio official test trong lượt chuẩn bị; phép so Parquet chỉ decode một train row. Artifact nghiên cứu v2/v3/v4 giữ nguyên, branch Kaggle độc lập.

Git whitespace check áp dụng cho code/tài liệu tự viết; vendor giữ nguyên bytes upstream và có .gitattributes miễn whitespace để không phá pin/hash.
