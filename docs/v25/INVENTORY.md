# Inventory SC203 — tiếp tục v25b

Đã phân trang PROFILE/MY và thử riêng COLLABORATION/USER_SHARED_WITH_ME trên cả tám tài khoản. COLLABORATION tiếp tục lỗi HTTP 500; shared dataset trả kết quả nhưng chưa có owner khác trong nhóm. Không suy đây là bằng chứng không có tài nguyên chia sẻ. Danh sách owned của cả tám account vẫn bao phủ các owner nhóm được phép; kiểm quyền mount cụ thể trước mỗi job. Tên ngoài phạm vi bị loại trước khi lưu, không mở nội dung.

| Account | Kernels owned/shared | Datasets owned/shared | GPU available (h) |
|---|---:|---:|---:|
| aajayagh | 159/0 | 14/0 | 30.000 |
| cementtttt | 25/0 | 0/0 | 14.543 |
| lquangnhtt | 159/0 | 14/0 | 24.490 |
| mnhcutephoomaique | 76/0 | 5/0 | 18.499 |
| sirvesta128 | 46/0 | 4/0 | 30.000 |
| tietietie | 66/0 | 4/0 | 14.531 |
| tnpham1710 | 25/0 | 0/0 | 12.523 |
| vientaifjs | 39/0 | 0/0 | 10.803 |

Bằng chứng: `outputs/v25/provenance/*_inventory.json`, gồm kết quả từng view và thời điểm đọc quota mới. Đọc lại quota ngay trước GPU. Bước inventory không gửi job.
