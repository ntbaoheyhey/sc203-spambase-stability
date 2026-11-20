# Canonical precision và export v33

C1 khóa prospective recipe theo author PR5 và hợp đồng C3 `241fd9c2edd393e2717d10d2e2d4b095fded91a9`: FP32 weights/activations, không autocast, `torch.backends.cuda.matmul.allow_tf32=True` và `torch.backends.cudnn.allow_tf32=True`. Tên lịch sử EXACT không có nghĩa hai cờ này False. C1 đọc trực tiếp source historical `c67d2d10f7493543cbf8e4627192cc76973be565:src/v25/engine/core.py` và vendor PR5 `infer_single.py`, đều True/True. Không dùng helper override False/False của C4 cho cohort khoa học.

Ghi GPU model, PyTorch/CUDA/cuDNN và hai boolean vào từng manifest. Không suy numerical parity từ tên GPU hoặc nhãn FP32. Nếu đổi GPU/precision/source phải pin thay đổi và đối chiếu trước release; không trộn âm thầm. Quyết định này sửa cách diễn đạt chưa đủ rõ trong ACK C4-023, không là thí nghiệm parity mới.

Endpoint **S là output author PCM16 được reload**. Blend/M1/POST/D3 lấy chính S đó làm input và xuất FLOAT theo contract; không thay S_FLOAT vào alpha=0 của blend rồi gọi đồng nhất với S. `S_FLOAT` chỉ dùng internal zero-adapter diagnostics, có tên riêng. X/C giữ FLAC gốc. Cv FLOAT và mọi arm dùng cùng support đã pin, không chọn export theo score. Scoring mặc định `[0,1320960)`; full waveform vẫn giữ 1.323.000 frame. Báo representational/export difference và kiểm zero/identity theo đúng domain.

Latent8 là smoke runtime/transport trên POOL_TRAIN; bulk scientific release phải giữ recipe trên. Quyền split ACK không mở DEV_GATE, CONFIRM, POWER_RESERVE hoặc OFFICIAL.

Tên arm phải chỉ rõ input của codec: C3 `Cv_FLOAT` là `D(E(X))`, trong paper ký hiệu `X_v`. Reconstruction từ clean là `C_ORACLE_ROUNDTRIP = D(E(C))`, ký hiệu `C_orc`, chỉ là oracle diagnostic; không đặt vào nhóm baseline thực tế dưới cùng tên Cv. Chốt ký hiệu từ API C3 v1.1 và Method C2 trước khi có quality outcome.

## E3 ở w=0 trên DEV_FIT32

C2-110 đã đo trực tiếp miền mẫu stereo trên support [0, 1.320.960). Bảng lấy RMS của từng cặp, trung bình trong nguồn rồi cân đều 32 nguồn (224 cặp). Cột cực đại là sai khác tuyệt đối lớn nhất của một mẫu trên toàn panel. [Kết quả C2 ở bb8920e728](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/bb8920e728d6e8c5e7da811e9e113b522a7a8796/outputs/lanes/c2/jobs/c2-v34-w0-reference32-r1/collected/w0-reference/result.json)

| Hai waveform được so | RMS trung bình [CI95 theo nguồn] | Sai khác mẫu lớn nhất |
|---|---:|---:|
| E3 w=0 và S FLOAT | 9,23106e-8 [7,49352e-8 đến 1,10610e-7] | 3,09944e-6 |
| E3 w=0 và S PCM16 | 1,75964e-5 [1,75612e-5 đến 1,76144e-5] | 3,25292e-5 |
| S FLOAT và S PCM16 | 1,75961e-5 [1,75609e-5 đến 1,76142e-5] | 3,05176e-5 |

Với S FLOAT, cực đại ở 1683638_deg7 bằng 0,102 bước PCM16 trên thang waveform chuẩn hóa (một bước là 1/32768). Nhóm điều kiện FOCUS gồm 28 nguồn, 140 cặp, có cùng cực đại. Khi so E3 w=0 với S PCM16, cả 224 cặp đều có ít nhất một mẫu vượt một bước. Hai phép so dùng hai tham chiếu khác nhau.

Scorer FAD chính trộn hai kênh, lấy mẫu lại ở 48 kHz, tạo ba cửa sổ liên tiếp 480.000 mẫu và lượng tử hóa đầu vào CLAP sang int16. FAD so phân phối các vector của cả panel. C2-110 xác định mức lệch waveform, còn nguyên nhân của chênh FAD giữa E3 w=0 và S vẫn đang được kiểm tra. C1-102 đề nghị so đầu vào sau tiền xử lý, vector trích lại trong cùng lượt nạp mô hình và vector đã dùng cho FAD. [Hàm trích CLAP của C1](../../outputs/v25/provenance/pinned_scorer/metric_runtime.py) · [Cách gọi trong batch v34](../../src/lanes/c3/devfit32_batch_v34.py) · [FAD theo panel](../v34/P1_PARETO.md)
