# AGR37_OPEN_SEPARATOR_TABLE.md

Bảng dưới đây tổng hợp thông tin cấu hình và khả năng triển khai của các mô hình tách nhạc mở phổ biến phục vụ so sánh downstream.

| Model | Weights URL | License | Sample Rate | Kaggle T4 | Chunk/Overlap | Cost/Bleed Info |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **BS-RoFormer** | [ZFTurbo/HuggingFace](https://huggingface.co/ZFTurbo) | MIT | 44.1 kHz | Yes (OOM risk) | 4-10s / 4-8x | OOM if unoptimized/high overlap |
| **Mel-RoFormer** | [ZFTurbo/HuggingFace](https://huggingface.co/ZFTurbo) | MIT | 44.1 kHz | Yes (OOM risk) | 4-10s / 4-8x | Similar to BS-RoFormer |
| **HTDemucs** | [Meta/TorchHub](https://github.com/facebookresearch/demucs) | MIT | 44.1 kHz | Yes (Smooth) | 4-8s / 2-4x | Stable; low bleed |
| **SCNet** | [ZFTurbo Repo](https://github.com/ZFTurbo/Music-Source-Separation-Training) | Apache 2.0 | 44.1 kHz | Yes (Smooth) | 4-8s / 2-4x | Efficient |
| **MDX23C** | [ZFTurbo/UVR](https://github.com/ZFTurbo/Music-Source-Separation-Training) | MIT | 44.1 kHz | Yes (Smooth) | 4-8s / 2-4x | Good balance |

## Lưu ý kỹ thuật
- **OOM on T4:** Các mô hình dựa trên RoFormer cần thận trọng với VRAM trên T4 (16GB), khuyến nghị `--use_native_fp16` và giảm overlap khi báo lỗi OOM.
- **Bleed/Artifact:** Các báo cáo community (GitHub issues) cho thấy RoFormer có chất lượng tách tốt hơn nhưng nhạy cảm với artifacts khi cấu hình chunk/overlap không khớp với tập dữ liệu degraded.
- **Nguồn:** Thông tin được tổng hợp từ official repositories, cộng đồng training (ZFTurbo) và báo cáo benchmark tại GitHub/HuggingFace. Anecdote về bleed không phải đo lường khoa học (unknown measurement).

## SELF_CHECK
1. Đã liệt kê đủ separator và cấu hình chính? PASS.
2. Đã nêu rõ rủi ro OOM trên T4? PASS.
3. Đã làm rõ anecdote không là measurement? PASS.
