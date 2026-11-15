# Sửa khởi tạo VAE FP16 — 16/11/2026 VN

Câu hỏi: vì sao T0 chạy APPROX sau FP32 được nhưng shard bắt đầu bằng FP16 lại lỗi? Log A-p02 dừng ở `copy.deepcopy(self.vae32)` trước item đầu; đây là lỗi mã, tính attempt 1, không phải lỗi nền tảng.

Nguồn thực sự mở: [PyTorch weight_norm](https://docs.pytorch.org/docs/2.15/generated/torch.nn.utils.weight_norm.html) mô tả hook tạo lại weight trước forward; [Tensor.__deepcopy__ implementation](https://raw.githubusercontent.com/pytorch/pytorch/main/torch/_tensor.py), dòng 121–130, từ chối nonleaf tensor và nhắc weight_norm; [Diffusers ModelMixin](https://huggingface.co/docs/diffusers/en/api/models/overview#diffusers.ModelMixin.from_pretrained) cho phép load từ thư mục local với `local_files_only=True`; [Oobleck API](https://huggingface.co/docs/diffusers/en/api/models/autoencoder_oobleck) xác định encoder/decoder. Mã dự án `core.py`, `t0_worker.py`, `a_inference_worker.py`: T0 warm FP32 trước APPROX; A có shard bắt đầu bằng FP16. Sự khác thứ tự là giải thích cần kiểm, chưa là kết quả parity.

Áp dụng: tạo VAE thứ hai từ đúng checkpoint local đã hash-verified, giữ nguyên FP32 rồi chuyển riêng bản mới sang half. Không đổi checkpoint, hook, architecture, precision factors, RNG seed hoặc EXACT. Không half→float bản FP32; không tháo weight_norm để né lỗi.

Pilot Kaggle 4 nguồn TRAIN chọn bằng metadata SHA, cap 900 s GPU session (0,25 quota-h tính vào Phase A). Mỗi GPU kiểm half-first, sau đó legacy FP32, legacy half sau warmup, và các precision FP32/VAE-half/AMP/both. Điều kiện: các state tensors FP32 không đổi; half weights đúng FP32 cast; mọi output finite; repaired-vs-legacy warmed max abs ≤1e−4, correlation ≥0,99999 trên cùng support. Bất kỳ fail chặn retry; không chọn threshold sau kết quả. Structural tests của engine chạy trên Kaggle trước smoke. Không quality scoring hoặc tuning. Mac chỉ đóng gói/AST.

Retry: giữ các run lỗi và partial evidence; một manifest mới/attempt. Ma trận 62×64 và allocation gốc giữ nguyên. Reconcile ngân sách từ cap hiện hành cộng chi phí attempt lỗi và smoke; không bỏ cấu hình theo quality. Các output đã có phải tái dùng theo hash, không chạy trùng.
