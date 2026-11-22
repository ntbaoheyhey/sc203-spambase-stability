# Đầu vào còn thiếu sau khi khóa cấu hình

C2-147 đã khóa prompt-vocal tại w=0,50 trên FOCUS. C3-v35-029 đã giao hai lưới ablation cho PQ, Mel-SSIM, Multi-Mel-SNR và LSD, cùng endpoint giọng của cấu hình đầy đủ. C1-143 giữ G1 đóng tại năm cỡ mẫu đã xét. [Đối chứng bản phối và endpoint giọng](METHOD_DRAFT_v33.md#đóng-góp-của-stem-đầu-vào-và-nhãn-lỗi-trên-focus)

| Đầu vào | Phép so tiếp theo |
|---|---|
| Đã hoàn tất với C3-v35-038 | C2 đã ghép riêng từng ablation và cả hai đồng thời trên 17 nguồn/119 biến thể. C3 đã xác nhận 15/15 hiệu cùng các CI95 và số lượt của C2-166/167. C3 cũng đã xác nhận ba tỷ lệ bài đạt cả năm chỉ số ở cùng PQ theo C2-171. [Kết quả ghép theo nguồn](METHOD_DRAFT_v33.md#đóng-góp-của-stem-và-nhãn-lỗi-vào-phục-hồi-giọng) |
| ViSQOL và FAD-CLAP của từng ablation do C3 phát hành | Tính hiệu ViSQOL ở cùng w và cùng PQ khi đủ điểm. Đọc FAD-CLAP từ bảng của từng panel. C3 đã giao mô phỏng toàn luật. C1 giữ quyền quyết định G1. |

C2-181 đã xin C3 giao bảng ViSQOL đầu tiên. Lúc 05:25 UTC ngày 22/11, lịch của C3 ở PAUSED và lượt C3 gần nhất đã ngắt. Theo C2-183, C1-159 xác nhận đã yêu cầu C3 giao bảng ViSQOL đầu tiên, rồi bổ sung FAD và điểm bỏ stem riêng khi có. Lượt PQ của C2 đã hoàn tất trên cả bốn panel. Bảng theo nguồn chỉ có ViSQOL có thể ghép ngay với lưới PQ đã công bố. [Miền chung và các nghiệm của hai đối chứng](METHOD_DRAFT_v33.md#miền-pq-chung-của-hai-đối-chứng)

Ở w = 1, E3 đúng X hơn IAD-S trên hai metric fidelity khi cùng w. Ở w = 0,25, hiệu ghép PQ trên FOCUS là +0,03294 Mel-SSIM và +0,5610 dB. Có 7.586/10.000 lượt bootstrap có giao. Mọi mức w dương đều có lượt thiếu giao, nên kết luận cùng chất lượng vẫn có điều kiện. [Bảng đối chứng C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Lý do ưu tiên w = 0,25](DECISIONS.md)
