# Sửa khởi tạo VAE FP16 — 16/11/2026 VN

Câu hỏi: vì sao T0 chạy APPROX sau FP32 được nhưng shard bắt đầu bằng FP16 lại lỗi? Log A-p02 dừng ở `copy.deepcopy(self.vae32)` trước item đầu; đây là lỗi mã, tính attempt 1, không phải lỗi nền tảng.

Nguồn thực sự mở: [PyTorch weight_norm](https://docs.pytorch.org/docs/2.15/generated/torch.nn.utils.weight_norm.html) mô tả hook tạo lại weight trước forward; [Tensor.__deepcopy__ implementation](https://raw.githubusercontent.com/pytorch/pytorch/main/torch/_tensor.py), dòng 121–130, từ chối nonleaf tensor và nhắc weight_norm; [Diffusers ModelMixin](https://huggingface.co/docs/diffusers/en/api/models/overview#diffusers.ModelMixin.from_pretrained) cho phép load từ thư mục local với `local_files_only=True`; [Oobleck API](https://huggingface.co/docs/diffusers/en/api/models/autoencoder_oobleck) xác định encoder/decoder. Mã dự án `core.py`, `t0_worker.py`, `a_inference_worker.py`: T0 warm FP32 trước APPROX; A có shard bắt đầu bằng FP16. Sự khác thứ tự là giải thích cần kiểm, chưa là kết quả parity.

Áp dụng: tạo VAE thứ hai từ đúng checkpoint local đã hash-verified, giữ nguyên FP32 rồi chuyển riêng bản mới sang half. Không đổi checkpoint, hook, architecture, precision factors, RNG seed hoặc EXACT. Không half→float bản FP32; không tháo weight_norm để né lỗi.

Pilot Kaggle 4 nguồn TRAIN chọn bằng metadata SHA, cap 900 s GPU session (0,25 quota-h tính vào Phase A). Mỗi GPU kiểm half-first, sau đó legacy FP32, legacy half sau warmup, và các precision FP32/VAE-half/AMP/both. Điều kiện: các state tensors FP32 không đổi; half weights đúng FP32 cast; mọi output finite; repaired-vs-legacy warmed max abs ≤1e−4, correlation ≥0,99999 trên cùng support. Bất kỳ fail chặn retry; không chọn threshold sau kết quả. Structural tests của engine chạy trên Kaggle trước smoke. Không quality scoring hoặc tuning. Mac chỉ đóng gói/AST.

Retry: giữ các run lỗi và partial evidence; một manifest mới/attempt. Ma trận 62×64 và allocation gốc giữ nguyên. Reconcile ngân sách từ cap hiện hành cộng chi phí attempt lỗi và smoke; không bỏ cấu hình theo quality. Các output đã có phải tái dùng theo hash, không chạy trùng.

### Kết quả 2026-11-15T18:16:08.093413+00:00
Kaggle smoke COMPLETE: 4 nguồn, 16/16 comparisons PASS; max abs 0 ở mọi hàng, correlation ≥0,9999999999999998; FP32 state giữ nguyên và half weights bằng FP32 cast. Worker 147,534150434 s; charge vẫn full cap 0,25 quota-h. Kiểm retry-budget 8/8 PASS trên Kaggle. Hash của 8 smoke files và 3 budget-test files đã kiểm; thêm 33 registry rows. Đã backup và hash-verify 9 package PREPARED trước thay core, giữ cấu hình/account/cap; p02-r2 mới chỉ được submit sau commit. Reservation gồm toàn bộ cap p02-r1 lẫn r2 là 29,20291862361111 quota-h. p03-r1 COMPLETE 128 outputs trên code cũ warm-first, không rerender.
# Đối chiếu v25j 16/11/2026
P01-r1 cùng lỗi deepcopy trước item đầu như p02-r1; đã đọc log, API xác nhận ERROR và remote inventory 17 files, 0 audio/partial records. Áp dụng đúng core đã qua16/16smoke, không đổi config/cohort/projection; tính lại toàn bộ cap p01 thêm1,983333333quota-h, tổng31,186251956944446≤32. Dispatcher chỉ tăng watch tối đa72h theo v25j, không đổi budget/session gate.
