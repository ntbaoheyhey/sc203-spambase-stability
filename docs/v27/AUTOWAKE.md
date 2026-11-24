# Tự thức v27

Đã kiểm: automation `SC203 v27 tự thức` (`sc203-v27-t-th-c`) ACTIVE, chu kỳ 15 phút, gắn vào chính chat hiện tại.
Thời điểm tạo thực tế: 2026-11-17T19:24:52.650000+07:00 (giờ Việt Nam).
Thông điệp: `Tiếp tục v27: đọc docs/v27/REQUEST_v27.md, docs/v27/LEARNING_v27.md và docs/v26/STATE.md, làm tiếp ngay, không hỏi lại.`
Ba automation SC203 cũ đã PAUSED khi kiểm; không tạo bản sao, không đổi lịch cũ.
Đã kiểm: PID dispatcher 23904 không còn sống; không có watchdog/reminder/keep-alive SC203 đang chạy, do đó không có PID loại này cần kill. Không tác động daemon macOS.
Dispatcher là hàng đợi CPU được phép, chỉ giữ một tiến trình có lock. PID mới sẽ ghi ở STATE và receipt riêng sau reconcile.
Giả định: scheduler sẽ chuyển thông điệp vào chat theo lịch; chưa coi một wake tương lai là đã chạy. STOP hoặc yêu cầu dừng mới nhất luôn thắng; phải pause lịch khi dừng.

Đã kiểm: wake đầu tiên đã vào đúng chat lúc 2026-11-17T12:39:56.482Z (19:39:56 VN); đang làm dở nên tiếp bước hiện tại, không tạo dispatcher hoặc submit trùng.
