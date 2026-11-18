2026-11-18T05:10:47.024128+00:00 — v29 đang học/khóa cohort; HEAD b2c68c22fd đã push; PR4 draft.
Mục tiêu ưu tiên: định vị separator/VAE/transformer; K-track chạy nền.
STOP W/root không tồn tại; disk trên50GB; một dispatcher43272/caffeinate43275.
Automation sc203-v28-phi-n-m-i-t-th-c ACTIVE15phút đúng chat, đã đọc lại; không lịch mới.
Đã kiểm GitHub87bfef5c2f; K1+/K5 score64/64, chưa scale verdict.
K1+ owner aggregate PREPARED; K5 owner aggregate RUNNING theo exact-ref readback v29.
K2 score8/16; p2/p3 RUNNING, không chọn arm trước đủ16.
K3 p0-r2 full-only/p1/p2 RUNNING; p3 PREPARED, common pooled INCOMPLETE.
TRAIN24 và test60 đã khóa metadata/hash; audit192 nguồn/960 version records PASS, chưa separator.
Learning L1–L4 và PREREG_LOCALISATION đã viết trước compute; shortlist chưa được TRAIN chọn.
Test60=48 vocal+12 no-vocal chỉ localisation; ngoài60 không chạm, F8 trống, không WIN/tune.
S=W1 EXACT FP32 SkipChunk single chunk; V0 KILL; K7/generality giữ gate.
A: AGR37/38 P0 pending; AGR36 P2; AGR34/35 closed1/1, không giao lại.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT: khóa prereg/commit rồi stage TRAIN cùng owner; empirical floor không bound true-stem bias.
NEXT_ACTIONS:
1. `cat docs/v29/REQUEST_v29.md docs/v29/LEARNING_v29.md docs/v29/PREREG_LOCALISATION.md` trước compute.
2. `.qa/v15-remote/bin/python scripts/v28/verify_decision_collections.py` kiểm K nền/aggregate đủ cohort.
3. `cat /Users/bao/Documents/ChatGPT/sc203-ag-v26/OUTBOX_AG.md` nhập/kiểm AGR37/38 khi giao.
