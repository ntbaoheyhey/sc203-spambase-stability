# K7b scale — NULL trên proxy đã khóa

Đã kiểm 2026-11-18T15:47:33.803830+00:00: **NULL** cho L_grid−W_grid trên confirmation 56 TRAIN, loại selection 8. Verdict lấy nguyên từ aggregate Kaggle đã kiểm độc lập, không tính lại trên Mac. Raw blend_mean quyết định; aligned chỉ sensitivity. Phạm vi là proxy ghép ba degraded variants của cùng excerpt, không phải nhạc 90 s liên tục tự nhiên.

Primary giảm chín cửa sổ blend thành mean trong từng nguồn bằng contract đã khóa rồi source-bootstrap ghép cặp 10.000 draws, seed 20261117. Cửa sổ không là các nguồn độc lập. Support 3.966.960 samples; hai splice nhân tạo được loại khỏi target theo geometry trước outcome nhưng vẫn ở whole. Confirmation 56 gồm confirmation 8 pilot và 48 nguồn scale; all 64 chỉ mô tả.

[Prereg](../v26/prereg/K7.md), [scale analysis](../v26/prereg/K7_SCALE_ANALYSIS.md), [pilot](K7B_PILOT_VERDICT.md), [decision profile](K7_DECISION_PROFILE.md).

Các target 3 s đạt điều kiện thực thi trong contract nhưng chưa có validation cảm nhận riêng cho độ dài này. Whole và target dùng các miền độ dài khác nhau; giữ giới hạn của [Learning L10](LEARNING_v29.md), không diễn giải CI như bằng chứng validity hoặc thay gate.

| Vùng | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |
|---|---|---|---:|---|---:|
| blend_mean | pq | -0.019908603 [-0.038256978; -0.001890174] | 56 | -0.023595737 [-0.043074171; -0.004444504] | 56 |
| blend_mean | visqol | -0.021316428 [-0.039906314; -0.005152602] | 56 | -0.021583916 [-0.040379145; -0.005296659] | 56 |
| whole | pq | -0.002952085 [-0.011269630; +0.005162426] | 56 | -0.002834343 [-0.011612642; +0.005675747] | 56 |
| whole | visqol | -0.008031143 [-0.013900562; -0.002309270] | 56 | -0.008057446 [-0.013889011; -0.002383348] | 56 |
| whole | mel_ssim | -0.002668212 [-0.004375707; -0.001062241] | 56 | -0.002672074 [-0.004377882; -0.001065660] | 56 |
| whole | kl | +0.000109168 [-0.000002480; +0.000231333] | 56 | +0.000109683 [-0.000001879; +0.000231962] | 56 |

| Whole FAD | Delta [CI95] | n |
|---|---|---:|
| raw | -0.002543418 [-0.005481187; +0.000668698] | 56 |
| aligned | -0.001880411 [-0.004992392; +0.001316853] | 56 |

Gate raw từ result: `complete_evidence_did_not_meet_WIN`; primary endpoints đạt superiority: không có. Evidence đủ 56 nguồn; cả hai raw primary CIs nằm dưới 0.
Whole NI từ result: pq=PASS; visqol=PASS; mel_ssim=PASS; kl=PASS; fad=PASS.
Aligned sensitivity: **NULL**. Required evidence thiếu raw: `[]`; aligned: `[]`.

WIN chỉ có nghĩa đạt quy tắc đã khóa, không tự chứng minh cải thiện cảm nhận. NULL là không đạt WIN khi evidence đủ, không phải equivalence hoặc effect bằng 0. INCONCLUSIVE giữ nguyên required missingness. NI là non-inferiority theo cận CI và margin, không phải No Improvement. Không đổi endpoint, arm hoặc gate theo bảng.

## Chín cửa sổ riêng — mô tả, không thêm phép xác nhận

| Cửa sổ | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |
|---|---|---|---:|---|---:|
| blend_00 | pq | -0.017527640 [-0.059505976; +0.023035980] | 56 | -0.013481004 [-0.059531269; +0.029806737] | 56 |
| blend_00 | visqol | -0.019525968 [-0.059956745; +0.009825445] | 56 | -0.019170854 [-0.059663113; +0.010350245] | 56 |
| blend_01 | pq | -0.024521657 [-0.083035625; +0.029617582] | 56 | -0.027964396 [-0.087801812; +0.027789972] | 56 |
| blend_01 | visqol | -0.056636277 [-0.108088871; -0.016888486] | 56 | -0.056926917 [-0.108584718; -0.017181473] | 56 |
| blend_02 | pq | -0.072661085 [-0.151194376; -0.004951494] | 56 | -0.063706969 [-0.142129874; +0.004051350] | 56 |
| blend_02 | visqol | -0.070320018 [-0.117059491; -0.028332926] | 56 | -0.070696828 [-0.117774850; -0.028535939] | 56 |
| blend_03 | pq | -0.012892434 [-0.044849273; +0.017126855] | 56 | -0.016201760 [-0.049708479; +0.014752251] | 56 |
| blend_03 | visqol | +0.000371339 [-0.013000336; +0.015813745] | 56 | -0.000806908 [-0.013854567; +0.014343305] | 56 |
| blend_04 | pq | +0.017345113 [-0.030196971; +0.065842068] | 56 | +0.012185471 [-0.036670249; +0.060770382] | 56 |
| blend_04 | visqol | -0.028456325 [-0.138195007; +0.036022470] | 56 | -0.028486972 [-0.138146086; +0.036004329] | 56 |
| blend_05 | pq | +0.000901341 [-0.025746782; +0.032331456] | 56 | -0.013916041 [-0.040047841; +0.013411286] | 56 |
| blend_05 | visqol | -0.005203244 [-0.019246600; +0.009287367] | 56 | -0.006037455 [-0.019815273; +0.008578300] | 56 |
| blend_06 | pq | -0.055385675 [-0.118105321; +0.005204546] | 56 | -0.066539705 [-0.129850044; -0.007148374] | 56 |
| blend_06 | visqol | -0.001120229 [-0.031381215; +0.031159969] | 56 | -0.000902336 [-0.031227813; +0.031501466] | 56 |
| blend_07 | pq | -0.015718924 [-0.053778408; +0.028789004] | 56 | -0.013886328 [-0.050231211; +0.028558190] | 56 |
| blend_07 | visqol | -0.010062281 [-0.025181218; +0.003461617] | 56 | -0.009989490 [-0.025078421; +0.003363188] | 56 |
| blend_08 | pq | +0.001283535 [-0.024946630; +0.029683409] | 56 | -0.008850902 [-0.033893637; +0.017159464] | 56 |
| blend_08 | visqol | -0.000894851 [-0.016547595; +0.011625902] | 56 | -0.001237481 [-0.016751168; +0.010960220] | 56 |

Các bảng giữ n riêng và NA hợp lệ; thiếu một target làm primary của nguồn đó NA. Secondary blend-mean ngoài PQ/ViSQOL chưa được định nghĩa không là số 0. Native/context/block2048 và phase NOT_RUN_DECISION_PROFILE không phải kết quả âm. Whole FAD dùng cohort distances và cùng source draws, không mean FAD từng nguồn; estimator này không loại finite-sample bias.

## Runtime và phạm vi kết luận

Runtime đầy đủ pipeline/export, L_grid−W_grid: +0.120248493 [+0.041072072; +0.200472280] s/source. Relative delta +0.005381571 [+0.002081104; +0.008800728] là tỷ lệ, không phần trăm.
Per-arm mean/CI: L_grid +23.363550114 [+23.057171743; +23.680292634], W_grid +23.243301620 [+22.923917156; +23.574363410] s/source. Assembly, model load và worker wall báo riêng trong result.

Latent giữ matched canonical initialization, tính một lần mỗi arm; A²SB đã có stepwise audio consensus nên không nhận ý tưởng đó là mới.

CI là paired source-bootstrap pointwise; chưa hiệu chuẩn coverage có điều kiện sau pilot continuation hoặc family-wise trên các K/OR endpoints. Không có human listening, validated robotic detector hoặc natural-song generality. Test 60 v29 giữ đóng, F8 trống; không mở V0/V1 hay thay AudioSR cost gate.

Aggregate `tietietie/sc203-v26-k7-latent-owner-aggregate-r2` COMPLETE cùng owner, submission commit `43e32b6f8155d6b748941c161e745354c8453c97`. Receipt kiểm 27 output hashes, 25 result file pins, đủ 64 score receipts và mười block 1.000 FAD draw IDs. Không transport hoặc tính metric/bootstrap cục bộ. Result SHA256 `20d79e3f99532d9386269f9a951c143386b9e6698150f56a49faac1aef59cbef`. [Receipt](../../outputs/v29/provenance/k7b_scale_verdict_verified.json), [result](../../outputs/v25/jobs/v26-k7-latent-owner-aggregate-r2/collected/k7-owner-aggregate/result.json).
