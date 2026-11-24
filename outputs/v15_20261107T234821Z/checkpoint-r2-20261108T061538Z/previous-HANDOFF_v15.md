# Bàn giao v15 - tiếp tục, chưa Final Z

Cập nhật UTC: 2026-11-08T05:57:34.955742+00:00. HEAD `a9398649842b14fe03ab45a49d73c4aacddc7515`; chỉ nhánh `research-v5-panel`. Hạn kết thúc 2026-11-09 00:00Z, tức 07:00 Việt Nam. STOP không tồn tại khi lập bản này.

## Verified

- PREREG_v15 tại `3267680` trước metric/inference mới; ba khóa gốc giữ nguyên. QA phụ lục kiểm lại 19 tệp gói thứ Hai v14, không đổi hash.
- R2 vẫn unavailable: s1 owner listing không có dataset mới, đã tái hiện TypeError offline, thiếu traceback gốc và ô quyền create lần hai còn trống. S2 create HTTP 200 nhưng verify 403, dừng nhánh. Không retry 403; không cast MPS khi thiếu quyền.
- P13v2 PASS qua Transformers độc lập cùng checkpoint; core và 48 F1 hoàn tất, thứ hạng CPU/T4 giữ nguyên. P13 lịch sử FAIL không sửa.
- Apollo lượt GPU thứ hai hoàn tất 64/64 nguồn, hash đầu ra khớp; CPU metrics và statistics hoàn tất, kiểm độc lập 7 nguồn PASS. Copy thắng Apollo trên mel/MR ở 64 nguồn, LSD 63, SI 60; Apollo có PQ cao hơn Copy nhưng chưa đạt ngưỡng thực tiễn. Apollo và DSP đều không đạt gate Pareto. Đây là cùng validation 64 tái sử dụng, chưa có test độc lập.
- Hai lượt Apollo đã đối soát 0.341193288531 T4-giờ; không còn reservation. Giữ mẫu CPU chẩn đoán riêng và lượt GPU OOM ban đầu. Không submit lượt thứ ba.
- Bộ nghe v3: 24 nguồn main + 2 training, 156 WAV/sáu điều kiện, archive 430 tệp kiểm hash. Browser/audio/synthetic QA PASS. FixedBlend alpha 0 trùng Copy; DSP gần trùng sau cân loudness; M3/Apollo không nằm trong bộ này. Preview không thu điểm. Hướng dẫn `PILOT_START_HERE.md` và mẫu nhật ký bổ sung riêng; archive cũ giữ nguyên.
- Người dùng muốn pilot sớm nhất có thể. Đã giải thích mục đích và chuẩn bị hướng dẫn; chưa có người phụ trách, lịch hoặc phản hồi thật. Không liên hệ/tuyển người hoặc khóa N main.
- Oracle K 4/8/16 đủ metric/PQ/CI, chỉ thăm dò dùng target; chưa mở P1-full. WS7 có 21 nguồn mới toàn văn, claim-status và citation/venue audit; CFP ISMIR 2027 chưa xác minh.
- Phụ lục thứ Hai riêng đúng 2 trang, 46 mục số liệu kiểm nguồn và kiểm hiển thị PASS. Đã xác minh push trong outputs/v15_20261107T234821Z/checkpoint3-push-verified.json

## Ledger và intent

Aajayagh 22.236671547642; lquangnhtt 1.798061311352; tổng 24.034732858994/60 T4-giờ, gate 58. `registry/v15-gpu-ledger.jsonl` giữ runtime/quota thực và fresh quota của mỗi lượt. Không còn job GPU cần polling. Intent đã gửi không phát lại; hai trường s1-create/MPS-cast vẫn false.

## Assumed / chưa xác minh

Không suy điểm metric thành sở thích người nghe hoặc khái quát ngoài validation. R2, P1-full, FROZEN_SELECTION và test83 vẫn chưa chạy vì thiếu điều kiện. Pilot cần nhóm xác nhận người phụ trách/thời gian. Reminder successor chỉ tiếp quản sau owner cũ tự thoát; snapshot tự động không thay handoff ngữ nghĩa.

## Bước tiếp theo chính xác

Hoàn tất pin/path/secret audit và checkpoint commit/push nếu chưa có receipt; cập nhật body PR #4, giữ draft/open/unmerged. Kiểm backlog từng dòng, kiểm STOP và chỉ tiếp tục các phần đã được cho phép. Có thể phát triển khung paper từ kết quả đã kiểm; không đổi protocol, chọn lại mô hình hoặc chạy thêm test. Giữ handoff ngữ nghĩa tối đa 75 phút, mục tiêu 60 phút, và checkpoint khoảng 3 giờ. Final Z chỉ sau 2026-11-09 00:00Z hoặc STOP thật; không tạo acceptance cuối sớm.
