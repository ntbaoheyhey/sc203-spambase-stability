# K2 scale — peak scaling thắng theo prereg trên confirmation56

Đã đối chiếu lại 2026-11-18T10:29:25.822444+00:00: **WIN** cho peak−hard trên 56 nguồn TRAIN ngoài selection8, từ cohort64 đã khóa. Cả hai primary whole PQ và ViSQOL có CI95 trên0; cả năm CI-bound whole noninferiority gates PASS. Raw quyết định, aligned chỉ sensitivity và cũng WIN. Đây là gain nhỏ trong một cấu hình SonicMaster, không phải cải thiện cảm nhận hoặc giảm robotic đã validated.

## Cohort và phép so sánh

Selection8 trong pilot chọn peak bằng rule cố định; không chọn lại từ confirmation8 hoặc scale. Xác nhận56 là confirmation8 cộng48 nguồn mới, không bao gồm selection8; all64 chỉ mô tả. Source-bootstrap ghép cặp10000 draws, seed20261117, OR giữa hai endpoint superiority theo prereg; CI pointwise, không nhận thêm multiplicity control. Common support1320960 mẫu, raw/aligned cùng source draws. Peak scaling dùng chung gain stereo y/max(1,peak(abs(y))), baseline hard clamp±1; EXACT FP32 single-pass/stitch=fix, Euler10/guidance1/seed0. Carry factorial chỉ diagnostic. [Prereg](../v26/prereg/K2.md).

| Metric whole, peak−hard | Raw delta [CI95] | Aligned delta [CI95] | Gate whole |
|---|---|---|---|
| PQ | +0.008421821 [+0.004246652; +0.012658242] | +0.008367104 [+0.004181837; +0.012626095] | PASS: lower ≥ −0,05 |
| ViSQOL | +0.003301656 [+0.001601818; +0.005266608] | +0.003308226 [+0.001611702; +0.005282014] | PASS: lower ≥ −0,02 |
| Mel-SSIM | +0.001025767 [+0.000498606; +0.001679411] | +0.001025845 [+0.000498654; +0.001679466] | PASS: lower ≥ −0,005 |
| KL | -0.000002254 [-0.000005924; -0.000000005] | -0.000002248 [-0.000005918; +0.000000006] | PASS: upper ≤ +0,05 |
| FAD | +0.000005069 [-0.004776638; +0.005459695] | +0.000362457 [-0.004315625; +0.005809741] | PASS: upper ≤ +0,02 |

Tất cả scalar endpoints có n56, không missing source. FAD là hiệu hai cohort distances trên whole CLAP, không mean per-clip: raw candidate 0.358955644, baseline 0.358950575; CI cắt0, không superiority. FAD finite-sample bias chưa loại. Bốn pilot scorer position/decision và12 scale scorers dùng vùng chung theo ruling v28b; profile nguồn giữ trong registry, không chấm lại pilot. Một parity source không bound systematic scorer-version error toàn cohort.

Runtime pipeline peak 5.555084611s/source, hard 5.529393756s/source. Paired delta +0.025690855 [+0.012568213; +0.039273866]s; relative delta +0.004532877 [+0.002226359; +0.006873313] (tỷ lệ, không phần trăm). Có tăng thời gian nhỏ, không speedup claim. Model setup ghi riêng; worker-wall không được dùng thay inference per-source.

## Bằng chứng và giới hạn

Aggregate `aajayagh/sc203-v26-k2-owner-aggregate-r1` COMPLETE trên chính owner aajayagh, không embedding/data transport. Submission commit `72f696df246e62a98738759fd34a9ce1ba9c2652`; result SHA256 `beb55f13fdece219745ad3b792303a874dd5f3c04e71b32b3a7f1072ad99a5cf`. Receipt độc lập kiểm 53 output hashes, 51 result metadata pins, cohort/source order/exclusion/estimator/settings và10 FAD blocks×1000 draws. Một PNG phase2048 không thu về được ghi riêng, không thay việc kiểm metadata bắt buộc. Không metric/bootstrap chạy trên Mac. [Receipt](../../outputs/v29/provenance/k2_scale_verdict_verified.json), [result](../../outputs/v25/jobs/v26-k2-owner-aggregate-r1/collected/heldout-owner-aggregate/result.json).

WIN là rule thống kê đã prereg, không chứng minh hard clamp là nguyên nhân của mọi artifact hoặc rằng gain nghe được. Không dùng E3/E5 như validated crackle labels; không human listening, không tune test. K2 không mở F8, không mở lại v29 test60, V0/V1 hoặc separator search. K1+ và K5 giữ verdict riêng; chưa có same-defect generality từ AudioSR.
