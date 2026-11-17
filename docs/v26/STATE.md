2026-11-17T17:25:57.710824+00:00 — v28a; HEAD 92dfa4c858 đã push; STOP hiện tại không có.
Mục tiêu: paper A*/A hoặc Q1/Q2 bằng paired TRAIN evidence; Phase A/C1–C9 DONE; chưa K WIN.
Ưu tiên v28a: verdict K6 oracle trước K5/K2; profile decision có đúng một fixture một nguồn pilot.
K6 p0/p1/p2 COMPLETE đã thu; p3 RUNNING. K5 aggregate COMPLETE đã thu; viết verdict sau K6 theo v28a.
K2 p0/p1 RUNNING; p2/p3 và bốn K3 r2 PREPARED có explicit hold; không submit lại active refs.
K1+ inference64 COMPLETE; scale p0-p0/p0-p1 RUNNING; 10 shard PREPARED giữ khóa trước parity PASS.
K1+ long-proxy COMPLETE/hash PASS. V0 p1 đã thu, p2 COMPLETE đang thu; p0/p3 còn RUNNING.
Dispatcher duy nhất 10177/caffeinate10178; remedy collector thiếu wall_s, runtime unknown; không hủy/rerun job.
Auto-wake sc203-v28-phi-n-m-i-t-th-c ACTIVE/15 phút; prompt đã thêm REQUEST_v28a.md; không tạo trùng.
K7 đóng băng tới long-proxy đã chấm VÀ verdict scale K1+; ưu tiên FAD CI trên cùng owner.
M1 frozen DONE_WITH_GAPS/0 adopted, receipt đã push; W4/export COMPLETE; M2 đóng, R2 PDF5 trang đã kiểm.
A: AGR24 import/hash, ba claim chưa đủ nguồn; AGR25 yêu cầu đúng một vòng sửa, chưa dùng chọn generality.
DRIFT Goal: paper bằng cơ chế, source CI, NI/runtime và kết quả âm.
DRIFT Current: K6 verdict, profile decision v28a; cùng v28 §5 và correction v28a.
DRIFT Action: thu terminal, chuẩn bị aggregate/fixture và đóng M2; không đi trước gate K7.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v26/prepare_pilot_aggregate.py k6` sau p3 COMPLETE/hash PASS.
2. `.qa/v15-remote/bin/python scripts/v28/prepare_decision_profile_parity.py --reuse-scored-job v26-k1plus-decision-parity-r1 --attempt 2` chỉ nếu r1 ERROR/đã thu; tái dùng score, không rerun metric.
3. `.qa/v15-remote/bin/python scripts/v28/prepare_v0_aggregate.py` sau đủ bốn scorer COMPLETE/hash PASS; V0 không đổi.
