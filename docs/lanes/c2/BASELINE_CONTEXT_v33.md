# Baseline cùng cohort trước E3

BLEND/M1 và POST đã có bảng fast độc lập trên cùng 28 cặp/bốn nguồn của E2 và E3 render dự kiến. POST bất lợi ở Mel-SSIM, LSD và raw KL; chưa có đủ quality endpoints để chọn baseline hoặc kết luận đường Pareto.

C2 kiểm raw result, private v1/source/submission, C/X file và PCM hashes, thứ tự nguồn/variant cùng provenance. Bảng dưới chỉ định dạng số do Kaggle trả; không tính metric hoặc bootstrap trên Mac. Giữ 10.000 draw theo nguồn, seed 20261120; CI95 pointwise thăm dò trên n = 4, không phải simultaneous bands.

| POST so với S | n nguồn / cặp | Delta [CI95] |
|---|---:|---|
| mel_ssim | 4 / 28 | -0.0266526802 [-0.0332178197; -0.0188134739] |
| mmsnr | 4 / 28 | -0.206732062 [-0.420987688; 0.0193823973] |
| lsd | 4 / 28 | 5.73256518 [4.71544906; 7.39681961] |
| kl | 4 / 28 | 0.00025745241 [0.000102236014; 0.000412668805] |

Mel-SSIM và MMSNR càng cao càng tốt; LSD và raw KL càng thấp càng tốt. CI MMSNR cắt 0. Không đổi cấu hình Apollo2 từ các số này.

| Mốc baseline | Metric | n nguồn / cặp | Mean [CI95] |
|---|---|---:|---|
| S | mel_ssim | 4 / 28 | 0.619189781 [0.579528859; 0.658850702] |
| S | mmsnr | 4 / 28 | 5.62754685 [4.14679248; 6.89999367] |
| S | lsd | 4 / 28 | 14.4319558 [12.5688168; 16.2116948] |
| S | kl | 4 / 28 | 0.00062746278 [0.000550034006; 0.000708259814] |
| X | mel_ssim | 4 / 28 | 0.81359645 [0.792470087; 0.82700085] |
| X | mmsnr | 4 / 28 | 6.60636522 [3.20606982; 10.0066606] |
| X | lsd | 4 / 28 | 20.1759481 [15.152115; 26.4540241] |
| X | kl | 4 / 28 | 0.00531863088 [0.00253962747; 0.00809763429] |
| M1 | mel_ssim | 4 / 28 | 0.745161081 [0.720564768; 0.771334443] |
| M1 | mmsnr | 4 / 28 | 7.79073162 [3.87850762; 11.7029556] |
| M1 | lsd | 4 / 28 | 14.5613165 [12.083129; 18.2946337] |
| M1 | kl | 4 / 28 | 0.00383656732 [0.00172035087; 0.00618175844] |

Toàn bộ 11 alpha của blend vẫn được giữ trong result, không chọn alpha từ bảng mốc trên. S là author PCM16; alpha là trọng số X. Không lấy CI riêng của hai bảng rồi trừ để tạo CI cho IAD–baseline. So sánh E3 cần C3 tính contrast cặp và matched-PQ khi full endpoints có đủ.

BLEND/M1: C3 pin `71551e21e2c2bda6c34bf3c35198a647b239cd80`, result SHA `0fb737f4430b3fa8012cc01b62a22f204bdc6e02682181ea9b82bf89b712e4b4`; 1.920 bảng, 3.624 source rows, 336 score rows gốc. Bản sao và intake: `outputs/lanes/c2/scores/blend_m1_fast_summary_v33/`.

POST: C3 pin `c1735e80fc69d4c74308a933b4131934afdfaf6b`, result SHA `4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d`; 320 bảng, 604 source rows, 56 score rows gốc/bốn request được giữ nguyên. Bản sao và intake: `outputs/lanes/c2/scores/post_fast_summary_v33/`.

Cohort 196 cặp/28 nguồn mới của C4 vẫn tách riêng. Bảng fast thiếu PQ/CE/CU/PC, ViSQOL, vocal và whole-functional FAD. Không suy gate, superiority tại PQ khớp hoặc khả năng transfer.
