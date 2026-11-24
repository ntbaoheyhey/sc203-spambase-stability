# H5 — phụ lục sáu target claims hoàn tất

**COMPLETE_H5_TARGET_HOLM**; đủ12endpoints,10.000draws/seed20261117, NumPy2.1.3. Phân tích hồi cứu, không đổi verdict K hoặc kiểm soát toàn lịch sử pilot/selection. [Prereg](prereg/H5.md), [receipt](../../outputs/v30/provenance/h5_verified.json), [result](../../outputs/v25/jobs/v30-h5-holm-r1/collected/h5-holm/result.json).

| K | n | Verdict gốc | p PQ | p ViSQOL | p claim (OR/Bonferroni2) | p Holm6 | H5 target |
|---|---:|---|---:|---:|---:|---:|---|
| K1+ | 64 | WIN | 0.00009999 | 0.00009999 | 0.00019998 | 0.00119988 | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K2 | 56 | WIN | 0.00009999 | 0.00009999 | 0.00019998 | 0.00119988 | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K3 | 56 | NULL | 0.14788521 | 0.98660134 | 0.29577042 | 0.59154085 | NOT_REJECTED |
| K5 | 56 | WIN | 0.34246575 | 0.00079992 | 0.00159984 | 0.00639936 | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K7a | 56 | WIN | 0.00579942 | 0.17598240 | 0.01159884 | 0.03479652 | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K7b | 56 | NULL | 0.98710129 | 0.99900010 | 1.00000000 | 1.00000000 | NOT_REJECTED |

K1+/K2/K5/K7a giữ evidence target-superiority trong họ này; K3/K7b NOT_REJECTED, không là equivalence. K2/K5/K7a effect vẫn nhỏ; p không là effect size hoặc perceptual relevance. Các endpoint có0exceedances được ghi p=1/10001, không p=0 và không suy p thật nhỏ hơn resolution. Bootstrap-t xấp xỉ và chiều một phía đã khóa trước H5; khác percentile CI gốc, không đảo CI thành p.

**COMPOSITE_WIN_FWER_NOT_ESTABLISHED**: whole NI/FAD giữ CI/gate gốc, chưa có phép kiểm điều chỉnh cho toàn quyết định WIN. Không gọi bốn hàng này là WIN mới hoặc “đã kiểm soát mọi đa so sánh”. K3 vẫn raw/full/last3, common thiếu giữ nguyên; K7 giữ mean9windows/source, không windows-as-n.

Result SHA256 `e1b54821b76b9a179136130f86aa000c3bb2867655e9cd48de32ab28c11bcf27`;4output hashes đã kiểm. Payload chỉ scalar TRAIN đã có; không waveform/inference/metric/embedding mới. Toàn bộ delta/bootstrap/Holm trên Kaggle; bảng này chỉ format các số đã thu.
