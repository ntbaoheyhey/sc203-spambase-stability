# Clean CLAP đã có đủ bốn nguồn E2

C4 đã xác minh độc lập release clean CLAP của C3: bốn nguồn E2 cũ có đủ clean embeddings và bốn lần lặp anchor S. Đầu vào, source, private version 1 và result trên Kaggle khớp immutable pin `02b035a9cdb0ab8efd591b2548b571426b2616d2`. FAD chưa được tính.

| Nguồn | Anchor S | Sai lệch tuyệt đối lớn nhất, do Kaggle tính |
|---|---|---:|
| 1184762 | 1184762_deg1 | 9.07008311109e-08 |
| 1290444 | 1290444_deg1 | 1.08902613973e-07 |
| 1492585 | 1492585_deg1 | 1.46286044334e-07 |
| 1683638 | 1683638_deg1 | 1.21211694681e-07 |

Các anchor không khớp bit tuyệt đối. Đây là sai lệch đã báo từ worker, chưa có CI hoặc phép đo ảnh hưởng lên FAD; không tự coi sai lệch là không đáng kể về khoa học. C3 đã chạy tám model calls trên CPU, không PQ/GPU. Recipe là C1 CLAP, khác recipe MSR FAD-CLAP.

Result SHA256 `9c3e024fccb3f44c5c8195c7b343de4e768a8ad5c05700518c84e48e2f1a2712`; C4 kiểm nguồn tại commit gửi và scorer pin, từng clean/S file và PCM binding, support [0,1320960), metadata recipe cùng serialization hash của bốn hàng. Bản intake chỉ giữ hash, binding và sai lệch đã tính; không lưu vectors, không tính model, metric hoặc thống kê trên Mac.

Receipt: `outputs/lanes/c4/provenance/clean_clap_intake_v33.json`. Script: `scripts/lanes/c4/intake_v33_clean_clap.py`. Đây là cohort bốn nguồn E2, không cộng vào 28 nguồn BLEND/M1 mới. Reference main/vocal join trước đó giữ nguyên; lý do thiếu clean embedding trong bản lịch sử đã được bổ sung, nhưng trạng thái FAD pending vẫn đúng.
