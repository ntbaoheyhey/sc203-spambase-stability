# BLEND/M1: toàn bộ đường baseline fast trên DEV_FIT

Đã tổng hợp đủ 11 endpoint blend từ S đến X và M1; đây là kết quả thăm dò trên bốn nguồn, chưa phải đường Pareto fidelity–quality vì thiếu PQ và full endpoints.

C4 đã đọc lại độc lập private/source/result và đối chiếu score-result, source bindings cùng mọi identity của bảng. Không tính lại metric hoặc bootstrap trên Mac. Bản sao đã kiểm ở `outputs/lanes/c4/scores/v33_blend_m1_summary_fast/`: `tables.csv`, `source_rows.csv`, `overall.json` và `intake.json`. C3 immutable pin `71551e21e2c2bda6c34bf3c35198a647b239cd80`.

Kết quả Kaggle private `vanthinhh/sc203-c3-v33-blend-m1-summary-fast-r1`, version 1; JSON `outputs/lanes/c3/jobs/c3-v33-blend-m1-summary-fast-r1/collected/c3-v33-score-summary/result.json`, SHA256 `0fb737f4430b3fa8012cc01b62a22f204bdc6e02682181ea9b82bf89b712e4b4`; receipt `outputs/lanes/c3/provenance/c3-v33-blend-m1-summary-fast-r1_verified.json`. Bảng đủ các nhóm, 19 loại và vocal strata: `outputs/lanes/c3/summaries/c3-v33-blend-m1-summary-fast-r1.csv`.

Giữ scorer aa1b21ce3106d75e6d771af9cf671dc9d2008ecc. S là author PCM16 reload; alpha là trọng số X trong blend. Trung bình đều variant hợp lệ trong mỗi nguồn, rồi trung bình đều nguồn. Mean và delta đều dùng các cặp candidate/S hữu hạn trên cùng variant; thiếu được giữ trong JSON/CSV. CI95 bootstrap theo nguồn với 10.000 draw, seed20261120, dùng chung draw khi membership giống nhau. Không chọn alpha mới; không truy cập DEV_GATE/CONFIRM/OFFICIAL.

| Arm / alpha | Metric | n nguồn / cặp | Mean [CI95] | Delta so S [CI95] | Undefined draws |
|---|---|---:|---|---|---:|
| S / 0 | mel_ssim | 4 / 28 | 0.61919 [0.579529; 0.658851] | 0 [0; 0] | 0 |
| S / 0 | mmsnr | 4 / 28 | 5.62755 [4.14679; 6.89999] | 0 [0; 0] | 0 |
| S / 0 | lsd | 4 / 28 | 14.432 [12.5688; 16.2117] | 0 [0; 0] | 0 |
| S / 0 | kl | 4 / 28 | 0.000627463 [0.000550034; 0.00070826] | 0 [0; 0] | 0 |
| BLEND_01 / 0.1 | mel_ssim | 4 / 28 | 0.634647 [0.586311; 0.682984] | 0.0154576 [0.00417474; 0.0306574] | 0 |
| BLEND_01 / 0.1 | mmsnr | 4 / 28 | 6.18437 [4.71559; 7.62461] | 0.556826 [0.339156; 0.79035] | 0 |
| BLEND_01 / 0.1 | lsd | 4 / 28 | 15.313 [12.8682; 17.7578] | 0.881067 [0.154326; 1.54612] | 0 |
| BLEND_01 / 0.1 | kl | 4 / 28 | 0.000663102 [0.000565078; 0.000761125] | 3.5639e-05 [-9.68612e-06; 5.86193e-05] | 0 |
| BLEND_02 / 0.2 | mel_ssim | 4 / 28 | 0.657888 [0.603409; 0.712367] | 0.0386978 [0.0170284; 0.0642793] | 0 |
| BLEND_02 / 0.2 | mmsnr | 4 / 28 | 6.34062 [5.08324; 7.58603] | 0.713072 [0.516734; 0.936444] | 0 |
| BLEND_02 / 0.2 | lsd | 4 / 28 | 15.4219 [12.8359; 18.0079] | 0.989935 [-0.0340984; 1.7962] | 0 |
| BLEND_02 / 0.2 | kl | 4 / 28 | 0.000744165 [0.000588438; 0.000897437] | 0.000116702 [-1.19409e-05; 0.000201617] | 0 |
| BLEND_03 / 0.3 | mel_ssim | 4 / 28 | 0.678499 [0.622104; 0.734893] | 0.059309 [0.0317062; 0.0864051] | 0 |
| BLEND_03 / 0.3 | mmsnr | 4 / 28 | 6.3089 [5.2511; 7.36669] | 0.681351 [0.335323; 1.0927] | 0 |
| BLEND_03 / 0.3 | lsd | 4 / 28 | 15.4354 [12.8003; 18.0705] | 1.00344 [-0.273126; 1.85883] | 0 |
| BLEND_03 / 0.3 | kl | 4 / 28 | 0.00085174 [0.000581399; 0.00116671] | 0.000224277 [-1.84496e-05; 0.000470361] | 0 |
| BLEND_04 / 0.4 | mel_ssim | 4 / 28 | 0.696652 [0.641368; 0.751936] | 0.0774624 [0.0472407; 0.100546] | 0 |
| BLEND_04 / 0.4 | mmsnr | 4 / 28 | 6.19897 [5.32879; 7.06915] | 0.571425 [-0.0844728; 1.2248] | 0 |
| BLEND_04 / 0.4 | lsd | 4 / 28 | 15.4228 [12.7885; 18.0572] | 0.990854 [-0.526218; 1.88316] | 0 |
| BLEND_04 / 0.4 | kl | 4 / 28 | 0.00100637 [0.000600124; 0.00154829] | 0.000378911 [-4.80067e-06; 0.000857017] | 0 |
| BLEND_05 / 0.5 | mel_ssim | 4 / 28 | 0.713046 [0.661082; 0.765009] | 0.093856 [0.0625842; 0.115063] | 0 |
| BLEND_05 / 0.5 | mmsnr | 4 / 28 | 6.04086 [5.35365; 6.72807] | 0.413316 [-0.504445; 1.31391] | 0 |
| BLEND_05 / 0.5 | lsd | 4 / 28 | 15.4065 [12.8004; 18.0127] | 0.974573 [-0.726413; 1.90079] | 0 |
| BLEND_05 / 0.5 | kl | 4 / 28 | 0.00121964 [0.000658756; 0.00204139] | 0.000592173 [5.1864e-05; 0.00135208] | 0 |
| BLEND_06 / 0.6 | mel_ssim | 4 / 28 | 0.7283 [0.681098; 0.775503] | 0.109111 [0.075051; 0.135629] | 0 |
| BLEND_06 / 0.6 | mmsnr | 4 / 28 | 5.83858 [5.34286; 6.33429] | 0.21103 [-0.918133; 1.36486] | 0 |
| BLEND_06 / 0.6 | lsd | 4 / 28 | 15.4101 [12.85; 17.9703] | 0.978187 [-0.991954; 2.16789] | 0 |
| BLEND_06 / 0.6 | kl | 4 / 28 | 0.00150012 [0.000772299; 0.00264708] | 0.000872661 [0.000167584; 0.00195559] | 0 |
| BLEND_07 / 0.7 | mel_ssim | 4 / 28 | 0.74293 [0.697242; 0.784304] | 0.12374 [0.0916002; 0.154166] | 0 |
| BLEND_07 / 0.7 | mmsnr | 4 / 28 | 5.58212 [5.28937; 5.89858] | -0.0454234 [-1.28857; 1.32048] | 0 |
| BLEND_07 / 0.7 | lsd | 4 / 28 | 15.4712 [12.8813; 17.9737] | 1.03926 [-1.17434; 2.53007] | 0 |
| BLEND_07 / 0.7 | kl | 4 / 28 | 0.00186048 [0.000962301; 0.00336994] | 0.00123301 [0.000376758; 0.00265928] | 0 |
| BLEND_08 / 0.8 | mel_ssim | 4 / 28 | 0.757681 [0.712249; 0.792299] | 0.138491 [0.107828; 0.173005] | 0 |
| BLEND_08 / 0.8 | mmsnr | 4 / 28 | 5.20548 [5.01891; 5.37848] | -0.422069 [-1.67339; 1.08903] | 0 |
| BLEND_08 / 0.8 | lsd | 4 / 28 | 15.6684 [12.7268; 18.2258] | 1.23642 [-1.2157; 3.02893] | 0 |
| BLEND_08 / 0.8 | kl | 4 / 28 | 0.00231882 [0.00127167; 0.00419768] | 0.00169136 [0.000683184; 0.00347222] | 0 |
| BLEND_09 / 0.9 | mel_ssim | 4 / 28 | 0.773344 [0.729266; 0.801918] | 0.154155 [0.121157; 0.196008] | 0 |
| BLEND_09 / 0.9 | mmsnr | 4 / 28 | 4.52461 [4.20779; 4.84143] | -1.10294 [-2.1376; 0.306944] | 0 |
| BLEND_09 / 0.9 | lsd | 4 / 28 | 16.2271 [12.8066; 19.2408] | 1.79516 [-0.900302; 3.92782] | 0 |
| BLEND_09 / 0.9 | kl | 4 / 28 | 0.00289054 [0.00165278; 0.00506948] | 0.00226308 [0.00102868; 0.00436122] | 0 |
| X / 1 | mel_ssim | 4 / 28 | 0.813596 [0.79247; 0.827001] | 0.194407 [0.165185; 0.234561] | 0 |
| X / 1 | mmsnr | 4 / 28 | 6.60637 [3.20607; 10.0067] | 0.978818 [-1.70005; 3.65769] | 0 |
| X / 1 | lsd | 4 / 28 | 20.1759 [15.1521; 26.454] | 5.74399 [0.859481; 10.6285] | 0 |
| X / 1 | kl | 4 / 28 | 0.00531863 [0.00253963; 0.00809763] | 0.00469117 [0.00191553; 0.0074668] | 0 |
| M1 / — | mel_ssim | 4 / 28 | 0.745161 [0.720565; 0.771334] | 0.125971 [0.102508; 0.149435] | 0 |
| M1 / — | mmsnr | 4 / 28 | 7.79073 [3.87851; 11.703] | 2.16318 [-1.02761; 5.35398] | 0 |
| M1 / — | lsd | 4 / 28 | 14.5613 [12.0831; 18.2946] | 0.129361 [-2.45773; 2.71645] | 0 |
| M1 / — | kl | 4 / 28 | 0.00383657 [0.00172035; 0.00618176] | 0.0032091 [0.00109626; 0.00564893] | 0 |

Delta âm là cải thiện cho LSD, raw KL và các attribute absolute-error; delta dương là cải thiện cho Mel-SSIM và Multi-Mel-SNR. Đơn vị/định nghĩa đủ trong JSON. Các nhóm/loại đồng xuất hiện không phải mẫu độc lập để cộng n.

Với một nguồn chỉ có điểm mô tả, không xuất CI; ô không đủ cặp giữ missing. Bốn nguồn có thể cho bootstrap CI rất lạc quan. PQ/CE/CU/PC, ViSQOL, vocal supplement và whole-functional FAD còn thiếu trong bảng này. Các phép tính chạy trên Kaggle; Mac chỉ kiểm binding và định dạng lại số đã có.

CI trên từng endpoint/stratum không phải dải tin cậy đồng thời của đường Pareto. C4 giữ toàn bộ11alpha đã khóa và M1, không chọn alpha từ bảng này. POST fast14hàng/7cặp/1nguồn được ghi riêng tại POST_RESULTS_v33.md; chưa PQ/full.

## Endpoints full tham chiếu đã tiếp nhận

C4 đã kiểm độc lập kết quả C3 tại 7ceeee11df694a0f063aae94d6a9c64e5d22cd66: 84 hàng cho X, S và Cv_FLOAT trên 28 cặp/bốn nguồn. Main scorer đã có Audiobox PQ/CE/CU/PC và ViSQOL; metadata xác nhận C1 CLAP embedding đã được tạo, nhưng C4 không lưu vector vào bản sao bảng. Result SHA eb5a058571c903109227de027f3d902540fe09bb4478292dabfe4908881ca628; bản sao và intake ở outputs/lanes/c4/scores/v33_reference_full_p001/.

Coverage vẫn FULL_INCOMPLETE: vocal supplement chưa ghép, FAD toàn cohort chưa tổng hợp. Không gán nhãn complete, không ghép bộ scorer khác và không tính mean/CI trên Mac. C3 đang chấm các điểm BLEND/M1 full theo shard nguồn; PQ của hai endpoint X/S chưa đủ kết luận đường Pareto hay chọn alpha.

## E0 PQ tham chiếu

Bản bổ sung E0 từ C3 `2660ea5c01` đã được C4 kiểm private/source/result và tiếp nhận: 81 bảng, 27 covariance, 159 hàng hiệu theo nguồn, n=4/28 cặp. Báo cáo [E0_REFERENCE_FULL_INTAKE_v33.md](E0_REFERENCE_FULL_INTAKE_v33.md) ghi số và giới hạn; bản sao ở `outputs/lanes/c4/scores/v33_e0_reference_full/`. Đây là cùng cohort tham chiếu, không cộng với E0 cũ như bằng chứng độc lập, không dùng để chọn alpha hay panel cổng.
