Trên 17 nguồn có giọng và 119 cặp của DEV_FIT32, prompt-vocal w=0,50 phục hồi thêm 9,80 đến 12,19 điểm phần trăm lỗi giọng so với blend ở cùng PQ bản phối. Cả ba khoảng tin cậy cho phần phục hồi thêm đều nằm trên 0. [Phép so ghép theo bộ tách](frozen_vocal_paired.csv)

| Bộ tách | Phần lỗi vượt sàn của S được ứng viên lấy lại, % [CI95] | Phục hồi thêm so với blend, điểm phần trăm [CI95 có điều kiện] |
|---|---:|---:|
| HTDemucs | 19,51 [13,94 đến 27,11] | +11,67 [+8,79 đến +16,25] |
| SCNet-small | 19,09 [13,95 đến 25,20] | +9,80 [+6,62 đến +13,58] |
| Mel-Band RoFormer | 21,93 [15,85 đến 29,69] | +12,19 [+9,82 đến +15,44] |

PQ đích của bản phối là 7,16587. Mỗi lượt nguồn xét mọi nghiệm trên lưới 16 mức và chọn khoảng cách stem nhỏ nhất của blend riêng cho từng bộ tách. Mẫu số chuẩn hóa là khoảng cách của S đến stem sạch sau khi trừ sàn của chính bộ tách. CI95 của ứng viên dùng đủ 10.000 lượt nguồn. CI95 của phần phục hồi thêm dùng 9.950 lượt có giao. Cả ba stem ứng viên đều gần stem sạch hơn trong cả 9.950 lượt đó. [Đối chứng blend](../sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv)

Trong 10.000 lượt, có **8.880** lượt cùng đạt cả tiêu chí bản phối và giọng, 0 lượt chỉ đạt bản phối, 1.070 lượt chỉ đạt giọng và 50 lượt không đạt cả hai. Tiêu chí bản phối đòi cả Mel-SSIM và Multi-Mel-SNR cùng vượt blend khớp PQ và DFT0. K4 khớp từng lượt và cả ba hiệu phục hồi từ khoảng cách gốc. Đây là endpoint giọng dựa trên bộ tách ở dữ liệu SonicMaster đã thấy khi huấn luyện. [Phân hoạch 10.000 lượt](frozen_mix_vocal_joint.csv) · [51 hàng theo nguồn và bộ tách](frozen_vocal_sources.csv) · [Khoảng cách từng biến thể](../sc203-c3-v34-vocal-hc1-prompt32-r1/distances.jsonl)
