2026-11-18T05:23:06.204136+00:00 — v29 staging TRAIN; GitHub 696bbf1edb đã kiểm; PR4 draft.
Mục tiêu ưu tiên: định vị separator/VAE/restoration path; K-track chạy nền.
STOP W/root không tồn tại; disk trên 50 GB; dispatcher 43272/caffeinate 43275, reload sau commit.
Automation sc203-v28-phi-n-m-i-t-th-c ACTIVE mỗi 15 phút; giữ nguyên lịch/chat.
K1+/K5 score 64/64; hai owner aggregate RUNNING; chưa scale verdict.
K2 p3 COMPLETE đã thu, cần kiểm hash; p2 RUNNING, chưa đủ 16 để chọn arm.
K3 p0-r2 full-only/p1/p2 RUNNING; p3 PREPARED; common pooled INCOMPLETE.
TRAIN24 và test60 bất biến; audit 192 nguồn/960 version records PASS.
Stage lquangnhtt/sc203-v29-train-stage-r1 PREPARED, commit trước admission.
Chưa separator outcome; SCNet digest phải được commit sau stage, trước inference.
Test60=48 vocal+12 no-vocal chỉ localisation; ngoài 60 không chạm, F8 trống, không WIN/tune.
S=W1 EXACT FP32 SkipChunk single chunk; V0 KILL; K7/generality giữ gate.
A: AGR37/38 P0 pending; AGR36 P2; AGR34/35 closed 1/1, không giao lại.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT: review/commit stage và adapter TRAIN theo prereg; empirical floor không bound stem bias.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v28/reload_cpu_dispatcher.py --receipt outputs/v28/provenance/dispatcher_v29_queue.json --reason v29_TRAIN_priority` sau commit.
2. `.qa/v15-remote/bin/python scripts/v28/verify_decision_collections.py` kiểm K mới thu.
3. `cat outputs/v29/provenance/separator_sources/scnet/SCNet.py outputs/v29/provenance/separator_sources/roformer/model_utils_reference.py` hoàn thiện adapters.
