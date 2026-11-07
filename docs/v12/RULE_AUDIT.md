# Đối soát quy tắc v12

Bằng chứng cuối: outputs/v12_20261107T142957Z/final-local-audit.json, registry-final.json, compute-accounting.json và ACCEPTANCE_v12.json (path/hash từng mục).

- STOP kiểm trước phase qua common.launch; closeout không có STOP. Không kill/SIGSTOP/restart process nghiên cứu trong v12.
- Ledger lịch sử theo account được append, không sửa dòng cũ; tổng 23.693539570463336/60, gate58; quota riêng aajayagh30 trừ1. Whole R2 bị chặn, GPU/upload mới0.
- Quyền chỉ khối v12, tài khoản thứ hai trống. lquangnhtt chỉ xuất hiện trong attribution lịch sử, không gọi API mới.
- Remote Kaggle: SDK introspection hai lần200,quota read200,metadata s1 read403. Các POST là read RPC. remote-reconcile.json ghi endpoint/status/thời điểm, không token/body; remote-H9.json đóng toàn account ngay sau403. Không s2/recovery/retry hoặc đổi ref/account.
- Mạng tài liệu chỉ đọc: litbatch1,2,4,5,6,7, literature-manifest.json, venue-listening-sources.json, itu-access.json. Không mời/gửi người ngoài, không public dataset/kernel/paper.
- Git chỉ research-v5-panel, fast-forward push; PR4 chỉ body, giữ draft/open. Delivery receipt sẽ xác minh trước khi đánh dấu S15PASS. Không merge/close/comment.
- Khóa khoa học/intent/ledger cũ giữ nguyên; registry old-prefix được kiểm byte-for-byte. Ba dòng thiếu kind được bổ sung bằng correction append-only, không đổi số khoa học.
- Một worker mỗi loại; khối CPU nặng dùng flock. Closeout không thấy worker nghiên cứu khác; reminder có một instance. Helper caffeinate không là worker thí nghiệm.
- Nguồn và split khóa: pilot64 cũ; R2 vẫn474; test83/test128 chưa chấm. Không tuning theo số bài, không đổi ngưỡng sau số.
- Artifact mới có relative paths; raw test failure có system path được giữ local trong file ignored, derivative redact được track. Trước commit kiểm staged paths/token patterns, không in nội dung nhạy cảm.
- Mọi run mới có receipt launch; v11 thiếu executor hash là lịch sử chưa xác minh. Wrapper compile mới attested không sửa ngược lịch sử.
- Nhận xét nguyên nhân/novelty/license/memory/venue chưa đủ nguồn đều có giới hạn ở LIT_REVIEW, VENUES, NEXT_EXPERIMENTS. COHORT_DIAGNOSTIC chỉ mô tả.

Giới hạn kiểm tra: đây là đối soát local receipt/code/log, không hệ thống audit kernel hay network packet capture. Không khẳng định biết mọi tiến trình khác trên máy hoặc nguyên nhân PID v8 đã kết thúc.

## Correction cuối: S1 FAIL

Raw failed pytest log có absolute path trong file local. Dù bản redact đã track và không có token được phát hiện, đây vẫn là vi phạm quy tắc ghi file; không gọi S1PASS. Giữ raw, hash trong handoff/RULE_DEVIATION.json; overall hard-rule FAIL, cap tự chấm3/10.
