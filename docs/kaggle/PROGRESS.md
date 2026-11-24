# Tiến độ SC203 · 04/11/2026

**Đã hoàn tất lượt chuẩn bị và sửa lỗi chạy được ở máy hiện tại. Nghiên cứu thực nghiệm chưa hoàn tất vì chưa chạy trên GPU Kaggle.** Đề tài/official data/T4 ×2 đã được nhóm xác nhận; không còn chờ duyệt đề tài.

| Phần việc | Trạng thái và bằng chứng |
|---|---|
| Bộ chạy Kaggle | 4 notebook, thứ tự 01 → 02 → 04 → 03; bundle code/config/vendor/metadata |
| Data | Audit 1.894 sidecar, 175.000 rows/25.000 sources; zero official split overlap; manifests tái sinh khớp |
| Subset | 54.981 rows đủ điều kiện; chọn một row/source; research 128/128/128 phủ đủ 12 attribute validation |
| Resume | Đã sửa receipt `running` thiếu elapsed; heartbeat và tính budget mọi job cũ trước retry |
| Validation → test | Giữ nguyên alpha; chặn campaign thiếu checkpoint; tie rule 0,005 theo preregistration |
| Thống kê | Rank-biserial, CI/Holm, constraint, no-op/group diagnostics, multi-seed N đúng, SD/range, H1–H3 |
| Importance | fANOVA/PED main effects, group stability; 45 pairwise PD approximation + 200 bootstrap |
| Báo cáo | Script xuất Markdown/CSV/biểu đồ/10 delta thấp nhất; không điền score trước chạy |
| Bản thảo | `METHODS_DRAFT.md`: phương pháp, định nghĩa giả thuyết, bố cục kết quả và giới hạn |
| Kiểm chứng | Chi tiết và receipt tại `VALIDATION.md` / `validation_receipt.json` |

## Phát hiện cần nhóm biết

Validation starter thiếu airy/boom/bright/mic/vocal xuất hiện ở test. Research có đủ 12 attribute, nhưng số mẫu vẫn nhỏ và chưa có power guarantee. Research chứa toàn bộ source của starter ở từng split, bao gồm test. Dùng starter để thăm dò train/validation; không mở test starter nếu định chuyển sang research.

Pairwise mới là xấp xỉ partial-dependence variance, không phải exact ConfigSpace/fANOVA của proposal; OAT theo top-2 importance vẫn được thay bằng hai semantic ablations theo amendment. Group correlation/top-3 overlap chỉ mô tả, chưa CI cho rank stability. Không dùng những phần này để tuyên bố đã thực hiện nguyên xi proposal cũ.

## Phần còn chờ khi nhóm sẵn sàng

- Quyền VAE và một phiên Kaggle T4 ×2; cài môi trường thật và calibration VRAM/RTF.
- Baseline cache, head training, HPO và confirmation trên audio official thực.
- Chốt thiết kế bằng validation rồi chạy đúng một batch test đã khóa.
- Phân tích thất bại thực, hoàn thiện kết quả/bàn luận và kiểm tra báo cáo cuối bằng các output đó.

Không có điểm SonicMaster thực, kết luận cải thiện, kết quả nghe hoặc bảo đảm fit T4. Bộ kiểm tra CPU/synthetic chỉ kiểm chứng phần mềm. Các output và nghiên cứu cũ giữ nguyên; thay đổi nằm ở branch `codex/sonicmaster-kaggle`.
