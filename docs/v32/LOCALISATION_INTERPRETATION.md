# Test60 — không xác định được tầng trội

Verdict đã khóa: **SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE**. [Report đầy đủ](../v29/LOCALISATION_REPORT.md) và [kiểm metadata của C1](../../outputs/v32/provenance/localisation_full_reviewed.json) dựa trên aggregate đủ60 nguồn,90 score proofs và sáu bundles; result SHA256 `c9dbfd6bdccf774ddad86a7b87c58cd4fc85174c8edd2e0f69f2f9be240378c8`, report commit `cbbefac055`.

A là distance Sep(Cv)−Sep(C), B là Sep(S)−Sep(Cv); F=max(TRAIN consistency, cross-separator C distances). Các số bên dưới là mean raw whole trên48 vocal; không pooling separator. Chỉ chép/làm tròn kết quả đã tính trên Kaggle.

| Separator | A | B | F | Paired A−B [CI95] |
|---|---|---|---|---|
| htdemucs | 0.705261 | 0.698353 | 0.261980 | 0.006908 [-0.058019; 0.071671] |
| scnet_small | 0.702619 | 0.706700 | 0.249606 | -0.004081 [-0.073589; 0.064432] |
| melband_kj | 0.723319 | 0.701127 | 0.265634 | 0.022192 [-0.042752; 0.085700] |

Cả A−F và B−F có CI dưới>0 ở cả ba model/raw-aligned, nhưng CI paired A−B đều chứa0. Do đó không có model nào đạt geometry dominance, và không có hướng nào đạt rule≥2/3. Tên umbrella không có nghĩa sàn separator quá cao là nguyên nhân ở lần này; subreason NO_DOMINANT_STAGE mới mô tả điểm không đạt. Không thay geometry gate bằng một metric có hướng thuận lợi sau outcome.

Primary đủ48/48 ở cả ba model và hai modes,10000 finite draws, seed20261118; region missing records=0. Bảng37.632 hàng vẫn có1196 hàng available-values và1126 hàng NA không có nguồn finite, trong các bảng mô tả mở rộng; cần đọc lý do và counts từng hàng; không được gọi toàn bộ metrics đầy đủ chỉ vì primary đủ. Mỗi hàng giữ counts/missing IDs trong report.

Đây không là equivalence giữa hai path, không chứng minh cả hai là nguyên nhân độc lập, và không cho phép quy lỗi cho riêng VAE hoặc transformer. Giữ native TRAIN FAIL, residual identity không là stem accuracy, nhãn tự động, pseudo-reference/shared separator bias và CI pointwise. Test60 không dùng chọn/tune hoặc WIN; F8 trống. C2 sở hữu Method B với prereg mù; C4 sở hữu baseline/harness; C3 tái tính độc lập từ output gốc.
