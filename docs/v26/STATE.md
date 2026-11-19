2026-11-19T10:04:37.906979+00:00 — tiếp tục v30/v29b theo tin người dùng; localisation ưu tiên1.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT mục tiêu v30: audit stopping policy + generality; NOT_READY_FOR_TARGET_SUBMISSION.
STOP root/W vắng; disk≥50GB; dispatcher77438/caffeinate77440 duy nhất; automation cũ15phút ACTIVE.
Exactref audit10:02UTC:26refs, không duplicate/manual submit; GitHub87bfef5c2f xác nhận.
Test60 cố định48vocal+12no_vocal/sáu nhóm/X-C-Cv-V-S/support1320960; F8 trống.
Native vocal giữ; residual acc; resum NOT_APPLICABLE_IDENTITY; nativeFAIL bảo toàn.
Ba inference test60 verified;90scorepackages committed; không prepare lại.
Core verified0/30; supplement verified52/60; chưa full-cohort verdict.
Core10RUNNING/20PREPARED; sáu bundle chỉ khi đủ15proof/block; aggregate cần90proof+sáu bundle.
H1 structural64 NULL_IDENTICAL_PLAN; quality14/16verified; aggregate giữ full64.
H2-G COMPLETE; H2-Q inference16×6verified; scores0/24verified.
H5 COMPLETE:4target claims qua Holm6; composite WIN FWER chưa xác lập; K không đổi.
H6 DRAFT_G3_FREEZE_F8_PENDING; official execution cấm; MethodB sau verdict test60.
H7 environment-r2 verified; scores1/4verified; aggregate sau H1 đầy đủ.
A:D6/D9/D7/D10-C1 đóng1/1; D8/D5 đã kiểm3claims và giao C1 theo thứ tựD8→D5.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v29/prepare_localisation_aggregate.py bundle --kind supplement --block 0` khi đủ15proof committed.
2. `.qa/v15-remote/bin/python scripts/v30/verify_h1_job.py v30-h1-score-p14-r1` khi COMPLETE/end_utc/output đủ; tiếp prepare_h1_aggregate.py sau16proof.
3. `.qa/v15-remote/bin/python scripts/v30/verify_h7.py v30-h7-score-p0-r1` khi thu đủ; tiếp H3/H4 prereg/code.
