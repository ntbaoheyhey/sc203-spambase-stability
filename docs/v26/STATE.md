2026-11-17T17:16:33.469908+00:00 — v28a; STOP hiện tại không có; HEAD local/remote 2a3e410f44 đã đối chiếu.
Mục tiêu: paper A*/A hoặc Q1/Q2 bằng paired TRAIN evidence; Phase A/C1–C9 DONE; chưa K WIN.
Ưu tiên v28a: verdict K6 oracle trước K5/K2; profile decision có đúng một fixture một nguồn pilot.
K6 p0/p1/p2 COMPLETE đã thu; p3 RUNNING. K5 cả bốn parts COMPLETE đã thu; aggregate đang chuẩn bị.
K2 p0/p1 RUNNING; p2/p3 và bốn K3 r2 PREPARED có explicit hold; không submit lại active refs.
K1+ inference64 COMPLETE; scale p0-p0/p0-p1 RUNNING; 10 shard PREPARED giữ khóa trước parity PASS.
K1+ long-proxy COMPLETE đang thu. V0 bốn scorer RUNNING; thiết kế/gate giữ nguyên.
Dispatcher duy nhất 10177/caffeinate10178; remedy collector thiếu wall_s, runtime unknown; không hủy/rerun job.
Auto-wake sc203-v28-phi-n-m-i-t-th-c ACTIVE/15 phút; prompt đã thêm REQUEST_v28a.md; không tạo trùng.
K7 đóng băng tới long-proxy đã chấm VÀ verdict scale K1+; ưu tiên FAD CI trên cùng owner.
M1 frozen DONE_WITH_GAPS/0 adopted; freeze receipt đã push. W4 COMPLETE/export metadata có receipt; M2 còn cập nhật.
A: AGR23 đóng sau một vòng; file AGR24 đã xuất hiện, sẽ import/hash và kiểm ba claim.
DRIFT Goal: paper bằng cơ chế, source CI, NI/runtime và kết quả âm.
DRIFT Current: K6 verdict, profile decision v28a; cùng v28 §5 và correction v28a.
DRIFT Action: thu terminal, chuẩn bị aggregate/fixture và đóng M2; không đi trước gate K7.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v26/prepare_pilot_aggregate.py k6` sau p3 COMPLETE/hash PASS.
2. `.qa/v15-remote/bin/python scripts/v25/job.py status outputs/v25/jobs/v26-k1plus-decision-parity-r1` sau exact commit/dispatcher submit.
3. `.qa/v15-remote/bin/python scripts/v28/apply_decision_profile.py` chỉ sau fixture PASS (helper sẽ được viết).
