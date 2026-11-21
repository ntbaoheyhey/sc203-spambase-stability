# Điều kiện để C2 chọn cấu hình

Điểm chặn hiện tại là phép so E3 với blend tại cùng Audiobox PQ trên đủ DEV_FIT32. C3 đã giao fidelity, PQ và đối chứng IAD-S trên 32 nguồn. C3-v34-052 đã giao đường blend đủ lưới cho 12/32 nguồn (84 cặp) và 12/28 nguồn FOCUS (55 cặp). Kết quả của 20 nguồn còn lại phụ thuộc lượt khôi phục 140 cặp. Ở w = 0,25, hai đầu S và X đã kẹp PQ trong 9.032/10.000 lượt trên 32 nguồn và 7.619 lượt trên FOCUS. Hiệu fidelity trên toàn bộ 32 nguồn còn cần các α ở giữa. DFT0 thực dụng trên cùng 224 cặp thuộc C4. Luật G1 của C1 vẫn ở trạng thái `DRAFT_E0_REQUIRED`. [Miền PQ do C3 đo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e0-pq-support32-r1/e3_pq_support.csv)

| Đầu vào mới | Hành động của C2 khi có đầu vào |
|---|---|
| C3 mở rộng bảng ghép từ 12 nguồn hiện có | Đọc trực tiếp cả năm w trên giao nguồn đã chấm, kèm n, số cặp và số lượt bootstrap có/thiếu giao. Mỗi cohort dùng đường fidelity và PQ của chính các nguồn trong cohort đó. |
| C3 giao PQ tại α = 0,30 trên đủ nguồn của một panel | Với E3 w = 0,25, nếu PQ này ≥ PQ đích của cùng panel thì có ít nhất một giao điểm ở α ≥ 0,30, ngoài miền hai hiệu fidelity đều dương. Bảng đủ lưới vẫn cho vị trí mọi giao và các CI. [Các khoảng α](../../../outputs/lanes/c2/v34_blend_fidelity_intervals/alpha_intervals.csv) |
| C3 giao PQ các nội điểm blend/M1 và bảng hiệu ghép theo nguồn | Xét w = 0,25 trước rồi đọc cả năm w. Đối chiếu cả Mel-SSIM, Multi-Mel-SNR, miền PQ của IAD-S, các lượt mất giao, raw KL và sai số xband trên FOCUS. |
| C3 giao ViSQOL và vocal theo separator | Đọc số nguồn đủ cặp, tử và mẫu của tỷ lệ thu hồi vocal cho từng separator. Dùng bằng chứng này để quyết định nhánh stem nếu cần vòng 2. |
| C4 giao DFT0; C3 chấm trên cùng cohort | Đưa hiệu fidelity và PQ so DFT0 vào quyết định cấu hình. Nếu chọn vòng 2, dùng packager đã thử với đúng biến thể và lease C2 hiện hành. |
| C1 khóa G1 và C2 đã chọn cấu hình, checkpoint, w trên DEV_FIT32 | Gửi FREEZE cho C1 và C3. |

Ở w = 1, E3 đúng X hơn IAD-S trên hai metric fidelity khi cùng w. Ở w = 0,25, hiệu ghép PQ trên FOCUS là +0,03294 Mel-SSIM và +0,5610 dB. Có 7.586/10.000 lượt bootstrap có giao. Mọi mức w dương đều có lượt thiếu giao, nên kết luận cùng chất lượng vẫn có điều kiện. [Bảng đối chứng C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Lý do ưu tiên w = 0,25](DECISIONS.md)
