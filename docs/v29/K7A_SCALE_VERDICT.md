# K7a scale — WIN trên proxy đã khóa

Đã kiểm 2026-11-18T18:29:13.279637+00:00: **WIN** cho N10−L10 trên confirmation 56 TRAIN, loại selection 8. Verdict lấy nguyên từ aggregate Kaggle đã kiểm độc lập, không tính lại trên Mac. Raw blend_mean quyết định; aligned chỉ sensitivity. Phạm vi là proxy ghép ba degraded variants của cùng excerpt, không phải nhạc 90 s liên tục tự nhiên.

Primary giảm chín cửa sổ blend thành mean trong từng nguồn bằng contract đã khóa rồi source-bootstrap ghép cặp 10.000 draws, seed 20261117. Cửa sổ không là các nguồn độc lập. Support 3.966.960 samples; hai splice nhân tạo được loại khỏi target theo geometry trước outcome nhưng vẫn ở whole. Confirmation 56 gồm confirmation 8 pilot và 48 nguồn scale; all 64 chỉ mô tả.

[Prereg](../v26/prereg/K7.md), [scale analysis](../v26/prereg/K7_SCALE_ANALYSIS.md), [pilot](K7A_PILOT_VERDICT.md), [decision profile](K7_DECISION_PROFILE.md).

Các target 3 s đạt điều kiện thực thi trong contract nhưng chưa có validation cảm nhận riêng cho độ dài này. Whole và target dùng các miền độ dài khác nhau; giữ giới hạn của [Learning L10](LEARNING_v29.md), không diễn giải CI như bằng chứng validity hoặc thay gate.

| Vùng | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |
|---|---|---|---:|---|---:|
| blend_mean | pq | +0.010451608 [+0.001462799; +0.021424768] | 56 | +0.009240796 [+0.000277056; +0.020063014] | 56 |
| blend_mean | visqol | +0.001846464 [-0.002020856; +0.006082729] | 56 | +0.001767170 [-0.002061231; +0.005856886] | 56 |
| whole | pq | +0.007399831 [+0.001432510; +0.014819715] | 56 | +0.007537186 [+0.001439086; +0.015045178] | 56 |
| whole | visqol | +0.000782604 [-0.002348669; +0.004027380] | 56 | +0.000694977 [-0.002519270; +0.003989876] | 56 |
| whole | mel_ssim | +0.001596035 [+0.000234131; +0.003123646] | 56 | +0.001596624 [+0.000233297; +0.003125208] | 56 |
| whole | kl | -0.000183075 [-0.000337185; -0.000054922] | 56 | -0.000183150 [-0.000337565; -0.000054660] | 56 |

| Whole FAD | Delta [CI95] | n |
|---|---|---:|
| raw | +0.000547174 [-0.002094088; +0.002226215] | 56 |
| aligned | -0.000192413 [-0.003008411; +0.001393790] | 56 |

Gate raw từ result: `target_superiority_and_all_whole_NI`; primary endpoints đạt superiority: pq.
Whole NI từ result: pq=PASS; visqol=PASS; mel_ssim=PASS; kl=PASS; fad=PASS.
Aligned sensitivity: **WIN**. Required evidence thiếu raw: `[]`; aligned: `[]`.

WIN chỉ có nghĩa đạt quy tắc đã khóa, không tự chứng minh cải thiện cảm nhận. NULL là không đạt WIN khi evidence đủ, không phải equivalence hoặc effect bằng 0. INCONCLUSIVE giữ nguyên required missingness. NI là non-inferiority theo cận CI và margin, không phải No Improvement. Không đổi endpoint, arm hoặc gate theo bảng.

## Chín cửa sổ riêng — mô tả, không thêm phép xác nhận

| Cửa sổ | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |
|---|---|---|---:|---|---:|
| blend_00 | pq | +0.002798753 [-0.001461896; +0.007536884] | 56 | +0.004276497 [-0.000579321; +0.009629148] | 56 |
| blend_00 | visqol | -0.000182137 [-0.001767772; +0.001324862] | 56 | +0.000109075 [-0.001135132; +0.001364658] | 56 |
| blend_01 | pq | +0.005355724 [-0.003672563; +0.014262021] | 56 | +0.004955368 [-0.000758854; +0.011556668] | 56 |
| blend_01 | visqol | +0.000550890 [-0.002409955; +0.003718698] | 56 | +0.001145705 [-0.001974392; +0.004569753] | 56 |
| blend_02 | pq | +0.003323053 [-0.004106816; +0.011368268] | 56 | +0.004546344 [-0.004069695; +0.015334059] | 56 |
| blend_02 | visqol | +0.002559656 [-0.001362946; +0.006661917] | 56 | +0.002782651 [-0.001274297; +0.007030838] | 56 |
| blend_03 | pq | +0.004442666 [-0.003967119; +0.013011126] | 56 | -0.000179529 [-0.010134600; +0.009122786] | 56 |
| blend_03 | visqol | -0.003543044 [-0.009603621; +0.001937333] | 56 | -0.005508851 [-0.012967808; +0.001081049] | 56 |
| blend_04 | pq | +0.014915475 [-0.006712174; +0.040540296] | 56 | +0.009096282 [-0.012406262; +0.035438330] | 56 |
| blend_04 | visqol | +0.012747460 [-0.002836838; +0.038864514] | 56 | +0.013546837 [-0.002670267; +0.040970699] | 56 |
| blend_05 | pq | +0.027520699 [+0.008094101; +0.049123591] | 56 | +0.028766147 [+0.008601095; +0.051115837] | 56 |
| blend_05 | visqol | +0.006444786 [-0.001675838; +0.015823936] | 56 | +0.006160085 [-0.001849052; +0.015312832] | 56 |
| blend_06 | pq | +0.020925777 [+0.001164247; +0.045105051] | 56 | +0.016099538 [-0.003471091; +0.040000737] | 56 |
| blend_06 | visqol | -0.003644073 [-0.012352951; +0.005077520] | 56 | -0.003930272 [-0.012941422; +0.004921124] | 56 |
| blend_07 | pq | +0.005594066 [-0.018083013; +0.030203745] | 56 | +0.009275841 [-0.013216405; +0.032875932] | 56 |
| blend_07 | visqol | +0.000317243 [-0.007835137; +0.008024847] | 56 | +0.000202354 [-0.007828802; +0.007796740] | 56 |
| blend_08 | pq | +0.009188256 [-0.011381801; +0.031704781] | 56 | +0.006330677 [-0.015355945; +0.029691574] | 56 |
| blend_08 | visqol | +0.001367394 [-0.013172842; +0.012585009] | 56 | +0.001396946 [-0.013162130; +0.012606156] | 56 |

Các bảng giữ n riêng và NA hợp lệ; thiếu một target làm primary của nguồn đó NA. Secondary blend-mean ngoài PQ/ViSQOL chưa được định nghĩa không là số 0. Native/context/block2048 và phase NOT_RUN_DECISION_PROFILE không phải kết quả âm. Whole FAD dùng cohort distances và cùng source draws, không mean FAD từng nguồn; estimator này không loại finite-sample bias.

## Runtime và phạm vi kết luận

Runtime đầy đủ pipeline/export, N10−L10: -0.046233640 [-0.132388239; +0.051280342] s/source. Relative delta -0.001700135 [-0.005199474; +0.002293571] là tỷ lệ, không phần trăm.
Per-arm mean/CI: N10 +25.205699932 [+24.784034028; +25.633755102], L10 +25.251933572 [+24.829148905; +25.681388436] s/source. Assembly, model load và worker wall báo riêng trong result.

N10 vẫn trả overhead encode carry như implementation pilot; không diễn giải đây là bỏ toàn bộ encode để đo speedup. Carry OFF/ON là contrast đã chọn trước scale.

L10 ghi decoded chunks trong vùng wall_s ở cả pilot/scale; N10 không ghi các chunk đó. Delta runtime bao gồm chênh I/O của đường chạy đã khóa, không tách riêng effect chi phí conditioning. Không trừ I/O hoặc tính CI điều chỉnh. [Source và flags đủ cohort](../../outputs/v29/provenance/k7a_runtime_scope_reading.json).

CI là paired source-bootstrap pointwise; chưa hiệu chuẩn coverage có điều kiện sau pilot continuation hoặc family-wise trên các K/OR endpoints. Không có human listening, validated robotic detector hoặc natural-song generality. Test 60 v29 giữ đóng, F8 trống; không mở V0/V1 hay thay AudioSR cost gate.

Aggregate `tietietie/sc203-v26-k7-owner-aggregate-r1` COMPLETE cùng owner, submission commit `10ed7761c90d767e2cabfd09687dc16ed9eccf99`. Receipt kiểm 27 output hashes, 25 result file pins, đủ 64 score receipts và mười block 1.000 FAD draw IDs. Không transport hoặc tính metric/bootstrap cục bộ. Result SHA256 `c7637edc5241baf74b1e7d22874635149eb94da9d4056c9203b01a7b11c1779e`. [Receipt](../../outputs/v29/provenance/k7_scale_verdict_verified.json), [result](../../outputs/v25/jobs/v26-k7-owner-aggregate-r1/collected/k7-owner-aggregate/result.json).
