2026-11-18T06:17:02.053925+00:00 — v29 selection COMPLETE/verified; GitHub HEAD7f74e94716 đã kiểm.
Ưu tiên localisation separator/VAE/restoration; K-track tiếp tục nền.
STOP W/root vắng; disk trên 50 GB; dispatcher75371/caffeinate75373 duy nhất.
Automation15 phút ACTIVE, cùng chat; không tạo lịch/ref trùng.
V29: SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT; chỉ Mel PASS.
Selection r2 đủ hashes/settings/cohort; test60 đóng, chưa localisation contrasts.
Mel worker COMPLETE24 nhưng platform CANCEL_ACKNOWLEDGED giữ nguyên; không rerun.
K1+ score64/64, aajayagh/sc203-v26-k1plus-owner-aggregate-r1 RUNNING.
K5 owner aggregate COMPLETE: WIN confirm56, effect nhỏ; FAD tăng trong NI.
K2 pilot COMPLETE: chọn peak, INCONCLUSIVE_PILOT / SCALE_TO_64; ba stage PREPARED.
K3 p0/p2-r2 full đã kiểm; p1/p3-r2 RUNNING; common pooled INCOMPLETE.
V0/K6 KILL, K4 exploratory và long proxy INCONCLUSIVE; K7 còn gate K1+.
Test60 bất biến, F8 trống; không tune/WIN/test ngoài60 hoặc human listening.
A: AGR37-C1/38-C1 P0,36-C1 P2 chưa giao; AGR33/34/35 closed1/1.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
NEXT_ACTIONS:
1. `git add -- docs/v29/LOCALISATION_REPORT.md outputs/v25/jobs/v26-k2-stage-scale-p0-r1 outputs/v25/jobs/v26-k2-stage-scale-p1-r1 outputs/v25/jobs/v26-k2-stage-scale-p2-r1` cùng evidence đã kiểm rồi commit.
2. `.qa/v15-remote/bin/python scripts/v26/prepare_heldout_inference.py k2 0` khi stage0 COMPLETE/verified.
3. `.qa/v15-remote/bin/python scripts/v28/verify_decision_collections.py` rồi aggregate K3 khi đủ full16.
