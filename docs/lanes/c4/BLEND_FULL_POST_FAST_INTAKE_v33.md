# Tiếp nhận điểm full BLEND/M1 và fast POST

C4 đã xác minh độc lập 84 hàng full BLEND/M1 trên một nguồn và hoàn tất intake fast POST trên bốn nguồn. Đây là số DEV_FIT khám phá; chưa có kết luận Pareto, chọn alpha hoặc thay cấu hình.

| Gói | Nguồn | Cặp | Hàng điểm | CI95 theo nguồn |
|---|---:|---:|---:|---|
| BLEND/M1 full s0, nguồn 1184762 | 1 | 7 | 84 | Chưa có; không suy CI từ một nguồn |
| POST fast p001–004 | 4 | 28 | 56 | Chưa nhận tổng hợp theo nguồn |

BLEND/M1 gồm S, X, chín alpha nội suy và M1 đã khóa. Kết quả có Mel-SSIM, Multi-Mel-SNR, LSD, KL, proxy từng lỗi, Audiobox PQ/CE/CU/PC và ViSQOL. Giữ nhãn FULL_INCOMPLETE của C3: vocal chưa ghép và FAD toàn cohort chưa có. Các embedding ở output Kaggle, không chép vector về Mac. Nguồn này thuộc cohort bốn nguồn ban đầu; không cộng với 28 nguồn DEV_FIT mới như bằng chứng đã được chấm.

POST đã đủ S/POST cho cả 28 cặp, Apollo configuration 2 không đổi. Điểm nhanh chưa có PQ, vocal hoặc kết luận cải thiện có CI. C3 tiếp tục sở hữu phép tổng hợp và chấm full; C4 không tự tính metric, bootstrap, căn chỉnh hoặc fit gain.

C4 kiểm trạng thái COMPLETE, private/version/source tại Kaggle, hash kết quả nguyên bytes, source tại submission commit, từng item bằng nguyên request C4 và từng row bằng request C3. Các hàng dùng raw alignment, gain_fit=false, support [0,1320960], DEV_FIT và gate_eligible=false. Không tải audio, tensor hoặc checkpoint.

Pin C3 mới: `fd5ea51b5b829bc2afe20a2533a4473eecd7b2b0`. Result BLEND full: `39cae80993ddbcb499f4433e81b678762077c3fa787ea8e1f9214830ed3bab02`.

Bằng chứng: `outputs/lanes/c4/scores/v33_blend_m1_full_s0/` và `outputs/lanes/c4/scores/v33_post_fast_p001/` đến `v33_post_fast_p004/`; mỗi thư mục giữ `intake.json`, `rows.jsonl`. Source intake: `scripts/lanes/c4/intake_v33_completed_scores.py`.
