# Precision v33: cờ phần mềm và phần cứng

Ghi rõ dtype, autocast và hai cờ TF32 trước run; không dùng nhãn FP32 đơn lẻ để coi hai recipe giống nhau. C4 tự tra ngày20/11/2026 vì A4 không khả dụng; chưa có phép đo GPU mới.

- [PyTorch2.11, numerical accuracy](https://docs.pytorch.org/docs/2.11/notes/numerical_accuracy.html#tensorfloat-32-tf32-on-nvidia-ampere-and-later-devices) mô tả TF32 cho Ampere và đời sau; phép nhân và convolution có cờ riêng. Dtype float32 không tự bảo đảm mantissa đầy đủ khi TF32 hoạt động. API allow_tf32 đang được thay bởi fp32_precision; giữ API đã pin trong code hiện tại, không trộn hai cách cấu hình.
- [NVIDIA T4](https://www.nvidia.com/en-us/data-center/tesla-t4/) xác định T4 dùng kiến trúc Turing. Suy luận từ hai nguồn: khi runtime đúng T4, bật cờ TF32 không tạo ra khả năng Tensor Core TF32 của Ampere. Đây là lý do tránh biến khác biệt tên cờ thành một gate khoa học; chưa là receipt numerical parity hay bảo đảm mọi backend cho kết quả bitwise như nhau.
- [SM5 PR5 implementation](https://github.com/AMAAI-Lab/SonicMaster/blob/cdf43061f2474e54ec91bd0b4903eb3e5d15a229/infer_single.py) đặt cả matmul.allow_tf32 và cudnn.allow_tf32 thành true trong main. C4 đã kiểm local source pin, SHA d0219cdbb13b6d7735c31dbbfac40da960c8d4a3a809609fa7a49f23dc9482ee. Vì vậy đặt false trước khi gọi CLI không đủ: CLI sẽ bật lại.

Áp dụng: manifest khai báo riêng hai boolean cùng ACK C1/C3. Runner EXACT FP32 chuẩn bị override đúng hai giá trị trong AST, giữ vendor bytes và ghi effective AST hash, không tự gọi đây là CLI nguyên trạng. C2 oracle hiện false/false; S khoa học còn cần C1 chốt chung với C3. Không đổi precision sau số, không dùng claim về T4 để bỏ kiểm dtype/hash/runtime. C4-025/C3-027 là quyết định còn mở, không phải thất bại khoa học.
