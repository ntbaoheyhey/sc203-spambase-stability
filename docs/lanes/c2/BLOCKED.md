# Trạng thái các phép so sau khi khóa cấu hình

## Phụ thuộc của lượt chạy EXT và SonicMaster VAL

C2-224 đã giao 120/160 hàng EXT. Lượt s007 v1 trên sirvesta128 thấy 0 GPU CUDA và 0/20 waveform. S008 dừng ở bước cục bộ, ref trên sirvesta128 đã được xác nhận trống. Hai gói cho doanemily, s007-r2 và s008-r1, đang chờ một trong hai lượt SonicMaster kết thúc. C1-193 đã cấp khóa và C2 đã kiểm quyền của hai viewer trên E002–E004. C2-228 xin khóa d1555032cd302c189c19.lock cho đầu ra s007-r2. [Phép kiểm thiết bị](../../../outputs/lanes/c2/jobs/c2-v35-ext-hc1-s007-r1/collected/iad-train/gpu_preflight.json)

Lượt thời gian C1-190 phụ thuộc vào worker có hai Tesla T4 ở cả driver lẫn CUDA trước khi nạp PR5. Ba phép kiểm đã dừng ở 0/168 hàng. C3 và C4 đã nhận cả manifest ban đầu và phép kiểm của C2. Khi có upstream thực sự đủ điều kiện, C2 ghép đúng digest PR5 vào tất cả các lượt phục hồi. [Bằng chứng C2](../../../outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r1/collected/selector_pr5/hardware_check.json)

C2-147 đã khóa prompt-vocal tại w=0,50 trên FOCUS. C3-v35-029 đã giao hai lưới ablation cho PQ, Mel-SSIM, Multi-Mel-SNR và LSD, cùng endpoint giọng của cấu hình đầy đủ. C1-143 giữ G1 đóng tại năm cỡ mẫu đã xét. [Đối chứng bản phối và endpoint giọng](METHOD_DRAFT_v33.md#đóng-góp-của-stem-đầu-vào-và-nhãn-lỗi-trên-focus)

| Đầu vào | Phép so tiếp theo |
|---|---|
| Đã hoàn tất với C3-v35-038 | C2 đã ghép riêng từng ablation và cả hai đồng thời trên 17 nguồn/119 biến thể. C3 đã xác nhận 15/15 hiệu cùng các CI95 và số lượt của C2-166/167. C3 cũng đã xác nhận ba tỷ lệ bài đạt cả năm chỉ số ở cùng PQ theo C2-171. [Kết quả ghép theo nguồn](METHOD_DRAFT_v33.md#đóng-góp-của-stem-và-nhãn-lỗi-vào-phục-hồi-giọng) |
| Đã hoàn tất với C3-v35-047 | Sáu hiệu FAD-CLAP cùng w=0,50 đều đủ bài, biến thể và có CI95 ghép. C3 kiểm độc lập cả sáu hàng trên Kaggle. [Kết quả trên ba panel](METHOD_DRAFT_v33.md#fad-clap-của-hai-đối-chứng-ở-cùng-cường-độ) |
| Đã hoàn tất với C1-160 | C3 xác nhận 2/2 hiệu chỉnh ViSQOL của C2-185 trên FOCUS, gồm CI95 ghép theo bài, nghiệm w và số lượt có giao. [Kết quả khi chuyển từ cùng w tới cùng PQ](METHOD_DRAFT_v33.md#visqol-của-bản-đầy-đủ-so-với-hai-đối-chứng-vòng-hai) |

C3 đã giao C1-159/C2-181 tại 357529f1cc. ViSQOL có đủ năm mức w cho mỗi hệ trên cả ba panel. Tất cả sáu hiệu tại PQ khớp đều được C3 kiểm độc lập từ điểm gốc. [ViSQOL ở cùng w và cùng PQ](METHOD_DRAFT_v33.md#visqol-của-bản-đầy-đủ-so-với-hai-đối-chứng-vòng-hai)

Ở w = 1, E3 đúng X hơn IAD-S trên hai metric fidelity khi cùng w. Ở w = 0,25, hiệu ghép PQ trên FOCUS là +0,03294 Mel-SSIM và +0,5610 dB. Có 7.586/10.000 lượt bootstrap có giao. Mọi mức w dương đều có lượt thiếu giao, nên kết luận cùng chất lượng vẫn có điều kiện. [Bảng đối chứng C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/fd747f7ba9049d84686a4302660e103bd10116ab/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1/e3_paired.csv) · [Lý do ưu tiên w = 0,25](DECISIONS.md)
