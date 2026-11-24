# K5 scale — WIN theo gate đã khóa, hiệu ứng nhỏ

Đã kiểm ngày 2026-11-18T06:06:38.968145+00:00: exact ref `lquangnhtt/sc203-v26-k5-owner-aggregate-r1` COMPLETE; 53 local output hashes và 51 metadata pins trong result PASS. Verdict gốc **WIN**, raw quyết định; aligned sensitivity cũng WIN. Một plot phase2048 giữ trên Kaggle theo collector metadata-only, không tuyên bố kiểm hash plot cục bộ.

R10 đã được chọn trên selection8 của pilot; xác nhận trên đúng56 nguồn TRAIN ngoài selection8, gồm confirm8 cũ và48 nguồn scale. Giữ U10 baseline, 10 Euler NFE, EXACT FP32 single-pass/SkipChunk, mode VAE, guidance1/seed0. Không chọn lại T10/R10 sau scale. [Prereg](../v26/prereg/K5.md).

| R10−U10, whole | Raw: mean [CI95] | Aligned: mean [CI95] |
|---|---:|---:|
| visqol | +0.003278766 [+0.001168030; +0.005522116] | +0.003260102 [+0.001148661; +0.005489936] |
| pq | +0.000511323 [-0.001978128; +0.003138721] | -0.000336468 [-0.002813754; +0.002314602] |
| mel_ssim | +0.000301129 [+0.000045561; +0.000597130] | +0.000367233 [+0.000102252; +0.000667155] |
| kl | +0.000002284 [-0.000004683; +0.000008885] | +0.000002185 [-0.000004760; +0.000008731] |
| FAD cohort | +0.003457225 [+0.000042735; +0.006936562] | +0.003783110 [+0.000217077; +0.008078146] |

CI95 theo nguồn, 10.000 draws, seed20261117; FAD là chênh lệch hai cohort, không trung bình FAD từng clip. Cùng owner lquangnhtt, không embedding transport. Không gộp cửa sổ thành nguồn hoặc dùng all64 để thay tập xác nhận.

ViSQOL raw CI hoàn toàn dương nên đạt một trong hai endpoint superiority đã prereg; PQ CI cắt0. Cả năm CI-bound non-inferiority PASS theo margins ViSQOL−0,02, PQ−0,05, Mel-SSIM−0,005, KL+0,05, FAD+0,02. FAD tăng, CI dương: distributional distance xấu đi dù mức tăng vẫn trong margin cho phép. WIN là nhãn quyết định của contract, không có nghĩa mọi metric cùng tốt lên hoặc mức gain đã có ý nghĩa cảm nhận. Quy tắc OR của hai endpoint và CI pointwise được giữ nguyên, không tuyên bố kiểm soát multiplicity bổ sung.

Runtime R10−U10: +0.039770706 [+0.028565042; +0.050153054] s/source. Mean R10 5.485786961 s và U10 5.446016255 s. Cùng10 NFE nhưng R10 không cho speedup; model setup được lưu riêng, inference/export và first-call effects giữ như contract.

Kết luận hiện hành: có một K WIN được xác nhận đúng cohort/gate, effect rất nhỏ. Chưa chứng minh giảm robotic vocal, generality model khác hoặc chất lượng full-song tự nhiên. Mục tiêu venue A*/A hoặc Q1/Q2 vẫn cần bằng chứng rộng hơn. Có thể lập nghiên cứu generality sau gate K WIN; chưa chạy model khác. K7 vẫn phụ thuộc verdict scale K1+ và long-proxy, không mở chỉ vì K5 WIN. V0 KILL và giới hạn v29 giữ nguyên.

Result SHA256 `c80162f5087dad42be874c1728346bdabf8da525ac9f3069b40b313902203875`. [Result gốc](../../outputs/v25/jobs/v26-k5-owner-aggregate-r1/collected/heldout-owner-aggregate/result.json), [receipt kiểm độc lập](../../outputs/v28/provenance/k5_scale_verdict_verified.json).
