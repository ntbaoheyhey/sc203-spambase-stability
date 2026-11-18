# K3 scale — NULL theo full/last3 đã khóa

Đã kiểm 2026-11-18T13:01:18.039856+00:00: **NULL** cho Z646−B645 trên confirmation56 TRAIN, loại selection8. Raw full/last3 quyết định; aligned chỉ sensitivity. Verdict lấy nguyên từ aggregate Kaggle đã kiểm, không tính lại trên Mac. Common pooled vẫn **INCOMPLETE_COMMON_AGGREGATION**; đây là phần diagnostic chưa tổng hợp được, không phải kết quả âm hoặc verdict common.

PQ primary có CI cắt 0, ViSQOL primary có CI âm; không endpoint nào đạt superiority dương. NULL là không đạt WIN, không là equivalence hoặc chứng minh effect bằng 0. Whole FAD và raw last3 Mel-SSIM cải thiện ở các bảng dưới là evidence phụ, không thay endpoint/gate sau outcome.

Selection8 đã chọn right-pad8 zero Z646; không chọn lại reflect theo confirmation. Primary full1323000/last3 giữ nguyên; baseline B645 có shortfall2040, common support1320960 là diagnostic riêng. EXACT FP32, Euler10/guidance1/seed0/mode-VAE; source-bootstrap ghép cặp10000 draws, seed20261117. Confirmation56 gồm confirmation8 pilot và48 nguồn scale, all64 chỉ mô tả. [Prereg](../v26/prereg/K3.md), [pilot](K3_PILOT_VERDICT.md).

| Vùng | Metric | Raw delta [CI95] | n raw | Aligned delta [CI95] | n aligned |
|---|---|---|---:|---|---:|
| last3 | pq | +0.015462543 [-0.013532146; +0.045534429] | 56 | +0.006453616 [-0.021489357; +0.036223650] | 56 |
| last3 | visqol | -0.003309075 [-0.006048500; -0.000541434] | 56 | -0.002699210 [-0.006418458; +0.001198701] | 37 |
| last3 | mel_ssim | +0.005598011 [+0.003966942; +0.006974723] | 56 | +0.005344984 [+0.003711548; +0.006763356] | 56 |
| last3 | kl | +0.000018085 [-0.000041645; +0.000111583] | 56 | +0.000014575 [-0.000041008; +0.000105450] | 56 |
| whole | pq | -0.005291598 [-0.011075645; +0.001036706] | 56 | -0.004536791 [-0.010178501; +0.001675211] | 56 |
| whole | visqol | +0.000589259 [-0.000529536; +0.001914740] | 56 | +0.000747735 [-0.000367548; +0.002089814] | 56 |
| whole | mel_ssim | +0.000110855 [-0.000731649; +0.000595156] | 56 | +0.000095429 [-0.000746238; +0.000581122] | 56 |
| whole | kl | +0.000025589 [-0.000005034; +0.000083889] | 56 | +0.000025739 [-0.000004738; +0.000083940] | 56 |

| Whole FAD | Delta [CI95] | n |
|---|---|---:|
| raw | -0.011747278 [-0.017495391; -0.005008712] | 56 |
| aligned | -0.010567874 [-0.016696738; -0.004137262] | 56 |

Gate raw từ result: `fully_observed_scale_did_not_meet_WIN`; endpoint superiority được result ghi `không có`. Whole NI: visqol=PASS; pq=PASS; mel_ssim=PASS; kl=PASS; fad=PASS.
Aligned sensitivity: **INCONCLUSIVE**. Cửa sổ aligned last3 bị rút dưới3s giữ ViSQOL NA; không pad/chấm lại hoặc thay raw decision. Mỗi metric báo n riêng, không lấp NA bằng0. FAD là hiệu cohort distances dùng cùng source draws, không mean per-source; không loại finite-sample bias.

Runtime đầy đủ pipeline/export, Z646−B645: +0.002047516 [-0.014488471; +0.016800656] s/source. Relative delta +0.000398133 [-0.002413478; +0.002952614] là tỷ lệ, không phần trăm. Per-arm mean/CI: Z646 +5.508365001 [+5.423858060; +5.597459816], B645 +5.506317485 [+5.422865910; +5.595416692] s/source; model load và worker wall báo riêng.

Aggregate `aajayagh/sc203-v26-k3-owner-aggregate-r1` COMPLETE cùng owner, submission commit `d58c033742cfcbaf4d2333a5aa0fed6f5c66c156`. Receipt kiểm 53 output hashes và 51 result metadata pins, đủ mười block1000 FAD draws, cohort/order/exclusion/gate/evaluator. Không transport hoặc bootstrap/metric cục bộ. Result SHA256 `5b7bfa089240d86693c7db198965e6384bc6e44c9ec19e6c10412dce4a9c86d0`. [Receipt](../../outputs/v29/provenance/k3_scale_verdict_verified.json), [result](../../outputs/v25/jobs/v26-k3-owner-aggregate-r1/collected/heldout-owner-aggregate/result.json).

Common p0-r1 giữ nguyên; một remedy chỉ chấm full còn thiếu từ COMPLETE mounts. Common pooled không có CI/FAD aggregate do ERROR output cũ không mount được. Các output common riêng giữ làm bằng chứng; không recompute, transport, subset verdict hoặc nói đã hoàn tất mọi diagnostic. [Ruling trước release](../v28/K3_MOUNT_REMEDY_v28b.md).

CI là paired source-bootstrap pointwise theo prereg, chưa hiệu chuẩn có điều kiện qua pilot hoặc đồng thời trên nhiều K/OR endpoints. Kết luận chỉ cho can thiệp và pipeline ghim; không chứng minh padding tái tạo true tail, sửa robotic hoặc cải thiện cảm nhận. Upstream PR5 đã nêu shortfall/clock geometry; không nhận phần đó là phát hiện mới. Test60 v29 vẫn đóng, F8 trống; không nghe bằng người hoặc chọn lại cohort/gate.

Raw last3 đủ điều kiện thực thi ≥3 s trong contract; đây chưa là validation cảm nhận ở độ dài đó. Miền độ dài upstream và giới hạn diễn giải được ghi tại [Learning L10](LEARNING_v29.md). Không đổi scorer/gate hoặc chấm lại.
