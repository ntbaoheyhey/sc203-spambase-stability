2026-11-17T16:01:30.612381+00:00 — v28; cabd81c32d đã push; K7b prereg và synthetic fixture mới PREPARED, chưa chạy.
Mục tiêu: paper A*/A hoặc Q1/Q2 bằng TRAIN paired evidence; Phase A/C1–C9 DONE; chưa K WIN.
K1+: inference64/hash PASS; pilot SCALE_TO_64; scale scoring chưa đủ. K4 exploratory INCONCLUSIVE.
V0: diagnostic8 inference COMPLETE/hash PASS; p0/p1 CPU RUNNING, p2 GPU admission RUNNING; p3 PREPARED; chưa GO/KILL.
Auto-wake sc203-v28-phi-n-m-i-t-th-c ACTIVE/15 phút, đúng chat; các lịch SC203 cũ PAUSED.
Dispatcher duy nhất 82165/caffeinate 82167; K7 prefix đã nạp; receipt dispatcher_k7_queue.json.
ACTIVE aajayagh CPU: aajayagh/sc203-v26-k2-score-pilot-p0-r1; aajayagh/sc203-v26-k3-score-pilot-p0-r1; aajayagh/sc203-v26-k6-score-oracle-pilot-p1-r1; aajayagh/sc203-v26-k6-score-oracle-pilot-p2-r1; aajayagh/sc203-v26-k6-score-oracle-pilot-p3-r1.
ACTIVE lquangnhtt CPU: lquangnhtt/sc203-v26-k5-score-pilot-p1-r1; lquangnhtt/sc203-v26-k5-score-pilot-p2-r1; lquangnhtt/sc203-v26-k5-score-pilot-p3-r1; lquangnhtt/sc203-v28-v0-score-diagnostic-p0-r1; lquangnhtt/sc203-v28-v0-score-diagnostic-p1-r1.
GPU admission cần poll/collect thủ công: aajayagh/sc203-v26-k1plus-score-long-proxy-r1 QUEUED; aajayagh/sc203-v26-k1plus-score-scale-p0-p0-r1 QUEUED; lquangnhtt/sc203-v28-v0-score-diagnostic-p2-r1 RUNNING.
API receipt: outputs/v28/provenance/resume_live_20261117T1552Z.json; không submit/cancel trong reconcile.
R2 prior art đã kiểm nguồn/PDF: 4 trang chính + 1 phụ lục; không quality verdict mới; PAPER_DECISION còn là khung.
A: AGR20/AGR21 nhập/hash/3 claims mỗi file; đóng ở facts tự kiểm; D1–D3 đóng, không còn request mở.
M1 chưa freeze: first wake sau 16:59Z 17/11 dùng helper hiện có; F8 trống.
DRIFT Goal: paper bằng cơ chế, source CI, NI/runtime và kết quả âm.
DRIFT Current: K7b matched controls + fixtures Kaggle cho phần latent còn thiếu, thuộc v28 §5/K7; K1+/V scorer giữ nguyên.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v25/job.py status outputs/v25/jobs/v26-k7-latent-tests-r1` sau dispatcher submit package đã commit; không submit song song.
2. `.qa/v15-remote/bin/python scripts/v25/job.py status outputs/v25/jobs/v26-k1plus-score-long-proxy-r1` — collect khi terminal; đủ gate mới khóa K7.
3. `.qa/v15-remote/bin/python scripts/v26/prepare_pilot_aggregate.py k5` khi bốn parts đã thu/hash PASS; K6/K2/K3/V0 dùng factory tương ứng.
