2026-11-17T15:41:05.649986+00:00 — v28; HEAD trước commit 6a9b1ff791; resume chủ động, STOP hiện vắng.
Mục tiêu: paper A*/A hoặc Q1/Q2 bằng TRAIN paired evidence; Phase A/C1–C9 DONE; chưa K WIN.
K1+: inference đủ 64 nguồn/hash PASS; pilot SCALE_TO_64; scale scoring chưa đủ.
V0: inference diagnostic 8 COMPLETE/hash PASS; scorer p0/p1 RUNNING; chưa GO/KILL.
Auto-wake sc203-v28-phi-n-m-i-t-th-c ACTIVE/15 phút, đúng chat; không tạo lịch trùng.
Dispatcher duy nhất 69316/caffeinate 69318; .qa/v28/cpu_dispatch.log; chỉ xử lý CPU admission.
ACTIVE aajayagh: aajayagh/sc203-v26-k2-score-pilot-p0-r1; aajayagh/sc203-v26-k3-score-pilot-p0-r1; aajayagh/sc203-v26-k6-score-oracle-pilot-p1-r1; aajayagh/sc203-v26-k6-score-oracle-pilot-p2-r1; aajayagh/sc203-v26-k6-score-oracle-pilot-p3-r1.
ACTIVE lquangnhtt: lquangnhtt/sc203-v26-k5-score-pilot-p1-r1; lquangnhtt/sc203-v26-k5-score-pilot-p2-r1; lquangnhtt/sc203-v26-k5-score-pilot-p3-r1; lquangnhtt/sc203-v28-v0-score-diagnostic-p0-r1; lquangnhtt/sc203-v28-v0-score-diagnostic-p1-r1.
PREPARED GPU admission (worker CPU giữ nguyên): aajayagh/sc203-v26-k1plus-score-long-proxy-r1; aajayagh/sc203-v26-k1plus-score-scale-p0-p0-r1; lquangnhtt/sc203-v28-v0-score-diagnostic-p2-r1.
Route/quota/absence: outputs/v28/provenance/score_session_route.json; phải poll/collect ba GPU-admitted jobs thủ công.
R2 cập nhật inference/V0 design, PDF 4 trang chính + 1 phụ lục; PAPER_DECISION là khung chưa chốt.
A: AGR20 chưa output; AGR21 kiểm phần V0 mới của R2 đã giao qua AG_REQUESTS; D1–D3 đóng.
M1 chưa freeze; first wake sau 16:59Z 17/11 chạy .qa/v25j/scripts/freeze_m1_v25l.py; F8 trống.
DRIFT Goal: paper bằng cơ chế, source CI, NI/runtime và kết quả âm.
DRIFT Current: mở slot cho scorer đã khóa và cập nhật R2; trong §5, không đổi science/gate.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v25/job.py submit outputs/v25/jobs/v26-k1plus-score-long-proxy-r1` sau commit exact package.
2. `.qa/v15-remote/bin/python scripts/v25/job.py submit outputs/v25/jobs/v26-k1plus-score-scale-p0-p0-r1` sau quota/capacity readback.
3. `.qa/v15-remote/bin/python scripts/v25/job.py submit outputs/v25/jobs/v28-v0-score-diagnostic-p2-r1` sau quota/capacity readback.
