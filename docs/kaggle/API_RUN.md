# Chạy tự động qua Kaggle API

Đã xác nhận tài khoản được cấp T4 ×2 qua API ngày 04/11/2026. Không cần đăng nhập web để submit, kiểm trạng thái hoặc lấy output. HF access gate đã được chấp nhận và kiểm tra thành công; không dùng token trong notebook.

`prepare_offline_assets.py` tải các file cần thiết ở revision đã khóa, đối chiếu LFS SHA256/Git blob, giữ model card/license, rồi tạo input riêng tư dạng file phẳng. `SC203_ASSETS.json` ghi pin/hash/kích thước; loader kiểm toàn bộ trước khi tạo symlink về bố cục model. Không đổi trọng số hay chế độ inference. Mọi input và notebook đều private.

`autorun.py` chạy các phase calibration → baseline → validation → search → confirm → final. Dùng profile research 128/128/128. Calibration chỉ lấy hai validation row theo thứ tự ID, giữ nguyên manifest nghiên cứu. Mỗi phase giữ output ZIP và receipt; phase tiếp theo gắn output đã lưu của phase trước làm Input. Export được gọi cả khi có lỗi Python; không bảo đảm cứu được dữ liệu nếu nền tảng cưỡng bức hủy container trước export.

Image Kaggle thực ngày kiểm tra: GPU Python 3.13.16, torch/torchaudio 2.11.0+cu130, driver 580.178.04, hai Tesla T4. Các dependency cũ chưa hỗ trợ Python 3.13, nên bootstrap tạo Python 3.11.14 bằng uv 0.9.5, cài torch/torchaudio 2.8.0 và torchvision 0.23.0 từ cu126. Không sửa Python hay torch của image gốc. Phiên dùng Python 3.10–3.12 vẫn có nhánh tái dùng CUDA pair gốc.

Runner có giới hạn thời gian chủ động trước timeout cứng của Kaggle để dừng subprocess và xuất checkpoint. Campaign giữ nguyên 24/18 GPU-giờ trong plan; giới hạn một phiên không sửa ngân sách tổng, số trial hoặc seed. Quota tài khoản được đọc riêng từ Kaggle, không tự quy đổi thành tổng giờ của hai GPU.

Không có scalar control/candidate đạt constraint, thiếu checkpoint hoặc sai hash thì dừng trước test. Không sửa threshold, đổi dữ liệu hoặc dùng test để chọn phương pháp. Sau lỗi cần giữ receipt và chẩn đoán nguyên nhân trước retry.
