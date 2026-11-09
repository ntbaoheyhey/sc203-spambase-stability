# SC203 — bổ sung tài khoản Kaggle ngày 10/11/2026

## Đã xác minh

Người dùng yêu cầu bổ sung ba tài khoản cho các lượt chạy paper SC203. Hồ sơ đã được thêm vào `<HOME>/.config/sc203/kaggle-profiles.json`; tổng cộng có 5 hồ sơ. Hai hồ sơ cũ và giá trị mặc định được giữ nguyên.

Xác minh API lúc `2026-11-09T22:03:02.570555+00:00`; receipt cục bộ: `<HOME>/.config/sc203/kaggle-account-addition-20261109T220255Z.json`.

| Tài khoản mới | Token hoạt động | GPU quota còn lại (giờ) |
|---|---|---|
| `sirvesta128` | Có | 30 |
| `mnhcutephoomaique` | Có | 30 |
| `vientaifjs` | Có | 30 |

- Tổng quota còn lại được API báo cáo cho 3 tài khoản mới: 90 giờ GPU. Đây là quota tài khoản, không phải số T4-h đã tiêu thụ hoặc thay đổi ngân sách nghiên cứu.
- Các request IntrospectToken và GetAcceleratorQuotaStatistics đều trả HTTP 200; không tự retry.
- Token và cấu hình được lưu ngoài Git, quyền file `0600`; chỉ lưu username và quota vào ghi chú này.
- Không launch notebook, không cấp trial, không render/chấm metric; GPU tiêu thụ bởi việc thiết lập: 0 giờ.
- Ledger nghiên cứu không được chỉnh sửa. Không tái xác minh tổng ledger trong tác vụ thiết lập này.

## Phạm vi và việc còn chờ

- Yêu cầu mới bổ sung ba tài khoản được phép dùng cho các lượt paper SC203 sau; không thay đổi quy tắc B1 v18 chạy CPU Mac và không tự gỡ `STOP`.
- Runner v16 vẫn giữ allowlist hai tài khoản lịch sử; chưa mở rộng hoặc chạy runner trong lúc `STOP` còn tồn tại. Các lượt chạy mới phải dùng entry point phù hợp và chọn hồ sơ tường minh.
- Quota được API xác nhận tại thời điểm kiểm tra; khả năng cấp máy/accelerator chưa được thử bằng một job.
- B1 v18 dừng trước bước 1 theo §2.7 vì root `STOP` tồn tại; xem `docs/v16/HANDOFF_v18.md`.

## Bổ sung tiếp theo — 2026-11-09T22:05:43.514194+00:00

- Đã xác minh token hoạt động và thêm tài khoản `tietietie` theo yêu cầu mới của người dùng.
- API quota xác nhận còn 30 giờ GPU, đã dùng 0 giờ, đang giữ chỗ 0 giờ.
- Tổng cấu hình hiện có 6 hồ sơ. Bốn tài khoản mới trong chat được xác minh có tổng 120 giờ GPU còn lại tại các thời điểm kiểm tra tương ứng.
- Receipt cục bộ: `<HOME>/.config/sc203/kaggle-account-addition-20261109T220542Z.json`. Token/config quyền `0600`, ngoài Git.
- Hai request chỉ đọc đều HTTP 200; không retry, không launch GPU, không thay đổi STOP hay runner v16.
