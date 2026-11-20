# Localisation test60 — verdict đủ cohort

**SEPARATOR_FLOOR_TOO_HIGH**; subreason: `NO_DOMINANT_STAGE`. Render 2026-11-20T02:07:10.566784+00:00 từ [aggregate Kaggle](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/result.json) đã verified; không tính lại metric, CI hoặc verdict tại Mac.

Cohort khóa60 nguồn:48 vocal+12 no-vocal, sáu nhóm, X/C/Cv/V/S, common1320960. Native vocal giữ nguyên; accompaniment=mixture−vocal; resum NOT_APPLICABLE_IDENTITY không là stem accuracy. F8 trống; không đánh giá official hoặc mở waveform ngoài60.

Ba separators: htdemucs, scnet_small, melband_kj. Stratified source-bootstrap10000/seed20261118; vocal8 và no-vocal2 nguồn/nhóm, cùng draws giữa metrics/models. Raw primary, aligned sensitivity; verdict được chép nguyên từ worker theo ≥2/3, floor và veto đã prereg.

## A, B và sàn trên vocal whole

A=d(Sep(Cv),Sep(C)); B=d(Sep(S),Sep(Cv)); F là empirical separator envelope. Mỗi ô: mean [CI95]; số nguồn finite/expected. Không phải PQ distance hoặc true-stem error bound.

| Separator | Mode | A | B | F |
|---|---|---|---|---|
| htdemucs | raw | 0.705261 [0.661681; 0.749860] (48/48) | 0.698353 [0.627409; 0.770486] (48/48) | 0.261980 [0.231055; 0.302756] (48/48) |
| htdemucs | aligned | 0.705227 [0.661627; 0.749831] (48/48) | 0.707016 [0.634630; 0.781041] (48/48) | 0.261980 [0.231055; 0.302756] (48/48) |
| scnet_small | raw | 0.702619 [0.659980; 0.745671] (48/48) | 0.706700 [0.634951; 0.780344] (48/48) | 0.249606 [0.217184; 0.295430] (48/48) |
| scnet_small | aligned | 0.702587 [0.659962; 0.745641] (48/48) | 0.715372 [0.641625; 0.790816] (48/48) | 0.249606 [0.217184; 0.295430] (48/48) |
| melband_kj | raw | 0.723319 [0.675815; 0.775075] (48/48) | 0.701127 [0.630897; 0.771749] (48/48) | 0.265634 [0.232256; 0.311531] (48/48) |
| melband_kj | aligned | 0.723296 [0.675785; 0.775070] (48/48) | 0.701714 [0.634590; 0.769805] (48/48) | 0.265634 [0.232256; 0.311531] (48/48) |

## Paired contrasts quyết định

| Separator | Mode | Contrast | Mean [CI95] (n) |
|---|---|---|---|
| htdemucs | raw | A_minus_F | 0.443280 [0.403799; 0.482805] (48/48) |
| htdemucs | raw | B_minus_F | 0.436373 [0.377537; 0.497028] (48/48) |
| htdemucs | raw | A_minus_B | 0.006908 [-0.058019; 0.071671] (48/48) |
| htdemucs | raw | B_minus_A | -0.006908 [-0.071671; 0.058019] (48/48) |
| htdemucs | raw | loss_mel_A_minus_B | 0.156811 [0.132336; 0.181705] (48/48) |
| htdemucs | raw | loss_mel_B_minus_A | -0.156811 [-0.181705; -0.132336] (48/48) |
| htdemucs | raw | loss_visqol_A_minus_B | 0.454873 [0.360683; 0.548588] (48/48) |
| htdemucs | raw | loss_visqol_B_minus_A | -0.454873 [-0.548588; -0.360683] (48/48) |
| htdemucs | aligned | A_minus_F | 0.443247 [0.403761; 0.482762] (48/48) |
| htdemucs | aligned | B_minus_F | 0.445035 [0.386626; 0.504572] (48/48) |
| htdemucs | aligned | A_minus_B | -0.001788 [-0.067713; 0.062799] (48/48) |
| htdemucs | aligned | B_minus_A | 0.001788 [-0.062799; 0.067713] (48/48) |
| htdemucs | aligned | loss_mel_A_minus_B | 0.155902 [0.131314; 0.181004] (48/48) |
| htdemucs | aligned | loss_mel_B_minus_A | -0.155902 [-0.181004; -0.131314] (48/48) |
| htdemucs | aligned | loss_visqol_A_minus_B | 0.454820 [0.360465; 0.548273] (48/48) |
| htdemucs | aligned | loss_visqol_B_minus_A | -0.454820 [-0.548273; -0.360465] (48/48) |
| scnet_small | raw | A_minus_F | 0.453013 [0.401062; 0.499934] (48/48) |
| scnet_small | raw | B_minus_F | 0.457094 [0.398283; 0.518553] (48/48) |
| scnet_small | raw | A_minus_B | -0.004081 [-0.073589; 0.064432] (48/48) |
| scnet_small | raw | B_minus_A | 0.004081 [-0.064432; 0.073589] (48/48) |
| scnet_small | raw | loss_mel_A_minus_B | 0.180118 [0.154099; 0.206458] (48/48) |
| scnet_small | raw | loss_mel_B_minus_A | -0.180118 [-0.206458; -0.154099] (48/48) |
| scnet_small | raw | loss_visqol_A_minus_B | 0.460316 [0.389884; 0.532112] (48/48) |
| scnet_small | raw | loss_visqol_B_minus_A | -0.460316 [-0.532112; -0.389884] (48/48) |
| scnet_small | aligned | A_minus_F | 0.452981 [0.401004; 0.499873] (48/48) |
| scnet_small | aligned | B_minus_F | 0.465765 [0.407507; 0.526238] (48/48) |
| scnet_small | aligned | A_minus_B | -0.012785 [-0.084063; 0.057051] (48/48) |
| scnet_small | aligned | B_minus_A | 0.012785 [-0.057051; 0.084063] (48/48) |
| scnet_small | aligned | loss_mel_A_minus_B | 0.179821 [0.153743; 0.206085] (48/48) |
| scnet_small | aligned | loss_mel_B_minus_A | -0.179821 [-0.206085; -0.153743] (48/48) |
| scnet_small | aligned | loss_visqol_A_minus_B | 0.459808 [0.389141; 0.531808] (48/48) |
| scnet_small | aligned | loss_visqol_B_minus_A | -0.459808 [-0.531808; -0.389141] (48/48) |
| melband_kj | raw | A_minus_F | 0.457685 [0.420177; 0.495398] (48/48) |
| melband_kj | raw | B_minus_F | 0.435492 [0.375363; 0.497669] (48/48) |
| melband_kj | raw | A_minus_B | 0.022192 [-0.042752; 0.085700] (48/48) |
| melband_kj | raw | B_minus_A | -0.022192 [-0.085700; 0.042752] (48/48) |
| melband_kj | raw | loss_mel_A_minus_B | 0.169322 [0.144738; 0.193663] (48/48) |
| melband_kj | raw | loss_mel_B_minus_A | -0.169322 [-0.193663; -0.144738] (48/48) |
| melband_kj | raw | loss_visqol_A_minus_B | 0.457342 [0.378521; 0.534299] (48/48) |
| melband_kj | raw | loss_visqol_B_minus_A | -0.457342 [-0.534299; -0.378521] (48/48) |
| melband_kj | aligned | A_minus_F | 0.457662 [0.420157; 0.495391] (48/48) |
| melband_kj | aligned | B_minus_F | 0.436080 [0.375196; 0.499621] (48/48) |
| melband_kj | aligned | A_minus_B | 0.021582 [-0.044082; 0.085457] (48/48) |
| melband_kj | aligned | B_minus_A | -0.021582 [-0.085457; 0.044082] (48/48) |
| melband_kj | aligned | loss_mel_A_minus_B | 0.169188 [0.144597; 0.193478] (48/48) |
| melband_kj | aligned | loss_mel_B_minus_A | -0.169188 [-0.193478; -0.144597] (48/48) |
| melband_kj | aligned | loss_visqol_A_minus_B | 0.457439 [0.379353; 0.534042] (48/48) |
| melband_kj | aligned | loss_visqol_B_minus_A | -0.457439 [-0.534042; -0.379353] (48/48) |

## Gate receipt và missingness

Không tính lại ngưỡng trong renderer. Primary thiếu nguồn không được thay bằng available-case verdict.

- VAE: pass_all=False; raw_geometry=[]; aligned_confirmed=[]; metrics_agree=[]; opposite_direction_veto=[].

- TRANSFORMER: pass_all=False; raw_geometry=[]; aligned_confirmed=[]; metrics_agree=[]; opposite_direction_veto=[].

[Missing records](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/missing.json), [leakage/no-vocal](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/leakage.json), [draw IDs/hash](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/draws.json). Pitch có NA khi thiếu jointly voiced frames; no-vocal không tham gia primary vocal verdict.

## Bảng đầy đủ và controls

Các phần JSON dưới giữ toàn bộ rows đã tính trên Kaggle: kind/core/supplement, separator, vocal/accompaniment/mixture, raw/aligned, head/tail/whole, A/B/I/J, metric, vocal class và từng nhóm/ALL. Mỗi row giữ n/expected_n/missing_ids/finite_draws/status. Chia file chỉ phục vụ metadata collection; không lọc outcome hoặc tính lại mean/CI. PQ là candidate−reference; losses và KL giữ hướng metric ghim. No-vocal, group, head/tail và features là descriptive; không chọn subgroup để đổi verdict.

- [tables-part-000.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-000.json): rows 0–999, SHA `77b79b8d379435ffd83ea71839f60dc7b4b71aadb17c2dba042dfcbfceff757c`.

- [tables-part-001.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-001.json): rows 1000–1999, SHA `4e1b250e5a41c3536140adb92338515a9791b52b3660976365a2e3f8f82d5e7b`.

- [tables-part-002.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-002.json): rows 2000–2999, SHA `b747ddbe55c707d753f6d911d7d4ff297d69fc19608d9376fdfa4b733839f1d3`.

- [tables-part-003.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-003.json): rows 3000–3999, SHA `03de759597b96803eb642cd905d76bee2fc86d9761e675adf8f77bbccb851d06`.

- [tables-part-004.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-004.json): rows 4000–4999, SHA `c5cc617a90969e92fc7315e30c06bfca0b17f04ccef4260872b6bfd3518d8f0e`.

- [tables-part-005.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-005.json): rows 5000–5999, SHA `06338026491d6d606866969557a115822f9b1e6f00b2870f1d29de20635cd3ab`.

- [tables-part-006.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-006.json): rows 6000–6999, SHA `2487966391fc945d0af39ee17edb37f6a8f1fdf44dc5651189b7380444de692d`.

- [tables-part-007.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-007.json): rows 7000–7999, SHA `21bf1c834d11e833249ed868b3255c60af0c2b4a32e6b06158b62f27a71a0a89`.

- [tables-part-008.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-008.json): rows 8000–8999, SHA `e7ecf70efd59e322b518e5ee698dedd0661993263e02774c3aaf1d78227f111c`.

- [tables-part-009.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-009.json): rows 9000–9999, SHA `eb9918150870d0d505e2fdda57d8883866eee890c58fc2f91a766b92b7a9f607`.

- [tables-part-010.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-010.json): rows 10000–10999, SHA `2153deb0fa77fcb753ac57eecca9b4de738fa6aa0a70e75bcafc50988a0e6a75`.

- [tables-part-011.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-011.json): rows 11000–11999, SHA `d9b91a2cd46efb57d895c9211a1b701dd7ea04e7d29ce630c67ee8a509f2f6a6`.

- [tables-part-012.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-012.json): rows 12000–12999, SHA `c1c8bb228d39d6429e13e4353d6d3742b894407484727014f7696a97fe80d595`.

- [tables-part-013.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-013.json): rows 13000–13999, SHA `a27fa7a7f6a91caab028183634c3eebb0937ddc954827e6d8c81ae82be5d968f`.

- [tables-part-014.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-014.json): rows 14000–14999, SHA `1dbf7d027207c1988f8444f2211c8927a26624168667a961432ac4aa0a9a6477`.

- [tables-part-015.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-015.json): rows 15000–15999, SHA `99067e1816a5470fed2046ca1acd112e6627a2914c7cb9591dd86769ac8e84f9`.

- [tables-part-016.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-016.json): rows 16000–16999, SHA `e82fa5a095a298d4bf67ecc24ef40b3864c378a8ba2325fd206fe5bcc1169e73`.

- [tables-part-017.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-017.json): rows 17000–17999, SHA `a41e688f14f206b4a46ac597311aa34f1e127713f5e7f11d52b0748a2fb2984d`.

- [tables-part-018.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-018.json): rows 18000–18999, SHA `d5ee9ac17f07b6c9bc725fccd2f0a3564ab4e6501880bbe7eac5a330521dd831`.

- [tables-part-019.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-019.json): rows 19000–19999, SHA `fe1a8dfc2f4901dab0365dd6c8dbf3f165b7b0c801a7653597f2373078415105`.

- [tables-part-020.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-020.json): rows 20000–20999, SHA `0cc39b8caaaba9bcc3be6ed9d0442ce13e23935b5432ae6ba22518425e4a7006`.

- [tables-part-021.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-021.json): rows 21000–21999, SHA `05dad46fc1b9b7b6462484f611e21f34c9a6898f9b2c8a00d985a89313779edb`.

- [tables-part-022.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-022.json): rows 22000–22999, SHA `4970dc02ca11bb05a750d251250dd407cebb7c246dcd57f25a2ee73c8fc35c89`.

- [tables-part-023.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-023.json): rows 23000–23999, SHA `fab271999f7991631a1202c81ee1b2f401327cab9e611942b42b257ff7ae8fb0`.

- [tables-part-024.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-024.json): rows 24000–24999, SHA `e39dbdf301671e5979eb73f1f5c430807ac64c388670b411054e9c8f802a9040`.

- [tables-part-025.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-025.json): rows 25000–25999, SHA `cd2838a6ccae3b91be13d52ca45c1fe346f4977a156ac0f955f20705580f5bf4`.

- [tables-part-026.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-026.json): rows 26000–26999, SHA `02b38b6501cb43c89137288fc93d22c71949239520399bac07d5460e8fc536ae`.

- [tables-part-027.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-027.json): rows 27000–27999, SHA `c7a528012ceff49b69b0776f3197aac504eb176afc7618062d9cb45fdcbb2c9d`.

- [tables-part-028.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-028.json): rows 28000–28999, SHA `17e7b2bc70a3747071987c327be1ac6f167e6811148586bab6dcf1e5db55f3ae`.

- [tables-part-029.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-029.json): rows 29000–29999, SHA `3df4e4051254470292f2b302f7d7a2838f057c195e0ab1dd7ef404df84abdd15`.

- [tables-part-030.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-030.json): rows 30000–30999, SHA `03040a1b46f7e5231d3d7f9a34d2ebe99812992ba2a2067bfda53911e790a922`.

- [tables-part-031.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-031.json): rows 31000–31999, SHA `5365e5d6bb1676030d9e77c9d15d8e13d1f6b3de888b59c4393191716f815fc7`.

- [tables-part-032.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-032.json): rows 32000–32999, SHA `245878d2360c6666aad7dafbffed30ac87896ee9120c6bb3dc6c46f1ae5e15e7`.

- [tables-part-033.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-033.json): rows 33000–33999, SHA `18923b0087325deef465018ecf62d36495424e4dcca439e8e46d47f8cdcd69e1`.

- [tables-part-034.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-034.json): rows 34000–34999, SHA `a8917fa7b5bbea24d68035f1b88d1d67d3b0e9d502cb69baf49036a459e4f5ec`.

- [tables-part-035.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-035.json): rows 35000–35999, SHA `b8a19f0f6525792aa58ad3b39487b44ff3b67f36480b040d4c947052f9352954`.

- [tables-part-036.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-036.json): rows 36000–36999, SHA `81fb390d7bfc3757455366d08347f198c8270a492cdf190726165e5c11731f04`.

- [tables-part-037.json](../../outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/tables-part-037.json): rows 37000–37631, SHA `fa77b6fc8382017ec227c5ee61d02b9caaebc880c1d16c455e3b9a8d807442f4`.

## Calibration, provenance và giới hạn

Cohort SHA `3b81e33b3b50da96c8635e70d02bfdae260d9e9f7d6d82c66e1d9e8beb6a36ba`; residual selection SHA `580f257ea0c869cd28346ebb352024fab502abffe57f5ba08bbb2375a098f1d6`; prereg SHA `75a1ae133581f55a40dfb230c55c3e746c70b2b3e43122c4d2dd530021c84693`; result SHA `c9dbfd6bdccf774ddad86a7b87c58cd4fc85174c8edd2e0f69f2f9be240378c8`. [Proof](../../outputs/v29/provenance/v29-test-aggregate-r1_verified.json) pin submission commit `925619bf3b503dbcafb518947eaa1e80010402a8`.
[Inference index](../../outputs/v29/provenance/test_inference_index.json) giữ model/config/weight/output hashes; [calibration TRAIN](../../outputs/v29/provenance/train_selection_residual_v29b.json) giữ f_s. F=max(TRAIN f_s,cross-separator C distances), không chọn theo Cv/S outcomes.

[Native FAIL lịch sử](LOCALISATION_NATIVE_MODE_APPENDIX.md) giữ nguyên; [TRAIN1592523](TRAIN_OUTLIER_1592523.md) không dùng loại nguồn. Không true stems; nhãn HTDemucs tự động, pseudo-reference và shared separator bias; CI pointwise không bao phủ systematic model bias hoặc familywise inference. LOCALISED_TRANSFORMER chỉ restoration-path dominance, không transformer-only causality; LOCALISED_VAE không chứng minh đường còn lại vô lỗi. Không nghe, không WIN, không tune test60. Method B thuộc C2 theo v32; C1 không thiết kế hoặc chọn phương pháp từ test60. C2 nhận verdict sau khi gửi SHA prereg mù đã commit/push.
