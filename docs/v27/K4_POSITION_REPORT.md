# K4 — microscope vị trí trên archived TRAIN16

**Đã kiểm:** `lquangnhtt/sc203-v26-k4-aggregate-r1` COMPLETE, 29 output hashes local PASS. Verdict đã khóa: **INCONCLUSIVE — khám phá cần xác nhận trên nguồn mới**, không phải WIN/KILL của một fix. S là output archived với cấu hình cũ; không đổi nhãn thành official-loop hoặc EXACT-v26.

| Đại lượng S−Cv | Raw mean [CI95] | Aligned mean [CI95] |
|---|---|---|
| Whole ViSQOL | −0,14258 [−0,23660; −0,05948] | −0,14110 [−0,23464; −0,05838] |
| Whole PQ | −0,03673 [−0,10221; 0,01518] | −0,03445 [−0,09903; 0,01710] |
| Tail ViSQOL | −0,15160 [−0,25216; −0,06293] | −0,15185 [−0,25237; −0,06340] |
| MSE phase: boundary64−middle64, modulo2048 | −0,0004690 [−0,0019809; 0,0006180] | +0,0001782 [−0,0005076; 0,0007345] |

Các CI là percentile source-bootstrap 10.000 draws, seed 20261117; 16 nguồn, pointwise chưa hiệu chỉnh đa kiểm định. Contrast phase định trước chưa có CI tách 0; không diễn giải thành bằng chứng không có mọi lỗi biên. Whole/tail ViSQOL thấp hơn Cv là chênh lệch archived, chưa định vị nguyên nhân và chưa phải hiệu ứng của một bản sửa.

Aggregate giữ 70.200 scalar rows, 13.940 interaction rows và 1.086 hàng candidate có CI pointwise không cắt 0. Các hàng này phụ thuộc nhau qua cửa sổ/metric/alignment; **không gọi là 1.086 phát hiện độc lập**. Giữ toàn bộ danh sách để kiểm cơ chế; không mở K mới chỉ vì một CI có dấu.

ViSQOL native 1 s/0,5 s/block là NA theo prereg; context10s không phải native window. Mel-SSIM block NA do thiếu time bins. PQ/CLAP native ngắn chỉ khám phá. FAD vị trí là set-level point, không phải score mỗi clip và không có CI xác nhận ở K4. Raw và aligned luôn giữ song song.

![Native 1 s, exploratory](../../outputs/v25/jobs/v26-k4-aggregate-r1/collected/k4-aggregate/native1s.png)
![Context 10 s, exploratory](../../outputs/v25/jobs/v26-k4-aggregate-r1/collected/k4-aggregate/context10s.png)
![Phase 2048, exploratory](../../outputs/v25/jobs/v26-k4-aggregate-r1/collected/k4-aggregate/phase2048.png)

Runtime aggregate 227,326 s CPU; không chạy inference mới. [Result](../../outputs/v25/jobs/v26-k4-aggregate-r1/collected/k4-aggregate/result.json), [candidate rows](../../outputs/v25/jobs/v26-k4-aggregate-r1/collected/k4-aggregate/position-candidates.jsonl), [phase summary](../../outputs/v25/jobs/v26-k4-aggregate-r1/collected/k4-aggregate/phase-summary.json). Result SHA256 `870c3be1eae79918a0525986743cf7cc35aecf35839a74185ca601fdcc38ce7e`.
