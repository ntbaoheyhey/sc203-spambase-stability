# Metric trên panel 192 — kết quả đã kiểm

Đã thu aggregate r2 ngày 16/11/2026 17:18 VN. 192 nguồn TEST dùng mô tả; không fit ngưỡng, chọn cấu hình hoặc phương pháp. 16 repeats bị loại khỏi thống kê; 80 arm repeats và 2.960 giá trị so sánh đều giống hệt.

| Metric | Đầu vào | VAE-only | Clean qua VAE | SonicMaster |
|---|---|---|---|---|
| FAD ↓ | 0,171 [0,163; 0,231] | 0,393 [0,395; 0,451] | 0,295 [0,293; 0,332] | 0,305 [0,304; 0,344] |
| KL × 1.000 ↓ | 3,233 [2,529; 3,994] | 3,382 [2,728; 4,084] | 0,327 [0,303; 0,354] | 0,716 [0,628; 0,813] |
| Mel-SSIM ↑ | 0,838 [0,814; 0,861] | 0,586 [0,571; 0,600] | 0,660 [0,651; 0,669] | 0,630 [0,621; 0,640] |
| PQ ↑ | 7,252 [7,096; 7,400] | 7,150 [6,991; 7,305] | 7,858 [7,798; 7,915] | 7,807 [7,738; 7,874] |
| ViSQOL ↑ | 4,079 [3,984; 4,170] | 3,623 [3,542; 3,700] | 4,042 [4,013; 4,069] | 3,909 [3,870; 3,947] |

| SonicMaster trừ VAE-only | Chênh lệch [CI95] |
|---|---|
| FAD ↓ | -0,088 [-0,122; -0,078] |
| KL × 1.000 ↓ | -2,667 [-3,335; -2,040] |
| Mel-SSIM ↑ | 0,045 [0,035; 0,055] |
| PQ ↑ | 0,657 [0,538; 0,783] |
| ViSQOL ↑ | 0,286 [0,229; 0,348] |

Các CI đã được tính trên Kaggle: bootstrap theo cặp nguồn, 10.000 lần scalar và 2.000 lần FAD; CI95 mô tả chưa hiệu chỉnh đa so sánh. Không gọi đây là method WIN.
FAD dùng trực tiếp pinned reference; bản tăng tốc vẫn lệch vượt 1e-6 và không được dùng. Không nới parity. FAD có sai lệch ở cỡ mẫu hữu hạn; bootstrap không khử bias, nên khoảng percentile có thể không chứa point estimate.
Bảng theo nhóm suy giảm đầu vào và vocal/no-vocal có trong whole_summary.json; đây không phải nhóm lỗi đầu ra đã xác nhận. Chưa có prevalence/attribution khi chưa có cặp detector đủ chuẩn.

Bằng chứng: [outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/result.json](../../outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/result.json), [outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/whole_summary.json](../../outputs/v25/jobs/w3-aggregate-full-r2/collected/w3-aggregate/whole_summary.json). SHA trong manifest và RUN_REGISTRY.
