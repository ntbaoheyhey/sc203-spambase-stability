# K6 — verdict pilot: KILL

Đã kiểm 2026-11-17T18:16:20.841171+00:00: aggregate private `aajayagh/sc203-v26-k6-aggregate-oracle-pilot-r1` COMPLETE; 31 output hashes khớp manifest. Mọi metric/bootstrap/runtime lấy từ Kaggle; Mac chỉ đọc, hash và định dạng bảng.

**KILL** oracle headroom theo gate cố định: trên confirmation8, cả oracle_g1 và oracle_g2 đều dưới ΔViSQOL +0,05 và ΔPQ +0,10 so zero_g1. Không chạy input-ref/self-ref hoặc scale K6. First8 chọn oracle_g1 theo ViSQOL rồi PQ; lựa chọn đó không thay điều kiện phải kiểm cả hai guidance trên confirm8.

[Prereg](../v26/prereg/K6.md), [decision](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/pilot-decision.json), [result](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/result.json), [runtime](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/inference-runtime.json).

## Whole raw, selection và confirmation giữ riêng

Delta so zero_g1; source-bootstrap percentile CI95, 10.000 paired draws, seed20261117. Không gộp selection thành confirmation.

| Tập | Arm | ΔViSQOL [CI95] | ΔPQ [CI95] |
|---|---|---|---|
| Selection8 | oracle_g1 | +0.000907 [-0.001555; +0.003528] | -0.004212 [-0.011638; +0.002086] |
| Selection8 | oracle_g2 | -0.108460 [-0.213817; -0.022236] | -0.056470 [-0.145338; +0.012009] |
| Confirmation8 | oracle_g1 | +0.004671 [-0.001977; +0.012879] | -0.003978 [-0.012743; +0.002190] |
| Confirmation8 | oracle_g2 | -0.058908 [-0.123208; -0.001822] | -0.042068 [-0.064858; -0.020596] |
| All16 mô tả | oracle_g1 | +0.002789 [-0.000830; +0.007345] | -0.004095 [-0.009781; +0.000625] |
| All16 mô tả | oracle_g2 | -0.083684 [-0.146345; -0.031100] | -0.049269 [-0.095540; -0.012210] |

## Raw/aligned all16 mô tả

Bảng dưới dùng whole common support; aligned không thay primary raw hoặc gate confirmation. Các contrast matched-guidance được giữ để tránh quy tác động đổi guidance cho reference.

| Contrast | Alignment | ΔViSQOL [CI95] | ΔPQ [CI95] |
|---|---|---|---|
| oracle_g1-zero_g1 | raw | +0.002789 [-0.000830; +0.007345] | -0.004095 [-0.009781; +0.000625] |
| oracle_g1-zero_g1 | aligned | +0.002997 [-0.000899; +0.008104] | -0.006209 [-0.013476; -0.000080] |
| oracle_g2-zero_g1 | raw | -0.083684 [-0.146345; -0.031100] | -0.049269 [-0.095540; -0.012210] |
| oracle_g2-zero_g1 | aligned | -0.082368 [-0.145288; -0.029391] | -0.041560 [-0.087519; +0.004119] |
| zero_g2-zero_g1 | raw | -0.088651 [-0.153049; -0.035702] | -0.031711 [-0.085303; +0.012426] |
| zero_g2-zero_g1 | aligned | -0.087444 [-0.152485; -0.033935] | -0.028597 [-0.076922; +0.013955] |
| oracle_g2-zero_g2 | raw | +0.004967 [-0.004503; +0.014918] | -0.017558 [-0.039765; -0.001046] |
| oracle_g2-zero_g2 | aligned | +0.005076 [-0.005086; +0.015595] | -0.012963 [-0.035162; +0.002474] |

Nguồn bảng: [PQ](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/contrasts-pq.jsonl), [ViSQOL](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/contrasts-visqol.jsonl). Các metric phụ, stereo, vị trí và FAD point nằm trong cùng thư mục; không dùng exploratory candidate rows để đổi cohort hoặc gate. FAD pilot chỉ point mô tả.

## Runtime và giới hạn

| Contrast | Δ giây/source [CI95] |
|---|---|
| oracle_g1-zero_g1 | +0.593022 [+0.556849; +0.624270] |
| oracle_g2-zero_g1 | +2.122622 [+2.045056; +2.204227] |
| zero_g2-zero_g1 | +1.509454 [+1.452289; +1.569265] |
| oracle_g2-zero_g2 | +0.613168 [+0.569292; +0.656120] |

Worker inference wall_s=311.60538338499987; model load riêng theo worker=[7.875554697000098, 7.876406842000051]. Scope ghi trong receipt: pipeline gồm reference/policy/export, giữ first-call warmup. Không dùng chênh quota toàn account làm runtime riêng cho job.

Oracle ở đây là clean first10s encoded riêng: một điều kiện tham chiếu sạch cụ thể, chưa chứng minh là upper bound của mọi cách conditioning hoặc crop latent đúng training. Zero-reference cũng có trong training dropout; thiếu gain không chứng minh implementation bị lỗi. Không clean reference trên test, không retrain. Hai guidance/controls đã prereg; không thử guidance mới sau KILL. Kết quả âm được giữ trong audit và paper decision.
