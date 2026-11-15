# Điểm dừng v25

## 2026-11-15T04:25:13.578953+00:00 — HARD_STOP_SCOPE

Yêu cầu v25 §3 quy định: “Hard stops (end the session and report) … any non-SC203 account/project”.
Trong truy vấn inventory đọc tên/title các tài nguyên của tám tài khoản được phép, bộ lọc `infer|batch` quá rộng đã giữ nhầm metadata dataset mang tên ZAIC. Không mở dataset/files của dự án đó, không dùng tài khoản ngoài tám tên, không gửi job, không truy cập thư mục dự án ZAIC.

Dừng nghiên cứu tại đây theo hard stop. Đây là lỗi lọc phạm vi của phiên này, không phải bằng chứng thiếu quyền Kaggle. Đã siết bộ lọc trong `scripts/v25/inventory.py`, loại 4 bản ghi ngoài bộ tên được phép khỏi bản inventory mới tạo. Không xóa dữ liệu/audio/bằng chứng SC203. Bộ lọc sửa chưa được chạy lại qua mạng.

S1–S3 và chuyển tiếp WP2 đã push tại cb2168611c. T0 mới tách source SpeedUp, chưa chạy acceptance. L0 đã đọc một phần mã/paper, chưa hoàn thành sáu tài liệu; không đánh dấu DONE. K0 chưa xác định pipeline Table 1. Không có kết quả khoa học mới hay nhãn nghe.

Khi có lệnh tiếp tục: đọc STATE, kiểm STOP/disk, pull --ff-only; dùng inventory đã lọc để đọc source/output của các kernel SonicBoost/7000 thuộc SC203; tiếp tục L0/T0/K0. Chưa cần nhãn người nghe vì kit chưa phát.

## 2026-11-15T05:21:19.128214+00:00 — RESOLVED

resolved by user resume 2026-11-15. Thấy tên ngoài SC203 trong listing: loại bản ghi, không mở, log một dòng rồi tiếp tục. Không còn chờ người dùng tại HARD_STOP_SCOPE.

## 2026-11-15T05:27:43.717827+00:00 — PAUSED_BY_USER

Người dùng: “dừng nhé mình cần đi ra ngoài”. Đã tạo root STOP; không có GPU job v25 đã gửi. T0 core mới viết là bản nháp chưa kiểm, không được đánh dấu acceptance. Chỉ lưu checkpoint; đợi lệnh tiếp tục rõ ràng.

## 2026-11-15 14:05 — RESOLVED PAUSE

resolved by user 2026-11-15 14:05

Nguyên văn STOP được lưu trước khi xóa theo xác nhận trực tiếp của người dùng:

```text
PAUSED_BY_USER
2026-11-15T05:27:43.717827+00:00
User: dừng nhé mình cần đi ra ngoài
```

Đã gỡ STOP PAUSED_BY_USER; tiếp tục v25b §0b, không làm lại mục DONE.
