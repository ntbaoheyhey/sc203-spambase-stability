# Việc tiếp theo C1-v33

1. Hoàn tất khung paper ISMIR 2026 ở `paper/v33/`: sáu trang nội dung, bảng kết quả trống; compile/render/kiểm thị giác, rồi cập nhật draft PR #4 theo D1.
2. Tích hợp MERGE_READY mới theo immutable pin/prefix. C4-018 đã merge/push `212b6b0a21`; C3 nhận ownership harness. C2-026 vẫn queued, đã yêu cầu pin mới nhất.
3. Nhận E0 và đề xuất event panels của C3. G1/STATS_PLAN còn DRAFT: cần power, NI riêng loại, whole-functional bootstrap và dữ liệu nguồn mới mỗi event hoặc thiết kế xử lý reuse hợp lệ; không khóa chỉ bằng sửa nhãn.
4. C3 split đã ACK, lease v3 đã active; hỗ trợ transport/IAM lock theo yêu cầu C3. Canonical precision/export theo `PRECISION_AND_EXPORT.md`, không tạo run mới của C1 nếu không có ô claim.
5. G0 DIFFERENTIATE đã có 32 cards; đưa FlashSR/BaME cùng DisCoder/AudioGAR/VoiceBridge/StableSR vào paper. Không claim first input-aware music decoder.
6. MUSHRA/F8 hiện chỉ nháp P3. Nhóm cần duyệt chi tiết người nghe/power/consent trước thực hiện; C3 tạo package. Không nghe audio, không OFFICIAL khi F8 trống.
7. Venue deadline đã kiểm, nhưng ô ranking còn thiếu (CORE ISMIR/WASPAA không tìm thấy record, SCImago trả 403). Bổ sung khi có nguồn chính thức, không tự chọn venue cho HCMUS.
8. Mỗi wake: STOP, đĩa, git, inbox; observer C1 duy nhất PID7210 chỉ observe. Không khôi phục legacy PREPARED, không mở lại N/B1/V0/K6/test60.
