# K3 — một remedy mount theo v28b

Quyết định trước khi gửi r2: bỏ dependency `aajayagh/sc203-v26-k3-score-pilot-p0-r1` đang ERROR. Giữ hai nguồn waveform đã COMPLETE là `aajayagh/sc203-v26-k3-stage-pilot-r1` và `aajayagh/sc203-v26-k3-inference-pilot-r1`, cùng metric assets hiện có. Không tạo transport, không thay waveform/arms/cohort, không mở fixture mới.

Không có output COMPLETE đã kiểm chứa toàn bộ common-support của p0-r1. Vì vậy r2 không thể dùng nhánh reuse đã chuẩn bị. Remedy duy nhất này khởi động lại scorer chưa hoàn tất từ đầu vào COMPLETE: p0 tính common và full trong cùng job bằng decision profile; giữ last3, raw/aligned và full-support primary theo prereg. Common cũ được giữ nguyên với mọi hash trong manifest r1 và Git; không ghi đè, không lựa chọn giữa hai lần đo theo kết quả. Common mới chỉ dùng trong bảng diagnostic của lần chạy đầy đủ; verdict vẫn chỉ dùng full-support. Đây là recovery của job ERROR chưa hoàn tất, không gửi lại bất kỳ exact ref COMPLETE nào.

Parts1–3 r2 chưa từng submit, tiếp tục chạy cả common/full với wrapper đã qua workspace fixture. Chỉ đổi cấu hình mount/reuse và profile đã được reviewer chấp nhận; không đổi metric implementation hoặc gate. Nếu lần remedy này lỗi mount, park K3 và ghi DECISION_REQUEST; không tạo thêm attempt. Không dùng common4 cũ để tuyên bố pilot16 hoàn tất.
