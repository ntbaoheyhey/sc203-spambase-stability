2026-11-19T06:31:12.371383+00:00 — v30/v29b; HTDemucs/SCNet test60 COMPLETE/verified; Mel r2 RUNNING.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT mục tiêu v30: audit chunk + generality; chỉ dùng tài nguyên còn trống.
Đọc WAKE_READS, STATE trước wake/compute/báo số; v30 hủy stop lịch sử, chỉ xét STOP hiện tại.
Cả3 separator native vocal; acc=mixture−vocal; resum NOT_APPLICABLE_IDENTITY; native FAIL giữ phụ lục.
TRAIN1592523: DC denormalization hỗ trợ bằng evidence, không xác nhận clipping C; không loại nguồn test.
Test60 khóa48 vocal+12 no_vocal; X/C/Cv/V/S; support1320960; không tune/chọn/WIN; F8 trống.
Scorer/aggregate đã khóa4c781f4644; cùng draws10000/seed20261118, raw CI/≥2/3/veto giữ nguyên.
Alignment same-direction dùng mean dấu dương; hợp đồng docs/v29/LOCALISATION_IMPLEMENTATION.md.
Scorer chưa prepare; chờ sealed index3 inference rồi30 core +60 supplement,6 bundles/full aggregate.
Mel r1 ERROR metadata tuple/list; r2 remedy đã commit f9dd3be671, không resubmit r1.
Automation cùng ID/15 phút ACTIVE; dispatcher17735/caffeinate17736; pool riêng xem docs/KAGGLE_POOL.md.
STOP root/W vắng; disk116GiB; quota thật do dispatcher đọc trước GPU; giữ5 legacy dirty files.
K1+/K2/K3/K5/K7a/K7b hoàn tất; V0/K6 KILL; AudioSR cũ park. Readiness NOT_READY_FOR_TARGET_SUBMISSION.
v30 H1 đang đọc exact PR5; chưa prereg/H compute. B chỉ sau verdict test60.
A: AGR47; D6→D7→D9→D10→D8→D5. AGR43-C1/D4 đang kiểm, không đợi A.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v29/verify_localisation_job.py v29-test-melband-kj-r2` khi COMPLETE chưa có receipt.
2. `.qa/v15-remote/bin/python scripts/v29/index_test_separations.py --htdemucs v29-test-htdemucs-r1 --scnet-small v29-test-scnet-small-r1 --melband-kj v29-test-melband-kj-r2` sau verify, commit index.
3. `.qa/v15-remote/bin/python scripts/v29/prepare_localisation_score.py --kind core --part 0` sau index commit; lần lượt prepare/commit đủ90 shards.
