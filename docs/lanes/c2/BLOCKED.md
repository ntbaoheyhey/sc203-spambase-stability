# Điều kiện để C2 chọn cấu hình

C2 đã chọn và đóng gói vòng thiết kế thứ hai sau C3-v34-074. Cả lưới 11 và 16 mức đã đủ trên 32 nguồn DEV_FIT và 28 nguồn FOCUS. Việc chọn checkpoint và w cho G1 còn phụ thuộc kết quả các ablation, điểm vocal và luật của C1. [Quyết định vòng hai](DECISIONS.md)

| Đầu vào mới | Hành động của C2 khi có đầu vào |
|---|---|
| Job vòng hai có kết quả hoặc checkpoint | Thu số bước và SHA trên Kaggle. Tiếp tục run chưa đủ bước, render run hoàn tất lên đúng 32 nguồn. |
| C3 giao điểm của H-C1 | Áp cùng phép ghép đã chạy trên đủ 17 nguồn vocal/119 biến thể ở E3. Hai lưới blend, hai đối chứng đầu vào, DFT0 và EQ vòng một đã có số ở mọi nguồn đủ điều kiện. [Kết quả blend](../../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv) · [Kết quả conditioning](../../../outputs/lanes/c2/v34_vocal_matched_controls/conditioning_full17.csv) |
| C3 giao đủ điểm H-C1 trên DEV_FIT32/FOCUS | Áp quy tắc vòng hai đã định trong DECISIONS và gửi cấu hình cho C1/C3. C2-141 đã khóa E3 vòng một ở w = 0,25. C1 sở hữu LOCKED và quyết định mở cổng. |

Ở w = 1, E3 đúng X hơn IAD-S trên hai metric fidelity khi cùng w. Ở w = 0,25, hiệu ghép PQ trên FOCUS là +0,03294 Mel-SSIM và +0,5610 dB. Có 7.586/10.000 lượt bootstrap có giao. Mọi mức w dương đều có lượt thiếu giao, nên kết luận cùng chất lượng vẫn có điều kiện. [Bảng đối chứng C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Lý do ưu tiên w = 0,25](DECISIONS.md)
