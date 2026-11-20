# DFT0 render giữ checkpoint và geometry đã pin

E2 phải được ghi là DFT0_ORACLE vì latent lấy từ clean; không trình bày nó như baseline phục hồi thực E3. Đọc nguồn ngày20/11/2026, trước C4 DEV_FIT render.

- [PyTorch inference mode](https://docs.pytorch.org/docs/2.15/generated/torch.autograd.grad_mode.inference_mode.html) giảm bookkeeping autograd nhưng không tự gọi eval. Áp dụng cả eval và inference_mode, không optimizer hay cập nhật state khi render.
- [PyTorch Module.eval](https://docs.pytorch.org/docs/2.15/generated/torch.nn.Module.html#torch.nn.Module.eval) chuyển các module có hành vi train/eval sang evaluation. Runtime vẫn pin theo Kaggle/C2; không nâng torch lên phiên bản tài liệu.
- [SonicMaster PR5 geometry](https://github.com/AMAAI-Lab/SonicMaster/blob/cdf43061f2474e54ec91bd0b4903eb3e5d15a229/fullsong_chunking.py) dùng645 latent frames, carry215, padding chunk cuối rồi crossfade/trim. Giữ helper SHA203076095061775920f80de43e3bcc34ef8637f71fb28db54277f00a8de35fcb; clamp mỗi decoded chunk trước crossfade như C2 đã kiểm.
- Implementation C2 tại dae668e5c6314fb41081e9305cefb302917c974b, render.py và load_render_checkpoint; proof NCT tại64b52d928084b892e15b1712248c77f76a496af5 kiểm12 synthetic controls và8 TRAIN sources, được C2-059 xác nhận. Model/checkpoint/losses giữ nguyên bytes trainingc2e18eb14b; data/train mới chỉ được dùng như dependencies renderer, không thay job training đã đóng gói.

Áp dụng: chỉ checkpoint C4 full E2 COMPLETE400steps/64sources, hash ngay trên Kaggle trước load; không render smoke như full E2. DFT0 chỉstrengths=[1], X=None, dùng28pairs/four sources C3 đã phát hành trước outcome. Full1323000frames FLOAT, C3 cùng support[0,1320960), không gain/lag fit. File/PCM hash và clipping diagnostics được giữ. C3 chấm APIv1.1, không metric trên Mac. Synthetic proof không chứng minh quality hoặc real-audio render; kết quả thật được báo riêng sau chạy.
