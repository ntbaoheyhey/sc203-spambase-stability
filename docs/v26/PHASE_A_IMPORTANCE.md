# Phase A — importance mô tả trên40 joint ×64 TRAIN

17/11/2026: `cementtttt/sc203-v25-a-importance-full40-v26-r1` COMPLETE. Chín metadata files kiểm SHA PASS; result SHA `evidence` trong `outputs/v26/provenance/phase_a_importance_verified.json`. Worker thống kê22,961s CPU trên Kaggle, không chấm audio mới. Đủ2.560 scoring identities collected trước cutoff19/11 18:00VN; lần collection cuối17/11 07:16:13UTC. Không chạy lại62 summaries đã DONE.

Một trial là một cấu hình joint, không phải một trong64 nguồn. Forest64 cây và LOOCV40 folds giữ đúng thiết kế đã khóa; cả6 outcome có MAE/MSE nhỏ hơn baseline mean39 nên qua cổng diễn giải. Runtime R² chỉ0,295, cần giữ giới hạn dự báo này. Đây là importance của surrogate trong không gian tham số đã lấy mẫu; không phải hiệu ứng nhân quả, tỷ lệ chất lượng được cải thiện, hoặc lựa chọn cấu hình để chạy TEST.

| Outcome | R² LOOCV | MAE forest | MAE mean39 |
|---|---:|---:|---:|
| PQ | 0,733865 | 0,129476 | 0,266465 |
| ViSQOL | 0,759764 | 0,108361 | 0,251048 |
| Mel-SSIM | 0,531800 | 0,025508 | 0,039885 |
| KL×1000 | 0,790438 | 0,812092 | 2,218307 |
| CLAP-FAD | 0,615313 | 0,043761 | 0,080692 |
| Engine wall (s) | 0,294672 | 19,472476 | 26,083434 |

Các giá trị dưới đây là normalized importance do worker trả về. Raw main-factor variance shares vẫn giữ trong JSON/CSV; chuẩn hóa main effects không có nghĩa là giải thích toàn bộ variance của outcome. PED-ANOVA dùng top25% gồm ties (10 trials), nên trả lời câu hỏi khác với fANOVA toàn miền.

| Outcome | Hai yếu tố đứng đầu fANOVA (normalized) | PED-ANOVA đứng đầu (normalized) |
|---|---|---|
| PQ | prompt_mode0,494639; guidance0,285349 | guidance0,217310 |
| ViSQOL | prompt_mode0,412138; guidance0,393243 | guidance0,452810 |
| Mel-SSIM | prompt_mode0,389335; guidance0,274699 | chunk0,341740 |
| KL×1000 | prompt_mode0,428560; guidance0,398518 | guidance0,473653 |
| CLAP-FAD | guidance0,314466; precision0,262650 | precision0,318972 |
| Engine wall | solver0,320603; steps0,295675 | steps0,323843 |

Trong thiết kế này, prompt/guidance nổi bật ở surrogate của PQ/ViSQOL/KL; runtime gắn nhiều hơn với solver/steps. Sự khác thứ hạng PED/fANOVA là kết quả được giữ nguyên, không chọn phương pháp importance theo câu chuyện mong muốn. Main effect của chunk nhỏ trong một số surrogate không phủ định phép thử paired vùng đuôi K1: joint whole-clip outcome, không gian cấu hình và câu hỏi khác nhau.

Seed floor của **cấu hình gốc dùng VAE mode** làm tròn bằng0 không phải ước lượng noise; raw PQ1,49e−8/FAD1,70e−9 giữ nguyên. CI bootstrap theo nguồn là bất định giữa nguồn. Importance gán cho seed trong joint không chứng minh noise của baseline; joint còn đổi VAE mode/sample và các yếu tố khác, và surrogate trên40 trials không cô lập nhân quả. Không diễn giải seed importance như lợi ích đổi seed.

Nguồn tái lập: [thiết kế đã khóa](../v25/learn/A_FINAL.md), [CSV importance](../../outputs/v26/phase_a_importance_table.csv), [CSV LOOCV](../../outputs/v26/phase_a_importance_cv.csv), [kết quả Kaggle đã thu](../../outputs/v25/jobs/a-importance-full40-v26-r1/collected/a-importance/result.json). Engine wall là latency mỗi item, loại startup/export/queue; không gọi là throughput hay runtime end-to-end. Không có official test/panel192 trong lựa chọn này.
