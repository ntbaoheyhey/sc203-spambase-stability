2026-11-18T06:40:49.945914+00:00 — K2 scale tiếp tục; v29 test60 giữ đóng.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
V29: SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT; chỉ Mel PASS.
Test60 đóng; không localisation contrasts; F8 trống, V0 KILL không mở lại.
K1+ scale WIN64 verified; K5 WIN confirm56, gain nhỏ/FAD tăng trong NI.
K2 p0/p1 inference COMPLETE; 114 output hashes, bốn identity checks PASS.
K2 aajayagh/sc203-v26-k2-inference-scale-p2-r1 SUBMITTED; không ref trùng.
Tám scorer K2 scale p0/p1 decision PREPARED; dispatcher nhận sau commit.
K3 aajayagh/sc203-v26-k3-score-pilot-p3-r2 RUNNING; full16 mới aggregate.
Common p0 K3 bất biến; pooled common INCOMPLETE, không recompute/transport.
K7 đã đủ scale/long prerequisite; đang ghim guard và kiểm owner/quota.
STOP root/W vắng, disk>50GB, dispatcher75371/caffeinate75373, automation15 phút giữ nguyên.
A: corrections36/37/38 chưa giao; AGR39 generality breadth đang giao.
K6/V0 KILL; K4/long proxy INCONCLUSIVE; Phase A/M1/M2 đóng.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v25/job.py status outputs/v25/jobs/v26-k2-inference-scale-p2-r1` rồi collect khi terminal, kiểm hashes/registry.
2. `.qa/v15-remote/bin/python scripts/v28/verify_decision_collections.py` sau dispatcher thu K3 p3.
3. `.qa/v15-remote/bin/python scripts/v26/prepare_boundary_aggregate.py k3 --score-attempt 2 --ruling outputs/v28/provenance/decision_parity_v28b_ruling.json` khi đủ full16; commit trước submit.
