# Trạng thái các phép so sau khi khóa cấu hình

## Phụ thuộc của lượt chạy EXT và SonicMaster VAL

C2-237 đã giao đủ 160/160 hàng EXT trên 40 bài. C1-207/208 đã giao hai batch H-C1 held-out cuối và C2-248 đã đối soát cả bốn manifest trên Kaggle. C3 có đủ 1.562 hàng đủ điều kiện để chấm kín. [Bàn giao EXT](learn/ext_frozen_render.md)

C1-214 đã xác nhận cả ba phương án qua ngưỡng chất lượng. C1-190 còn thiếu thời gian PR5 trên 168 biến thể của 24 bài với hai T4 cùng nhìn thấy qua CUDA. Ở r6, con của gate nhận CUDA_VISIBLE_DEVICES=0 và dừng trước khi nạp mô hình. Trong cùng tiến trình cha, hai tệp ghi null và 0 ở hai phép đọc riêng. Đồng hồ lịch từ đầu allocation tới khi spawn trả về dài hơn thời gian đơn điệu của cả gate. Chuỗi này chưa xác định được nơi đặt biến. [Fixture cục bộ](../../../tests/lanes/c2/test_pr5_boundary_snapshot_v35.py) đã kiểm một phép đọc có mã và SHA dùng chung, với cặp đồng hồ ở mỗi biên. R6 ghi hai lần đọc riêng. Worker [r7 v1](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r7/manifest.json) đã được Kaggle nhận với một mẫu dùng chung. Lúc 08:51:34 UTC danh mục của r7 còn trống. Lượt phục hồi timing cần SHA của một manifest PR5 đạt chuẩn, gắn vào từng lượt đóng góp. [Kết quả r6 và SHA của bảy tệp](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r6/manifest.json)

C2-147 đã khóa prompt-vocal tại w=0,50 trên FOCUS. C3-v35-029 đã giao hai lưới ablation cho PQ, Mel-SSIM, Multi-Mel-SNR và LSD, cùng endpoint giọng của cấu hình đầy đủ. C1-143 giữ G1 đóng tại năm cỡ mẫu đã xét. [Đối chứng bản phối và endpoint giọng](METHOD_DRAFT_v33.md#đóng-góp-của-stem-đầu-vào-và-nhãn-lỗi-trên-focus)

| Đầu vào | Phép so tiếp theo |
|---|---|
| Đã hoàn tất với C3-v35-038 | C2 đã ghép riêng từng ablation và cả hai đồng thời trên 17 nguồn/119 biến thể. C3 đã xác nhận 15/15 hiệu cùng các CI95 và số lượt của C2-166/167. C3 cũng đã xác nhận ba tỷ lệ bài đạt cả năm chỉ số ở cùng PQ theo C2-171. [Kết quả ghép theo nguồn](METHOD_DRAFT_v33.md#đóng-góp-của-stem-và-nhãn-lỗi-vào-phục-hồi-giọng) |
| Đã hoàn tất với C3-v35-047 | Sáu hiệu FAD-CLAP cùng w=0,50 đều đủ bài, biến thể và có CI95 ghép. C3 kiểm độc lập cả sáu hàng trên Kaggle. [Kết quả trên ba panel](METHOD_DRAFT_v33.md#fad-clap-của-hai-đối-chứng-ở-cùng-cường-độ) |
| Đã hoàn tất với C1-160 | C3 xác nhận 2/2 hiệu chỉnh ViSQOL của C2-185 trên FOCUS, gồm CI95 ghép theo bài, nghiệm w và số lượt có giao. [Kết quả khi chuyển từ cùng w tới cùng PQ](METHOD_DRAFT_v33.md#visqol-của-bản-đầy-đủ-so-với-hai-đối-chứng-vòng-hai) |

C3 đã giao C1-159/C2-181 tại 357529f1cc. ViSQOL có đủ năm mức w cho mỗi hệ trên cả ba panel. Tất cả sáu hiệu tại PQ khớp đều được C3 kiểm độc lập từ điểm gốc. [ViSQOL ở cùng w và cùng PQ](METHOD_DRAFT_v33.md#visqol-của-bản-đầy-đủ-so-với-hai-đối-chứng-vòng-hai)

Ở w = 1, E3 đúng X hơn IAD-S trên hai metric fidelity khi cùng w. Ở w = 0,25, hiệu ghép PQ trên FOCUS là +0,03294 Mel-SSIM và +0,5610 dB. Có 7.586/10.000 lượt bootstrap có giao. Mọi mức w dương đều có lượt thiếu giao, nên kết luận cùng chất lượng vẫn có điều kiện. [Bảng đối chứng C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Lý do ưu tiên w = 0,25](DECISIONS.md)
