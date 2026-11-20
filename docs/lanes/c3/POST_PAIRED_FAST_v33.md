# So sánh POST ghép cặp trên DEV_FIT

Đã chấm độc lập POST và S từ bốn shard trên cùng bốn nguồn và 28 cặp; bảng nhanh chỉ mô tả fidelity, chưa đủ PQ để kết luận chất lượng hoặc chọn phương pháp.

Kết quả private `vanthinhh/sc203-c3-v33-post-summary-fast-r1`, version 1; JSON `outputs/lanes/c3/jobs/c3-v33-post-summary-fast-r1/collected/c3-v33-paired-summary/result.json`, SHA256 `4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d`; receipt `outputs/lanes/c3/provenance/c3-v33-post-summary-fast-r1_verified.json`; bảng nhóm/19 loại/nhãn vocal `outputs/lanes/c3/summaries/c3-v33-post-summary-fast-r1.csv`.

POST giữ đúng bốn shard và cấu hình đã giao; reference S là author PCM16 reload. Bốn request gốc được giữ riêng. Các arm được chấm bằng cùng source scorer aa1b21ce31, support raw [0,1320960), không align hoặc fit gain. Giữ riêng request/source/result/scorer binding từng arm; C/X/reference và cohort 336 dòng BLEND/M1 đã đối chiếu.

Ước lượng trung bình variant hợp lệ trong mỗi nguồn rồi trung bình đều nguồn; delta là candidate trừ reference được ghi trong từng dòng. Cả hai mean dùng cùng tập cặp hữu hạn. CI95 dùng 10.000 bootstrap theo nguồn, seed20261120, cùng draw cho membership nguồn giống nhau. Với n=4, CI chỉ thăm dò và pointwise; thiếu dữ liệu được giữ rõ, không nội suy hay cộng n giữa các nhóm chồng lấn.

| Candidate | Reference | Metric | n nguồn / cặp | Mean [CI95] | Delta [CI95] |
|---|---|---|---:|---|---|
| S | S | mel_ssim | 4 / 28 | 0.61919 [0.579529; 0.658851] | 0 [0; 0] |
| S | S | mmsnr | 4 / 28 | 5.62755 [4.14679; 6.89999] | 0 [0; 0] |
| S | S | lsd | 4 / 28 | 14.432 [12.5688; 16.2117] | 0 [0; 0] |
| S | S | kl | 4 / 28 | 0.000627463 [0.000550034; 0.00070826] | 0 [0; 0] |
| POST | S | mel_ssim | 4 / 28 | 0.592537 [0.559441; 0.625633] | -0.0266527 [-0.0332178; -0.0188135] |
| POST | S | mmsnr | 4 / 28 | 5.42081 [3.79248; 6.90752] | -0.206732 [-0.420988; 0.0193824] |
| POST | S | lsd | 4 / 28 | 20.1645 [18.8886; 21.6725] | 5.73257 [4.71545; 7.39682] |
| POST | S | kl | 4 / 28 | 0.000884915 [0.000714693; 0.00112172] | 0.000257452 [0.000102236; 0.000412669] |

Delta dương tốt hơn cho Mel-SSIM và Multi-Mel-SNR; delta âm tốt hơn cho LSD, raw KL và attribute absolute-error. Vocal strata là phân tầng theo nhãn metadata; chưa phải metric stem vocal. PQ/CE/CU/PC, ViSQOL, vocal supplement và whole-functional FAD còn thiếu. Không dùng DEV_GATE, CONFIRM, OFFICIAL hay reserve. Mac chỉ kiểm binding và định dạng số đã tính trên Kaggle.
