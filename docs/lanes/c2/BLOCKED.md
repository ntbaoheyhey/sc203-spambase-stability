# Điều kiện để C2 chọn cấu hình

C2 đã chọn và đóng gói vòng thiết kế thứ hai sau C3-v34-074. Lưới 11 mức đã đủ trên 32 nguồn DEV_FIT và 28 nguồn FOCUS. Việc chọn checkpoint và w cho G1 còn phụ thuộc kết quả các ablation, lưới 16, điểm vocal và luật của C1. [Quyết định vòng hai](DECISIONS.md)

| Đầu vào mới | Hành động của C2 khi có đầu vào |
|---|---|
| Job vòng hai có kết quả hoặc checkpoint | Thu số bước và SHA trên Kaggle. Tiếp tục run chưa đủ bước, render run hoàn tất lên đúng 32 nguồn. |
| C3 giao các điểm bổ sung trên lưới 16 nút của C4 | Theo C1-113, dùng tọa độ `blend_alpha` của C4 với các bảng C3 cho cùng nguồn. Báo mọi nghiệm, CI theo nguồn và số lượt thiếu giao. Mốc α của lưới 11 nút được ghi riêng. [Lưới khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/314f0566aab60d1fef38d19a3b8d8a14ba8e7362/docs/lanes/c4/BASELINE_FREEZE_v34.md) |
| C3 mở rộng vocal thực dụng từ năm nguồn hiện có | Ghép trên cùng nguồn, cùng bảy biến thể, cùng clean và recipe. Báo thay đổi R, tử, mẫu và thay đổi PQ trong cùng lượt bootstrap. [Kết quả ghép trên năm nguồn](../../../outputs/lanes/c2/v34_vocal_operating_points.csv) |
| C3 bổ sung khoảng cách của các đối chứng vocal hoặc PQ | Chạy lại phép ghép stem trên mọi nguồn đủ bảy biến thể cho hai bộ đối chứng. Lần hiện tại có 4/17 nguồn đủ IAD-S và shuffle, 2/17 đủ lưới blend 11 nút và IAD-S. Với EQ dùng các row_id dark/xband riêng, hiện có 3/6 và 0/3 nguồn. [Ghép PQ](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning.csv) · [Điểm stem EQ](../../../outputs/lanes/c2/v34_focus_deepafx/vocal_distance.csv) |
| C1 khóa G1 và C2 đã chọn cấu hình, checkpoint, w trên DEV_FIT32 | Gửi FREEZE cho C1 và C3. |

Ở w = 1, E3 đúng X hơn IAD-S trên hai metric fidelity khi cùng w. Ở w = 0,25, hiệu ghép PQ trên FOCUS là +0,03294 Mel-SSIM và +0,5610 dB. Có 7.586/10.000 lượt bootstrap có giao. Mọi mức w dương đều có lượt thiếu giao, nên kết luận cùng chất lượng vẫn có điều kiện. [Bảng đối chứng C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Lý do ưu tiên w = 0,25](DECISIONS.md)
