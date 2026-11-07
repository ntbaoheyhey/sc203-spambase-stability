# HANDOFF v12 - Phase Z đã bàn giao, nghiên cứu còn bị chặn

Nhánh: research-v5-panel. Gói khoa học: 62edca1. Gói đính chính: 8de799c đã push và đối chiếu remote; PR #4 đã đọc lại đúng nội dung, vẫn open/draft/unmerged. Commit bàn giao cuối nối sau, không thay số khoa học.

## Đã xác minh

- R2/R3/R4, P1-full, full method và test 83 chưa chạy. Không có FROZEN_SELECTION giả.
- 126 đối chiếu hash khớp. Ba khóa và dependency, PREREG v11/v12, split, ledger và intent không đổi: `handoff/DELIVERY_RECHECK_20261107T153258Z.json`.
- Registry 271 dòng **FAIL dòng 257**: claims expected c938a85e…, actual db495fcc…. Git chứng minh commit 62edca1 nối phụ lục vào file đã được ghim; bản 1192370 khớp expected. Nhánh đã dừng theo H9, không sửa hash/file hoặc chạy lại checker. Receipt: `handoff/REGISTRY_H9_20261107T153359Z.json`.
- Audit trước đã kiểm ARM 39 lượt / 2.496 dự đoán, 112 metric waveform và 28 PQ đạt; CLAP vượt 1e-4 ở mẫu 2. 948 FLAC / 474 nguồn khớp hash/PCM. Delivery không tính lại audio, không chạy lại HPO hoặc bộ 53 test.
- Acceptance **37 PASS / 5 FAIL / 5 NA**: S1, S8, P3, P13, V8 FAIL. PDF 6 trang giữ nguyên, đã xem lại contact sheet/phụ lục.
- PR và cleanup có receipt `handoff/PR_DELIVERY_CORRECTION.json`, `handoff/PUSH_DELIVERY_CORRECTION.json`, `handoff/CLEANUP_DELIVERY_CORRECTION.json`. DONE chỉ đánh dấu kết thúc đóng gói, không phải nghiên cứu thành công.

## Ngân sách và runtime

Tổng **23,693539570/60 T4-giờ**, gate 58; aajayagh 22,236671548, lquangnhtt 1,456868023 lịch sử. GPU mới bằng 0. Snapshot quota cho cap riêng aajayagh 29; R2 cần 7 gồm margin, còn 6,763328 nên thiếu 0,236672. Ô tài khoản thứ hai chưa có tên; không dùng lquangnhtt mới.
CPU đo được 0,135121 giờ, chưa gồm toàn phiên. Audit dùng Python CPU macOS, không Docker; chưa kiểm mọi container remote. Delivery không gọi Kaggle/upload/submission.

## Process, intent và khóa

Reminder 81952 và caffeinate 81954 tự thoát sau DONE; lock đã được owner dọn. Không gửi signal. Các process Python thuộc worktree khác không bị tác động.
s1 giữ original + recovery1 (1/2), s2 giữ original (0/2); không submission-intent GPU local; không phát lại intent. Hai shard chưa có upload/verified.
PREREG v12 SHA256 `fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359`, commit d81e0a0.
PREREG v11 SHA256 `5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232`.
Split SHA256 `7ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022`: 247/82/83, 62 nguồn cách ly.

## Còn thiếu và điều kiện nối lại

1. R2 bị metadata 403 và quota riêng chặn. Quyền aajayagh đã được người dùng cấp, không cần hỏi lại; cần điều kiện lỗi/quota thực sự thay đổi và cho phép đối soát mới theo H9. Không tự reset H9, đổi ref/account hoặc chạy nửa cohort.
2. P1-full, full method, band oracle và test một lần phụ thuộc R2. Không tự tạo thí nghiệm ngoài backlog, không chọn bằng test.
3. Registry cần amendment giữ claims gốc bất biến và tách phụ lục audit; chưa áp dụng vì nhánh dừng theo hash mismatch. CLAP cũng không được retry/nới ngưỡng.

Không còn tác vụ thí nghiệm hợp lệ có thể chạy trong phiên này; dừng theo v12 mục 0 điều 3 sau khi hoàn tất bàn giao. Đây là trạng thái **blocked, task_fully_achieved=false**, không phải hoàn tất mục tiêu nghiên cứu. Chat nối lại phải kiểm STOP, receipt và điều kiện H9 trước hành động.
