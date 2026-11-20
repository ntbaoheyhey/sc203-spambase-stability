# POST dùng Apollo configuration 2 đã kiểm

POST là áp dụng Apollo lên S; không phải tái lập điểm công bố. Đọc nguồn ngày 20/11/2026.

- [Apollo, ICASSP 2025](https://arxiv.org/abs/2409.08514) mô hình hóa các dải tần cho phục hồi audio chất lượng cao, đặc biệt hư hại codec. Khả năng xử lý output VAE/SonicMaster là giả thuyết chuyển miền cần đo.
- [README ở source pin](https://raw.githubusercontent.com/JusperLee/Apollo/e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6/README.md) có đường full-file và ví dụ bounded-memory 6s/1s/1s/batch2. Đây là nguồn cấu hình 2 đã đăng ký trước smoke, không phải sửa theo quality.
- [Implementation inference.py cùng pin](https://github.com/JusperLee/Apollo/blob/e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6/inference.py) và model/license local đã kiểm trong `apollo_pins.json`; code/weights CC-BY-SA-4.0, không phải MIT như thẻ A4 cũ.

Áp dụng: giữ FP32, source/weight/hash, seed 0 và configuration 2; nhận đúng S SM5 của C3. Full-file OOM và smoke P5 lịch sử vẫn báo riêng. Không search chunk/precision thêm, không dùng smoke P5 để khẳng định đã chạy trên DEV_FIT SM5. Nếu lỗi hạ tầng, sửa đường dẫn/install tối đa ba cách khác nhau; không đổi cấu hình inference sau số.
