# Kế hoạch ledger v14

## Verified — Đã xác minh
Tổng từ ledger theo account: 23.693539570463 T4-giờ. Không có submission mới. Mỗi shard dự toán2,8×1,25=3,5 T4-giờ. Tổng dự toán sau cả hai=30.693539570463≤58.

| Shard | Account | Đã dùng | Cap mới | Dùng + margin | Gate số học |
|---|---|---:|---:|---:|---|
| s1 | aajayagh | 22.236671547642 | 29.0 | 25.736671547642 | PASS |
| s2 | lquangnhtt | 1.456868022821 | 29.0 | 4.956868022821 | PASS |

Hai quota reset2026-11-14 00:00Z (07:00 Việt Nam). Ledger tích lũy nghiên cứu khác quota tuần; không xóa lịch sử khi reset.

## Assumed — Điều kiện chưa đạt
- s1 chỉ submit sau private ref hợp lệ, hash archive remote khớp và intent mới. Không sửa/refill intent cũ.
- s2 dự kiến lquangnhtt; model assets riêng đã có receipt lịch sử nhưng archive R2 cũ thuộc aajayagh. Không mặc định private cross-account access. Nhánh Kaggle s2 còn chặn; R2-alt có thể chạy riêng dưới DEVICE DEVIATION.
- Không chuyển s2 sang aajayagh chỉ để né mapping hoặc gate. Mọi chi phí thực cần receipt session trước ledger mới.
