# Nhóm bắt đầu ở đây

**Phần chuẩn bị đã có; chưa chạy SonicMaster thật trên Kaggle.** Bản cập nhật 04/11/2026. Không cần làm ngay phần tài khoản/GPU mà nhóm đang để sau.

Đã có bốn notebook cho T4 ×2; code tải selective official data, cache baseline, train head, 32 trial search, 9 confirmation checkpoint, khóa test, đánh giá thống kê và xuất báo cáo. Đọc `PROGRESS.md` để thấy kiểm tra nào đã chạy thật. `METHODS_DRAFT.md` dùng cho phần phương pháp của báo cáo môn học.

## Khi nhóm sẵn sàng chạy

1. Hoàn tất quyền VAE trên tài khoản HF và Kaggle Secret `HF_TOKEN` như `README.md`.
2. Tạo Input riêng tư từ **SC203_SonicMaster_Kaggle.zip bản mới**; import notebook 01. Chọn GPU T4 ×2, Internet ON.
3. Chọn profile trước download. `starter` để thử khả năng chạy; `research` khuyến nghị cho nghiên cứu chính do phủ đủ attribute validation. Có thể thử starter train/validation rồi tạo run research mới; **chưa mở test starter** nếu định làm research.
4. Chạy notebook **01 → 02 → 04 → 03**. Đọc calibration trước cache dài; đọc validation/constraint trước test. Lưu Export sau từng phiên.
5. Sau mỗi export, giữ ZIP mới nhất và file log nếu có lỗi. Phiên sau gắn đúng một ZIP code và đúng một ZIP development mới nhất.
6. Sau final, đọc `report/REPORT.md`, bảng CSV, `hypotheses.json` và raw receipts. Bổ sung số thực vào bản thảo; kết quả âm vẫn phải báo.

## Khi nào cần dừng để xem lại

| Tình huống | Hành động |
|---|---|
| Không có quyền VAE / CUDA OOM | Giữ log; sửa điều kiện development trước chạy dài |
| Không có scalar/candidate đạt constraint | Chưa mở test; đọc attribute errors, ghi amendment nếu đổi thiết kế |
| Search chưa đủ 26 trial / confirmation chưa đủ 9 | Export rồi resume cùng code/config; không bỏ seed/control |
| Importance inconclusive | Báo chưa xác định được; không bịa ranking |
| Sắp hết phiên/quota | Export trước khi rời phiên; temp không bền vững |
| Có output từ ZIP code 03/11 | Giữ export cũ; bản mới có digest khác, dùng run mới |

## Phân công gợi ý

- Người điều hành: tài khoản, quota, notebook và export.
- Người kiểm thí nghiệm: calibration, logs, cache/lock, status search/confirmation.
- Người phân tích: CSV, ràng buộc từng attribute, CI/Holm, no-op/failure cases.
- Người viết: chuyển bản nháp phương pháp thành báo cáo, cập nhật kết quả thật và giới hạn.

Phần chưa thể điền trước: VRAM/RTF T4, thời gian chạy toàn bộ, SSIM/attribute/no-op thực, cấu hình thắng, hiệu ứng ba seed, test CI/p và kết luận H1–H3. Chưa làm nghe chủ quan hoặc khẳng định novelty. Xem `METHODS_DRAFT.md` và `AMENDMENT.md` để dùng đúng phạm vi.
