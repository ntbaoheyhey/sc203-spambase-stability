# H1 — PR5 thắng baseline; strict stopping thêm vào PR5 đồng nhất cấu trúc

Hoàn tất trên64 nguồn TRAIN tái dùng ngày20/11/2026 giờViệt Nam. **PR5−baseline: WIN** theo primary raw và aligned sensitivity, đủ hai tail endpoints cùng năm whole NI. **PR5+K1+−PR5: NULL_STRUCTURAL_IDENTICAL_PLAN**. Hai kết luận trả lời hai câu hỏi riêng của [prereg](prereg/H1.md). Không lựa chọn thêm arm sau outcome.

## Kết quả PR5 so baseline

Mỗi ô là mean delta [CI95] theo64 nguồn,10000 paired source-bootstrap draws/seed20261119. Positive tốt hơn với PQ/ViSQOL/Mel-SSIM; negative tốt hơn với KL/FAD. FAD là cohort difference, không per-source FAD.

| Endpoint | Raw | Aligned sensitivity |
|---|---|---|
| Tail PQ | +0.250546 [+0.183708; +0.327760] | +0.247770 [+0.178558; +0.326652] |
| Tail ViSQOL | +0.196547 [+0.162861; +0.232092] | +0.196759 [+0.163021; +0.232287] |
| Whole PQ | +0.083437 [+0.061233; +0.109112] | +0.080965 [+0.056976; +0.107509] |
| Whole ViSQOL | +0.060384 [+0.049648; +0.071656] | +0.060325 [+0.049595; +0.071534] |
| Whole Mel-SSIM | +0.039538 [+0.034033; +0.045174] | +0.039734 [+0.034207; +0.045375] |
| Whole raw-unit KL | -0.000073 [-0.000110; -0.000040] | -0.000072 [-0.000110; -0.000039] |
| Whole FAD | -0.001353 [-0.008967; +0.005101] | -0.000583 [-0.008296; +0.005832] |

Năm whole gates đềuPASS theo margins khóa: ViSQOL−0.02, PQ−0.05, Mel-SSIM−0.005, KL+0.05, FAD+0.02. FAD CI cắt0 nên chỉ NI, chưa superiority. Missing records rỗng; mọi required endpoint/runtime đủ64 và FAD đủ10000draws. WIN là quy tắc metric, không human preference hoặc FWER.

## Vì sao incremental là structural NULL

Exact PR5 head `cdf43061f2474e54ec91bd0b4903eb3e5d15a229` dùng chunk1320960/stride880640. Input1323000 vẫn cần starts[0,880640]; strict native-coverage stop giữ chính hai starts này. P5K1 alias nguyên waveform/record P5 trên64 nguồn, delta0/CI[0,0] là identity đại số, không bootstrap giả hoặc equivalence test. Không suy identity ở mọi độ dài. [Proof cấu trúc](../../outputs/v30/provenance/h1_structural64_verified.json).

## K1+ nominal so PR5: contrast mô tả đã khóa

| Endpoint | Raw | Aligned sensitivity |
|---|---|---|
| Tail PQ | +0.056507 [+0.014000; +0.108347] | +0.057962 [+0.015114; +0.109268] |
| Tail ViSQOL | +0.024073 [+0.007869; +0.042346] | +0.024016 [+0.007855; +0.042224] |
| Whole PQ | +0.018666 [+0.004475; +0.035568] | +0.018952 [+0.004319; +0.036474] |
| Whole ViSQOL | +0.009501 [+0.003827; +0.015984] | +0.010135 [+0.004533; +0.016481] |
| Whole FAD | -0.003865 [-0.008253; +0.000276] | -0.003781 [-0.008586; +0.000639] |

Các tail CI trên nghiêng K1+ nominal trong common prefix; đây không phải gain của việc áp thêm K1+ lên PR5, và prereg không cấp WIN riêng cho contrast mô tả này. PR5 trả đủ1323000 samples; score chung1320960 loại2040 mẫu cuối mà K1+ không có valid output. Không chọn policy cuối hoặc nhận fidelity toàn input từ bảng này.

## Runtime và provenance

| Contrast | Seconds/source [CI95] |
|---|---|
| PR5−baseline | +0.548976 [+0.036904; +1.167875] |
| K1+ nominal−PR5 | -5.782721 [-6.064398; -5.553739] |

Đây là timing mô tả các đường triển khai: PR5 giữ final unused carry và export; hardware baseline lịch sử không được pin trong inference result. Không nhận hardware-matched speedup hoặc effect riêng clock/carry. Source-bootstrap có điều kiện trên seed/checkpoint/settings; TRAIN đã xem và CIs pointwise.

Result SHA256 `ff2e1b05e3b2d56f4590c60fc6a3643ac403141669bc994be0a69b731ac5b6d4`; ref `aajayagh/sc203-v30-h1-aggregate-r1`; submission commit `7c2c55137d4cabf45d642051f9ca63d717e21071`. [Proof6output hashes](../../outputs/v30/provenance/v30-h1-aggregate-r1_verified.json), [bảng đầy đủ](results/H1_AGGREGATE.md), [result gốc](../../outputs/v25/jobs/v30-h1-aggregate-r1/collected/h1-aggregate/result.json), [missing](../../outputs/v25/jobs/v30-h1-aggregate-r1/collected/h1-aggregate/missing.json). Số được chép/làm tròn từ Kaggle; không metric/bootstrap/verdict recompute trên Mac. Bảng S_on−S_off của H1 dùng seed20261119, không thay receipt K1+ seed20261117.

[H7](H7_REPORT.md) đã COMPLETE_SECONDARY trên64, cả12 đối chiếu dấu cùng H1 raw PQ/ViSQOL; không sửa primary hoặc kết luận cảm nhận. Localisation test60 vẫn ưu tiên1, MethodB sau verdict test60; F8 trống, readiness NOT_READY_FOR_TARGET_SUBMISSION.
