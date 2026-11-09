# Việc cần con người v16

## Trạng thái hiện tại

Không còn câu hỏi xin quyền nào chặn B1. Người dùng đã đồng ý bản sửa
KL/PQ/lag; tiếp tục hai lượt chấm hiện hữu theo
`GATE_AMENDMENT_AUTHORIZED.md`, không hỏi lại. Các đoạn chờ quyền bên dưới
là lịch sử trước khi được đồng ý, không phải trạng thái đang chờ.

Bộ nghe có B1 đã hoàn tất kiểm tra kỹ thuật; cách chạy nằm trong
`listening_kit/OPERATOR.md`. Người dùng tự tuyển người và tổ chức nghe khi
thuận tiện. Chưa có kết quả nghe từ con người; việc này không chặn lượt
chấm B1 hoặc lựa chọn tham số trên official validation đang chạy.

## Thông tin đầu vào và lịch sử

- Người dùng tự tổ chức nghe và tuyển người; không liên hệ ai từ phiên này.
- JOIN / LEVEL_EXPORT / CLIP_AUDIT_V2 không khả dụng; không yêu cầu lại.
- PRE-COMP không tồn tại; thí nghiệm teammate là post-hoc VRG. F5=NO; tự chuẩn bị official-val.
- Không có câu hỏi chặn B1 core tại khởi động. Gói light và metadata đã tìm thấy.

## Phát sinh sau kiểm dữ liệu (19:23Z)

- Hai điều kiện bắt buộc của prompt vẫn FAIL: KL parity1e-6relative và lag≤1sample trên≥99%file. Đề xuất cụ thể ở `PROPOSED_GATE_AMENDMENT.md`, chưa được cho phép và chưa áp dụng. Nếu người dùng giữ nguyên khóa, tiếp tục các việc độc lập và giữ B1 NOT SCORED; không tự tạo một PASS.
- Nếu môi trường chấm gốc còn tồn tại, thông tin hữu ích để truy nguyên KL là `numpy.show_config()`, `numpy.show_runtime()`, CPU model, số thread BLAS và build/wheel identity; gói hiện có chỉ ghi package versions. Không yêu cầu cache val280, không liên hệ teammate hay bất kỳ ai từ phiên này.
- Người dùng vẫn tự tuyển người nghe. Bộ nghe có B1 chưa thể giao khi chưa có audio B1 hợp lệ; không dùng bản lặp X/S mang nhãn B1 để lấp chỗ trống.

Đã gửi câu hỏi rõ ràng về bản sửa hai chốt trong lượt tiếp tục sau19:48Z. Đang chờ câu trả lời; chưa coi im lặng hay yêu cầu tiếp tục chung là đồng ý sửa protocol. Các phần độc lập vẫn tiếp tục.

21:45Z: đã gửi bản hỏi cập nhật, nêu rõ cả phát hiện PQ muộn hơn, kèm `PROPOSED_GATE_AMENDMENT_PQ_ADDENDUM.md`. Đề xuất giờ bao gồm KL, PQ và chốt lag thô; tất cả tiêu chí thắng và quy tắc chỉ chọn trên validation giữ nguyên. Chưa có câu trả lời, chưa áp dụng bản sửa. Bộ xử lý từng mẫu và lưu trữ chính xác vẫn được hoàn thiện độc lập.

## Resolved by explicit user approval

2026-11-08T23:38:30.146982+00:00: User authorized both KL/PQ/lag proposals explicitly. See GATE_AMENDMENT_AUTHORIZED.json and .md. No additional approval is needed for those changes; prospective numerical controls and all other original conditions still apply.

2026-11-09T00:24:03.032979+00:00: the user again explicitly approved the documented amended protocol
and disclosure. Earlier PENDING statements are historical. No user permission
blocks the B1 fixed or validation execution; both are running. Listening
recruitment remains solely the user's responsibility.

Current continuation: protocol approval remains resolved and must not be requested
again. The listening kit is technically delivered; OPERATOR.md contains the local
launcher and recruitment remains the user's task. No human listening evidence
has been fabricated. Current interruptions are operational, not missing consent.
