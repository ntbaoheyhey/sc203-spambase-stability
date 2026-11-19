2026-11-19T06:51:39.194748+00:00 — v30/v29b; localisation ưu tiên1, H1 dùng slot còn trống.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT mục tiêu v30: audit stopping policy + generality; H1/H3/F8 chưa đủ nên NOT_READY_FOR_TARGET_SUBMISSION.
STOP root/W vắng; disk115GiB; dispatcher25192/caffeinate cùng process tree; automation cũ15 phút ACTIVE.
Test60 cố định48 vocal+12 no_vocal; X/C/Cv/V/S; support1320960; không tune/chọn/WIN, F8 trống.
Native vocal giữ nguyên, acc=mixture−vocal; resum NOT_APPLICABLE_IDENTITY; native TRAIN FAIL giữ phụ lục.
HTDemucs/SCNet test60 COMPLETE/verified; Mel r1 ERROR metadata, Mel r2 RUNNING; không resubmit r1.
Scorer v29 khóa4c781f4644, chưa prepare; cần sealed index3 inference trước30 core+60 supplement.
Bootstrap v29 10000/seed20261118; raw CI/≥2/3/veto nguyên trạng, aligned same-direction theo mean.
H1 prereg/codebf8cb86c11; bốn packages535e27830f. p0 COMPLETE/verified16, p1 live, p2/p3 PREPARED.
H1 PR5/P5K1 identical plan trên1323000; alias không là numerical quality verdict hoặc generality ở độ dài khác.
H1 scorer/aggregate AST-reviewed;16 shards/full64/seed20261119; chuẩn bị sau commit code/proof.
Giữ K1+/K2/K3/K5/K7a/K7b verdict, V0/K6 KILL và AudioSR cũ park; không mở lại.
A: AGR47 kiểm3/4/5, C1 duy nhất đã giao; sau đó D4-C1→D6→D7→D9→D10→D8→D5; không đợi A.
Learning L6 đã đọc Holm/null bootstrap; L4/L5 đang đọc primary. B chỉ sau verdict test60.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v29/verify_localisation_job.py v29-test-melband-kj-r2` khi COMPLETE chưa có proof.
2. `.qa/v15-remote/bin/python scripts/v29/index_test_separations.py --htdemucs v29-test-htdemucs-r1 --scnet-small v29-test-scnet-small-r1 --melband-kj v29-test-melband-kj-r2` sau verify, commit index rồi prepare90.
3. `.qa/v15-remote/bin/python scripts/v30/prepare_h1_score.py --part 0` sau commit code/proof; chuẩn bịp00–p03 trước, tiếp theo khi từng inference COMPLETE/verified.
