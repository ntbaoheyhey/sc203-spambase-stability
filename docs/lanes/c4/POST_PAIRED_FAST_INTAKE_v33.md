# POST giảm fidelity trên cohort E2 thăm dò

C4 đã xác minh độc lập bảng POST ghép cặp của C3: Mel-SSIM giảm so với S với CI95 hoàn toàn âm, LSD và raw KL tăng theo chiều bất lợi. Multi-Mel-SNR chưa tách khỏi 0 theo CI. Đây là kết quả thăm dò trên bốn nguồn, chưa đủ PQ, vocal hoặc FAD để kết luận chất lượng cảm nhận hay Pareto.

| Metric | n nguồn / cặp | Mean POST | Mean S | POST − S [CI95] |
|---|---:|---:|---:|---|
| mel_ssim | 4 / 28 | 0.5925371 | 0.61918978 | -0.02665268 [-0.03321782; -0.018813474] |
| mmsnr | 4 / 28 | 5.4208148 | 5.6275469 | -0.20673206 [-0.42098769; 0.019382397] |
| lsd | 4 / 28 | 20.164521 | 14.431956 | 5.7325652 [4.7154491; 7.3968196] |
| kl | 4 / 28 | 0.00088491519 | 0.00062746278 | 0.00025745241 [0.00010223601; 0.00041266881] |

Đơn vị bootstrap là nguồn: trung bình các cặp hợp lệ trong nguồn, rồi trung bình đều nguồn; 10.000 draw, seed 20261120, CI95 pointwise. Cùng draw khi tập nguồn giống nhau. Không coi 28 cặp hoặc 56 score rows là 28/56 nguồn độc lập. Mel-SSIM và Multi-Mel-SNR cao hơn là tốt; LSD và raw KL thấp hơn là tốt.

| Nhóm lỗi | n nguồn / cặp | Delta Mel-SSIM [CI95] |
|---|---:|---|
| Amplitude | 4 / 14 | -0.025267013 [-0.03161012; -0.019665831] |
| Dynamics | 3 / 6 | -0.024835407 [-0.033635178; -0.011184911] |
| EQ | 4 / 14 | -0.027131546 [-0.034966783; -0.018439382] |
| Reverb | 3 / 6 | -0.021530211 [-0.032884587; -0.014050101] |
| Stereo | 2 / 4 | -0.018429022 [-0.021704741; -0.015153302] |

Giữ tất cả 320 bảng và 604 dòng theo nguồn, gồm 19 loại lỗi, 5 nhóm và nhãn vocal cùng missingness. Các nhóm chồng lấn nên không cộng n; bảng có ít hơn hai nguồn không có CI. Phân tầng nhãn vocal không phải metric stem vocal. Bảng S−S giữ nguyên self-check.

POST dùng Apollo configuration 2 đã khóa, chạy trên S author PCM16 reload; không thay chunk, precision, weights hoặc thử lại theo kết quả này. Support raw [0,1320960), không align/gain-fit. Bốn request gốc, kết quả và source/audio bindings được giữ riêng; C4 đã đối chiếu 56 score rows và cohort baseline 336 rows, không tính lại thống kê trên Mac.

C3 pin `c1735e80fc69d4c74308a933b4131934afdfaf6b`; private `vanthinhh/sc203-c3-v33-post-summary-fast-r1`, version 1; result SHA256 `4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d`. C4 đọc lại private/source/result qua API và kiểm source tại commit gửi. Intake chọn request theo lane sở hữu: p001 giữ request C4, p002–p004 giữ bản C3; hash nguyên bytes vẫn khớp, không viết lại provenance.

Bằng chứng: `outputs/lanes/c4/scores/v33_post_summary_fast/{intake.json,overall.json,tables.csv,source_rows.csv}`. PQ/CE/CU/PC, ViSQOL, vocal supplement và whole-functional FAD còn thiếu. Không chọn alpha/w, không mở DEV_GATE hoặc kết luận GO/KILL D3 từ POST.
