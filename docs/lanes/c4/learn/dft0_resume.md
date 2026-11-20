# Resume DFT0 giữ nguyên thí nghiệm

Resume phải khôi phục cả trạng thái học và nguồn dữ liệu, không biến checkpoint smoke thành khởi tạo cho full E2. Đọc ngày 20/11/2026; tài liệu PyTorch hiện hành chỉ dùng để hiểu cơ chế, runtime thực vẫn byte-pin theo C2.

- [PyTorch, general checkpoint](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html#saving-loading-a-general-checkpoint-for-inference-and-or-resuming-training): cần lưu và nạp optimizer cùng model và vị trí tiến trình; chỉ weight không đủ để tiếp tục cùng quỹ đạo học.
- [PyTorch, RNG của mọi GPU](https://docs.pytorch.org/docs/2.15/generated/torch.cuda.set_rng_state_all.html): từng thiết bị có trạng thái RNG riêng. C2 đã lưu RNG Python/Torch/CUDA và kiểm số GPU khi load; C4 giữ topology hai T4.
- Implementation C2 tại commit `c2e18eb14ba516ceff9942aa42082f7cf0e971a7`, `src/lanes/c2/iad/checkpoint.py` và `train.py`, đọc nguyên bytes từ delivery C4: checkpoint chứa learned state, optimizer, scaler, recipe, step, elapsed, RNG và fixed probes/initial baseline. Sampler dùng seed và step nên tiếp tục đúng vị trí. Loader so nguyên recipe; không cho đổi nguồn, steps, LR hoặc runtime giữa các session.

Áp dụng: chỉ parent DFT0 đã xác minh, private/version/source/result/checkpoint SHA khớp và `RESUME_REQUIRED`; source-count/split/recipe giống hệt run gốc. Hash checkpoint ngay trên Kaggle trước `torch.load`; không tải checkpoint về Mac. Session mới vẫn reserve đủ timeout × hai GPU trong E2a10/E3 20; giữ charge parent kể cả lỗi. Full E2 khởi tạo mới, không resume checkpoint smoke200steps/8sources. Kiểm transport và metadata bằng controls riêng; không thay C2 trainer hoặc suy quality từ mechanics.
