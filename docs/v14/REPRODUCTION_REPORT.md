# R2: tình trạng theo đường chạy

## Verified — Đã xác minh
| Đường | Trạng thái | Bằng chứng |
|---|---|---|
| Kaggle s1, ref cũ | BLOCKED:403 bằng token owner, không retry | old-owner-403-provenance.json |
| Kaggle s1, ref riêng mới | BLOCKED: upload blob HTTP200, create dataset TypeError; intent đã dùng, không gửi lại | new-private-s1/upload-result.json |
| Kaggle s2, lquangnhtt | BLOCKED: chưa có quyền với archive private của aajayagh; không tự cấp quyền/chuyển owner | ledger-plan.json |
| Mac MPS | BLOCKED: positional embedding dùng float64 chưa được MPS hỗ trợ; không đổi dtype khóa | device-pilot-mps/result.json |
| Mac CPU | Hai pilot đạt tolerance; full BLOCKED bởi dự toán 26.937 giờ >14 giờ | device-pilot-cpu/result.json |

Đường dẫn receipt trong bảng tương đối với `outputs/v14_20261107T161546Z`. CPU pilot mất 329.435 giây wall, peakRAM9.267GB. Dự toán chỉ inference +margin25%, chưa cộng scoring, nên không đủ điều kiện full ngay cả khi equivalence8/8 thành công. Sáu mẫu equivalence còn lại không được báo là đã chạy; chặn downstream trước chi phí không cần thiết. Không có R2/R2-alt đầy đủ, không FROZEN_SELECTION, chưa chấm83 test.

## Assumed — Chưa xác minh
Chưa biết private dataset mới có tồn tại server-side sau lỗi create hay không. Không coi HTTP200 blob là dataset hoàn tất/hash verified. Không có đủ kết quả để đối chiếu bảng paper; verdict **unavailable**, không phải scientific no-match. Phạm vi mục tiêu: partial reproduction on the locked474-source cohort; chưa hoàn tất mục tiêu đó.
