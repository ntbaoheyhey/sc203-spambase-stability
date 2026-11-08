# WS4 — đường thực thi GPU, khóa trước submission

## Verified

Apollo được chọn trước khi có điểm validation trong `second-model/selection.json`; checkpoint, kiến trúc và chế độ full-file giữ nguyên. CPU đã chạy hơn bốn mươi phút mà chưa có receipt nguồn đầu tiên. Mẫu stack chỉ đọc ghi nhận convolution/NNPACK đang làm việc; không kết luận tiến trình bị treo. Tập input validation hiện có `lquangnhtt/sc203-development-20261106` được đọc lại thành công, private và inventory khớp. Đây là nguồn WS4 riêng, không phải ref R2 đang bị chặn.

Quota mới của cả hai account được lưu dưới `second-model/gpu-preflight/`. Lquangnhtt có phần quota khả dụng lớn hơn nên được chọn theo WS4. Chỉ submit sau kiểm gate mới, ghi intent và xác nhận worker Apollo CPU đã dừng. Không phát lại submission nếu intent tồn tại.

Đường dự phòng này thuộc quyền GPU WS4 tối đa hai T4-giờ đã có trong prompt. Không cần s1-create hoặc MPS-cast. Chỉ một private kernel, đủ cùng sáu mươi tư nguồn validation theo thứ tự source_id tăng dần, không chia nhỏ lượt để né ngân sách. Giữ Apollo `sr=44100, win=20, feature_dim=256, layer=6`, float32, eval/inference_mode, seed15007, full prefix1320960, không chunk, không autocast, không đổi checkpoint hoặc tune. CUDA TF32 tắt, ghi phiên bản runtime thực trong receipt. Không giả định bitwise tương đương CPU/T4; mọi output GPU được ghi rõ thiết bị.

Kernel chỉ inference Apollo; năm paired metric và FAD-CLAP v2 vẫn tính trên CPU theo PREREG_v15 khi tải output về. CPU Apollo chưa hoàn tất được giữ như chẩn đoán runtime, không trộn vào hàng mô hình T4. Không lựa chọn giữa output CPU/T4 theo điểm. Nếu GPU thiếu nguồn hoặc gặp lỗi thì báo partial/BLOCKED, không thay checkpoint hoặc chạy cấu hình khác.

Hard timeout Kaggle2700giây cho tối đa hai T4; chi phí phần runtime chặn ở1,5T4-giờ, margin1,25 cho gate là1,875T4-giờ, vẫn dưới trần WS4 hai giờ. Worker dành ít nhất180giây cuối để export và dừng trước nguồn tiếp theo nếu không còn đủ dự toán. Sau lượt chạy ghi chi phí từ session và quota, giữ reserve tối đa hai giờ nếu chưa thu được receipt. Không dùng quota ước đoán để submit.

Hash archive và từng input phải khớp trước load model. Checkpoint công khai được tải một lần từ revision Hugging Face đã pin, SHA256 khớp bản local; mã Apollo đóng gói từ các file đã pin. Lỗi403/429/hash mismatch dừng nhánh, không retry. Không upload dataset mới hoặc đưa input vào public kernel. Chỉ output nghiên cứu về account của dự án; không tuyển người, publish hoặc liên hệ ai.

Nguồn đã mở: mã inference chính thức `JusperLee/Apollo` được pin trong `second-model/assets.json` hỗ trợ CUDA và full-file; model card cùng receipt ghi licenseCC-BY-SA-4.0 và tác vụ codec restoration. SourceSDK Kaggle cài local ghi `machine_shape=NvidiaTeslaT4` và `session_timeout_seconds`; wrapper phải dùng APItyped hiện hành, không đoán tham số CLI cũ. Các nguồn phương pháp đã có trong selection và LIT_REVIEW_v15.

## Assumed

Chưa biết thời gian CUDA thực hoặc đủ hoàn tất toàn bộ nguồn trong giới hạn hay không. Chưa có kết quả Apollo hoặc bằng chứng tương đương CPU/T4. Điểm feasibilityCPU ban đầu là giả định và hiện chưa được xác nhận. Đổi thiết bị thực thi không mở lựa chọn mô hình mới, không thay metric/tolerance/threshold đã khóa.
