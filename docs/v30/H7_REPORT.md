# H7 — Zimtohrli secondary hoàn tất trên TRAIN64

**COMPLETE_SECONDARY**, kiểm ngày20/11/2026 giờ Việt Nam. Đủ64 nguồn, không missing records. Ba contrast ở cả whole và tail có CI95 theo chiều improvement dương; cả12 đối chiếu dấu với H1 raw PQ/ViSQOL là `CONCORDANT_SIGN`. Đây là đồng thuận mô tả giữa metrics, không thêm WIN hoặc thay verdict K/H1. [Prereg](prereg/H7.md), [bảng đầy đủ](results/H7_AGGREGATE.md).

| Candidate − comparator | Whole improvement [CI95] | Tail improvement [CI95] |
|---|---|---|
| K1+ nominal − baseline | +0.001399737 [+0.001168377; +0.001655835] | +0.003772866 [+0.003084526; +0.004534082] |
| PR5 − baseline | +0.001219427 [+0.000990706; +0.001473573] | +0.003409334 [+0.002734561; +0.004144394] |
| K1+ nominal − PR5 | +0.000180310 [+0.000102565; +0.000267276] | +0.000363531 [+0.000176408; +0.000588490] |

Improvement = d(C,comparator)−d(C,candidate), nên dương là distance giảm. Các số sao chép/làm tròn từ aggregate Kaggle, không tính lại trên Mac. Mean theo64 nguồn, paired source-bootstrap10000/seed20261119, cùng source draws với H1. Common support1320960; whole[0,1320960), tail[882000,1320960). Cả ba contrast và hai vùng giữ nguyên, không chọn endpoint sau outcome.

So K1+ nominal với PR5 là contrast mô tả đã khóa; nó không đo gain khi áp strict stopping lên PR5. H1 đã chứng minh PR5+K1+ và PR5 cùng plan ở input30s. Support chung bỏ2040 mẫu cuối nguồn, nên bảng này không xác nhận fidelity toàn input. Không suy độ lớn distance thành MOS, preference hoặc mức giảm robotic.

Metric dùng pyohrli0.2.1/source commit `bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94`, stereo RMS, resample48kHz, full_scale_sine_db78.3 và internal energy matching/DTW đúng prereg. Vì có matching nội bộ, đây không là sensitivity theo raw clock dù bảng concordance đọc H1 raw. Validation codec trên corpus nhỏ không xác nhận restoration/vocal validity ở SC203; TRAIN đã xem và CI pointwise, không FWER.

Bốn shard16 nguồn và environment-r2 đã verified; environment-r1 ERROR giữ nguyên. Aggregate `hoangan269/sc203-v30-h7-aggregate-r1` được submit sau commit `b63ed535af8a260f7706fad5ba7ab0dd600a4b5d` và fullH1 proof, không inference mới. Result SHA256 `aed324327227163a1000db446831c09d4cb1e71135b582e39ca88bb60748889f`. [Proof](../../outputs/v30/provenance/v30-h7-aggregate-r1_verified.json), [result](../../outputs/v25/jobs/v30-h7-aggregate-r1/collected/h7-aggregate/result.json), [concordance12](../../outputs/v25/jobs/v30-h7-aggregate-r1/collected/h7-aggregate/concordance.json), [missing](../../outputs/v25/jobs/v30-h7-aggregate-r1/collected/h7-aggregate/missing.json), [render receipt](../../outputs/v30/provenance/h7_report_rendered.json).

Localisation test60 vẫn ưu tiên1; H7 không mở MethodB/F8 hoặc thay readiness. Không official test hoặc listening.
