2026-11-19T06:12:14.683125+00:00 — v30 nhận; stage test60 COMPLETE/verified; chuẩn bị inference.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT mục tiêu v30: audit chunk + generality; chỉ dùng tài nguyên còn trống.
Đọc WAKE_READS (v29b + v30), STATE trước wake/compute/báo số; resume ngay.
Cả3 separator giữ native vocal; acc=mixture−vocal, resum NOT_APPLICABLE_IDENTITY.
Native FAIL giữ phụ lục; TRAIN1592523 DC-offset, clipping C không được xác nhận.
Test60 khóa48 vocal+12 no-vocal; X/C/Cv/V/S; support1320960, không tune/loại nguồn.
Bootstrap10000/seed20261118; ≥2/3, veto, alignment/metric gates giữ nguyên.
F8 trống, test ngoài60 không chạm; không nghe; compute chỉ Kaggle.
K1+/K2/K3/K5/K7a/K7b hoàn tất; V0/K6 KILL; AudioSR cũ park.
H1 trước H2/H3/H4; H5/H6/H7 sau learning/prereg; chưa outcome H.
A: AGR47 ưu tiên; D6→D7→D9→D10→D8→D5; AGR43-C1/D4 sẽ nhập/kiểm3 claims.
Automation cùng ID/15 phút ACTIVE, đã thêm v30; một dispatcher5525/caffeinate5527.
STOP root/W vắng; disk116GiB; quota aajayagh14.135h lúc06:11UTC, đọc lại trước submit.
Readiness NOT_READY_FOR_TARGET_SUBMISSION; giữ5 legacy dirty files.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v29/prepare_test_separation.py melband_kj` rồi htdemucs/scnet_small; commit packages.
2. `.qa/v15-remote/bin/python scripts/v29/verify_localisation_job.py v29-test-melband-kj-r1` khi COMPLETE; tương tự2 model.
3. `.qa/v15-remote/bin/python scripts/v29/prepare_localisation_score.py --kind core --part 0` sau đủ3 inference verified; hoàn thiện aggregate trước outcome.
