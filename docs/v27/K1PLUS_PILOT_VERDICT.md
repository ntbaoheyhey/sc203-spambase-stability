# K1+ pilot — tiếp tục lên 64 nguồn

**Đã kiểm:** aggregate private `aajayagh/sc203-v26-k1plus-aggregate-pilot-r1` COMPLETE, đủ 16 nguồn pilot đã khóa, không thiếu primary, cùng evaluator binding. Quyết định Kaggle: `SCALE_TO_64`, verdict `INCONCLUSIVE_PILOT`, `confirmatory_WIN=false`. Prereg giữ nguyên; S_on là fix chính đã định trước. Không chọn lại S_fix từ kết quả.

| Contrast / vùng | Raw ΔPQ [CI95] | Raw ΔViSQOL [CI95] |
|---|---|---|
| S_on−S_off, tail 20 s–hết common support | +0,2662 [0,1816; 0,3529] | +0,2252 [0,1628; 0,2918] |
| S_on−S_off, whole | +0,0885 [0,0604; 0,1173] | +0,0750 [0,0552; 0,0957] |
| S_fix−S_off, tail, contrast cơ chế | +0,2394 [0,1586; 0,3220] | +0,1618 [0,1086; 0,2147] |

Sensitivity aligned của S_on−S_off ở tail: ΔPQ +0,2632 [0,1781; 0,3498], ΔViSQOL +0,2249 [0,1627; 0,2909]. Head raw gần 0; tất cả số chính lấy từ aggregate Kaggle, bootstrap ghép cặp theo nguồn, 10.000 draws, seed 20261117. Không thay raw gate bằng aligned.

Whole raw ΔMel-SSIM +0,03903 [0,03217; 0,04590]; raw ΔKL −0,0001680 [−0,0003265; −0,00004228]. Pilot FAD chỉ là point estimate; chưa có CI FAD scale nên chưa kết luận mọi whole-clip non-inferiority gate đã đạt.

Runtime pipeline ghi trong trace, giữ first-call warmup, tách model setup: S_on 6,1485 s/source [5,4952; 7,0366], S_off 11,3953 [11,1110; 11,6816]. Paired delta −5,2469 s [−6,0185; −4,1707]; relative delta −45,58% [−51,95%; −36,26%]. S_fix gồm S_off đã đo cộng restitch/export; không gọi restitch là inference miễn phí. Worker inference wall 242,294 s; aggregate wall 198,036 s CPU.

**Hành động:** stage đúng 48 nguồn còn lại của cohort64 đã khóa, ba parts ×16; chỉ launch GPU sau stage COMPLETE, package commit và quota thật còn đủ. WIN cần kết quả64 cùng mọi whole-clip NI CI, gồm cohort FAD. Long proxy90s chưa scored; kết quả single30s này không chứng minh full-song tự nhiên. K7 còn chờ long-proxy diagnostics theo prereg.

Bằng chứng: [pilot decision](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/pilot-decision.json), [runtime](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/inference-runtime.json), [result](../../outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/result.json). Result SHA256 `38b7dfbd5893fbbcb96a77ecafd070ca9f0528852560ae9adad36e9ccfe524f0`. 30 output hashes local PASS; position-candidates 10,7 MB giữ remote với SHA trong manifest, không phải dữ liệu quyết định mới được tính trên Mac.
