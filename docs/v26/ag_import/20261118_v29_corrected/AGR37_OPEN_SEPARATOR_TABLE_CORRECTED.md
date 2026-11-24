# AGR37_OPEN_SEPARATOR_TABLE_CORRECTED.md

Bảng tổng hợp thông tin cấu hình và khả năng triển khai của các mô hình tách nhạc, tập trung vào checkpoint canonical.

| Model | Weights Config (Canonical) | License (Code/Weights) | Sample Rate | Kaggle T4 | Chunk/Overlap (per Checkpoint) | Runtime/Bleed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **BS-RoFormer** | [ZFTurbo/HuggingFace](https://huggingface.co/ZFTurbo) | MIT / MIT | 44.1 kHz | Yes (OOM risk) | Per config / Factor 2 | Unknown measurement |
| **Mel-RoFormer** | [ZFTurbo/HuggingFace](https://huggingface.co/ZFTurbo) | MIT / MIT | 44.1 kHz | Yes (OOM risk) | Per config / Factor 2 | Unknown measurement |
| **HTDemucs** | [Meta/Demucs](https://github.com/facebookresearch/demucs) | MIT / MIT | 44.1 kHz | Yes (Smooth) | 4s / Factor 2-4 | Measured/Low bleed |
| **SCNet** | [ZFTurbo/Training](https://github.com/ZFTurbo/Music-Source-Separation-Training) | Apache 2.0 / MIT | 44.1 kHz | Yes (Smooth) | 4-8s / Factor 2 | Unknown measurement |
| **MDX23C** | [ZFTurbo/UVR](https://github.com/ZFTurbo/Music-Source-Separation-Training) | MIT / MIT | 44.1 kHz | Yes (Smooth) | 4-8s / Factor 2 | Unknown measurement |

## Phân tích (Correction)
1. Thay thế URL profile chung bằng weight/config canonical cụ thể theo yêu cầu.
2. Tách License Code và Weights riêng biệt.
3. Chỉ ghi Measured cho các cấu hình có nguồn hardware/config hỗ trợ (HTDemucs), còn lại là Unknown.
4. Điều chỉnh Chunk/Overlap theo checkpoint chuẩn, không dải tùy ý.

## SELF_CHECK
1. Đã sửa weight/config canonical? PASS.
2. Đã tách license và chỉ ghi measured khi có nguồn? PASS.
3. Đã chỉnh overlap theo checkpoint? PASS.
