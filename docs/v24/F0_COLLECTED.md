# Thu kết quả F0 đã gửi — đóng băng hướng FGD/DFT

Đọc trực tiếp trạng thái Kaggle ngày 2026-11-14T05:32:29.110381+00:00; mỗi job được poll đúng một lần trong phiên.

| Job | Trạng thái đã kiểm | Kết quả được phép kết luận |
|---|---|---|
| cementtttt/sc203-f0-bound-mount-checks | COMPLETE | 8 kiểm tra, 0 lỗi; gate_calls=0, metric_calls=0. Đây là kiểm tra mount, không phải kết quả chất lượng. |
| sirvesta128/sc203-v23-fixed-o13 | COMPLETE | COMPLETE_DISJOINT_BLEND_REQUESTS; 378 records; GPU=0; thời gian job báo 5924.614 s. Không phải gate F0. |
| sirvesta128/sc203-v20-dft-f0-gate-v23-20261110 | CANCEL_ACKNOWLEDGED | Không có gate result; log hiện tại rỗng. |
| sirvesta128/sc203-v20-fgd-f0-gate-v23-20261110 | CANCEL_ACKNOWLEDGED | Không có gate result; log hiện tại rỗng. |

ΔMel-SSIM so với Cv (kèm CI), ΔViSQOL và F0.2: **chưa có**, do hai gate không hoàn tất. Không suy pass/fail từ trạng thái hủy. Không suy nguyên nhân hủy hoặc người hủy từ API này. Không recover hoặc gửi job FGD/DFT/F0/F1 mới.

Kết quả JSON, log nhỏ, input/output SHA256 và trạng thái nằm trong outputs/v24/jobs/*/manifest.json. start/end và CPU-hours để null khi API chưa cung cấp; không tự điền bằng thời điểm poll.
