2026-11-19T05:53:02.406548+00:00 — tiếp tục theo REQUEST_v29b; đã backup STATE drift chưa commit.
DRIFT mục tiêu v29: định vị lỗi bằng tách vocal
DRIFT hiện tại: mở residual mode theo ruling trước test; test60 chưa chạy.
DRIFT phạm vi: v29b §3 — receipt selection, diagnostic1592523, test60.
Đọc mỗi wake/compaction/trước compute: docs/v29/WAKE_READS.md và toàn bộ danh sách trong đó.
Cả3 separator giữ native vocal; acc=mixture−vocal; native FAIL giữ riêng.
TRAIN gates khác PASS; f_s sao chép p95 đã có, không rerun screen.
Cohort60/list/hash, ngưỡng khoa học, metric/bootstrap10000 seed20261118 không đổi.
Không loại nguồn; F8 trống, test ngoài60 không chạm; không nghe audio.
Diagnostic1592523 dùng output Kaggle có sẵn; native3 stems riêng NOT_SAVED.
K1+/K2/K3/K5/K7a/K7b đã có verdict, không mở lại compute; V0/K6 KILL.
AudioSR park; GPU ưu tiên localisation; max2GPU/5CPU mỗi owner gồm QUEUED.
Bản đọc nội bộ đã kiểm; readiness NOT_READY_FOR_TARGET_SUBMISSION.
A: AGR43-C1 đã giao; D4 mới, sẽ import/hash/kiểm3 claims, tối đa1 correction.
STOP root/W vắng; disk>=50GB; khôi phục dispatcher duy nhất với caffeinate.
Automation cùng ID/15 phút ACTIVE, thêm v29b; không tạo lịch mới.
NEXT_ACTIONS:
1. `.qa/v15-remote/bin/python scripts/v29/apply_residual_ruling.py` — nhận receipt từ metadata đã kiểm.
2. `cat scripts/v29/train_screen_worker.py` — đóng gói diagnostic từ output có sẵn.
3. `cat scripts/v29/prepare_train_screen.py` — đóng gói stage/inference test60 theo selection mới.
