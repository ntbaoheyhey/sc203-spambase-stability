# Canonical precision và export v33

C1 khóa prospective recipe theo author PR5 và hợp đồng C3 `241fd9c2edd393e2717d10d2e2d4b095fded91a9`: FP32 weights/activations, không autocast, `torch.backends.cuda.matmul.allow_tf32=True` và `torch.backends.cudnn.allow_tf32=True`. Tên lịch sử EXACT không có nghĩa hai cờ này False. C1 đọc trực tiếp source historical `c67d2d10f7493543cbf8e4627192cc76973be565:src/v25/engine/core.py` và vendor PR5 `infer_single.py`, đều True/True. Không dùng helper override False/False của C4 cho cohort khoa học.

Ghi GPU model, PyTorch/CUDA/cuDNN và hai boolean vào từng manifest. Không suy numerical parity từ tên GPU hoặc nhãn FP32. Nếu đổi GPU/precision/source phải pin thay đổi và đối chiếu trước release; không trộn âm thầm. Quyết định này sửa cách diễn đạt chưa đủ rõ trong ACK C4-023, không là thí nghiệm parity mới.

Endpoint **S là output author PCM16 được reload**. Blend/M1/POST/D3 lấy chính S đó làm input và xuất FLOAT theo contract; không thay S_FLOAT vào alpha=0 của blend rồi gọi đồng nhất với S. `S_FLOAT` chỉ dùng internal zero-adapter diagnostics, có tên riêng. X/C giữ FLAC gốc. Cv FLOAT và mọi arm dùng cùng support đã pin, không chọn export theo score. Scoring mặc định `[0,1320960)`; full waveform vẫn giữ 1.323.000 frame. Báo representational/export difference và kiểm zero/identity theo đúng domain.

Latent8 là smoke runtime/transport trên POOL_TRAIN; bulk scientific release phải giữ recipe trên. Quyền split ACK không mở DEV_GATE, CONFIRM, POWER_RESERVE hoặc OFFICIAL.

Tên arm phải chỉ rõ input của codec: C3 `Cv_FLOAT` là `D(E(X))`, trong paper ký hiệu `X_v`. Reconstruction từ clean là `C_ORACLE_ROUNDTRIP = D(E(C))`, ký hiệu `C_orc`, chỉ là oracle diagnostic; không đặt vào nhóm baseline thực tế dưới cùng tên Cv. Chốt ký hiệu từ API C3 v1.1 và Method C2 trước khi có quality outcome.
