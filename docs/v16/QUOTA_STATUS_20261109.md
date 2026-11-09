# Quota hai tài khoản — kiểm tra trực tiếp 09/11/2026

Verified lúc 05:39:29 UTC (12:39:29 VN), bằng API chỉ đọc, không gửi notebook
và không dùng GPU. Chỉ kiểm tra hai tài khoản đã được cho phép.

| Tài khoản | Đã dùng trong tuần | Đang giữ chỗ | Còn dùng được | Hạn mức tuần |
|---|---:|---:|---:|---:|
| aajayagh | 6,311183 giờ | 0 | 23,688817 giờ | 30 giờ |
| lquangnhtt | 0,378509 giờ | 0 | 29,621491 giờ | 30 giờ |

API báo thời điểm reset là 14/11/2026 00:00 UTC, tức 07:00 VN. Tổng quota tuần
còn khoảng 53,31 giờ. Đây là thông tin tại thời điểm kiểm tra, không phải cam
kết rằng tài khoản sẽ không được chủ tài khoản sử dụng sau đó.

**Quota tuần khác ngân sách dự án.** Sổ dự án đang ghi nhận bảo thủ
35,495520382 T4-giờ, tính cả phần dự phòng; còn 22,504479618 T4-giờ tới chốt
58. Khoảng trống này không tự mở rộng quyền chạy: WS4 đã giữ toàn bộ 1 giờ,
còn F4 chỉ cho tối đa 2 giờ bổ sung cho pilot B1-learned nếu các điều kiện
khoa học cho phép. Đánh giá hướng hiện vẫn 14/21, chưa khuyến nghị huấn luyện.

Hai lượt B1 cố định và chọn tham số hiện chấm trên Mac. Chậm hoàn tất không
phải do hết quota Kaggle. Không đổi môi trường chấm đang khóa để sử dụng số
quota còn dư, và không quy đổi quota tuần thành số giờ GPU đã thực sự tiêu thụ
của từng thí nghiệm.

Nguồn chỉ đọc: `outputs/v16_20261108T162135Z/quota-refresh-20261109T0539Z/`,
gồm intent, xác nhận đúng username, trạng thái HTTP và kết quả từng tài khoản.
Không lưu credential trong các biên nhận. Sổ dự án: v8
`budget-ledger-accounts.jsonl`, `registry/v15-gpu-ledger.jsonl` và
`registry/v16-gpu-ledger.jsonl`. Không có submission hay giờ GPU mới.
