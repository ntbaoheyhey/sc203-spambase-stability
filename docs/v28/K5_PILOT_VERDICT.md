# K5 — verdict pilot: INCONCLUSIVE_PILOT

Đã kiểm 2026-11-17T18:16:20.841171+00:00: aggregate private `lquangnhtt/sc203-v26-k5-aggregate-pilot-r1` COMPLETE; 31 output hashes khớp manifest. Mọi metric/bootstrap/runtime lấy từ Kaggle; Mac chỉ đọc, hash và định dạng bảng.

**INCONCLUSIVE_PILOT / SCALE_TO_64**, chọn R10 bằng first8 theo ViSQOL rồi PQ. Confirmation8 có ΔViSQOL dương rất nhỏ, CI cắt0, và ΔPQ âm với CI dưới0. Quy tắc đã khóa vẫn cho scale khi một primary point dương; không sửa gate sau số liệu, không gọi đây là gain xác nhận hoặc WIN.

[Prereg](../v26/prereg/K5.md), [decision](../../outputs/v25/jobs/v26-k5-aggregate-pilot-r1/collected/pilot-aggregate/pilot-decision.json), [result](../../outputs/v25/jobs/v26-k5-aggregate-pilot-r1/collected/pilot-aggregate/result.json), [runtime](../../outputs/v25/jobs/v26-k5-aggregate-pilot-r1/collected/pilot-aggregate/inference-runtime.json).

## Whole raw, selection và confirmation giữ riêng

Delta so U10; source-bootstrap percentile CI95, 10.000 paired draws, seed20261117. Không gộp selection thành confirmation.

| Tập | Arm | ΔViSQOL [CI95] | ΔPQ [CI95] |
|---|---|---|---|
| Selection8 | T10 | -0.001019 [-0.006412; +0.002936] | -0.001249 [-0.007376; +0.005867] |
| Selection8 | R10 | -0.000590 [-0.009697; +0.008011] | +0.002680 [-0.003884; +0.009387] |
| Confirmation8 | T10 | -0.001883 [-0.008254; +0.002082] | -0.002545 [-0.005789; +0.000312] |
| Confirmation8 | R10 | +0.000318 [-0.005002; +0.004154] | -0.004269 [-0.007709; -0.001485] |
| All16 mô tả | T10 | -0.001451 [-0.005539; +0.001766] | -0.001897 [-0.005399; +0.001987] |
| All16 mô tả | R10 | -0.000136 [-0.005316; +0.004681] | -0.000795 [-0.004685; +0.003339] |

## Raw/aligned all16 mô tả

Bảng dưới dùng whole common support; aligned không thay primary raw hoặc gate confirmation. Các contrast matched-guidance được giữ để tránh quy tác động đổi guidance cho reference.

| Contrast | Alignment | ΔViSQOL [CI95] | ΔPQ [CI95] |
|---|---|---|---|
| T10-U10 | raw | -0.001451 [-0.005539; +0.001766] | -0.001897 [-0.005399; +0.001987] |
| T10-U10 | aligned | -0.001797 [-0.006508; +0.001797] | -0.002142 [-0.006085; +0.002031] |
| R10-U10 | raw | -0.000136 [-0.005316; +0.004681] | -0.000795 [-0.004685; +0.003339] |
| R10-U10 | aligned | -0.000454 [-0.005821; +0.004480] | -0.000592 [-0.004512; +0.003531] |

Nguồn bảng: [PQ](../../outputs/v25/jobs/v26-k5-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-pq.jsonl), [ViSQOL](../../outputs/v25/jobs/v26-k5-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-visqol.jsonl). Các metric phụ, stereo, vị trí và FAD point nằm trong cùng thư mục; không dùng exploratory candidate rows để đổi cohort hoặc gate. FAD pilot chỉ point mô tả.

## Runtime và giới hạn

| Contrast | Δ giây/source [CI95] |
|---|---|
| T10-U10 | +0.020650 [+0.008313; +0.032505] |
| R10-U10 | +0.050985 [+0.033350; +0.067996] |

Worker inference wall_s=238.60412343900003; model load riêng theo worker=[7.522172275000003, 7.518448379000006]. Scope ghi trong receipt: pipeline gồm reference/policy/export, giữ first-call warmup. Không dùng chênh quota toàn account làm runtime riêng cho job.

Giữ R10 với U10 và cohort64 đã khóa; scale xác nhận trên 56 nguồn ngoài first8 selection, all64 chỉ mô tả. Cần raw primary CI>0 cùng whole NI cho ViSQOL/PQ/Mel-SSIM/KL/FAD và runtime trước WIN. K5 không tự có ngoại lệ cho profile decision đang FAIL; chuẩn bị stage/inference độc lập không giải phóng scorer hoặc thay evaluator/source binding. Không tăng NFE hoặc đổi lưới theo outcome.
