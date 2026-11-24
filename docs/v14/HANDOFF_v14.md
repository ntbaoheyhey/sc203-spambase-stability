# Bàn giao v14 - gói báo cáo đã kiểm QA

## Verified - Đã xác minh

Bản PDF cuối đủ sáu trang, đã kiểm trực quan từng trang. QA_CHECK.json có 266/266 kiểm tra đạt, đối chiếu các bảng và 426 dòng CSV của sáu hình. Bộ kiểm thử kế thừa: 299 PASS, một cảnh báo cỡ mẫu nhỏ; không chạy lại inference. M4/FAD arithmetic đạt; CLAP P13 vẫn FAIL.

Đã có 32 nguồn mới (22 nguồn 2024-2026), sáu hướng được chấm rubric, thiết kế nghe và roadmap sáu tuần. Kết quả khoa học chỉ là validation trên cùng 64 nguồn. Chưa FROZEN_SELECTION, chưa chấm test 83, chưa có kết quả nghe.

R2 s1: old ref 403 bằng token owner; new private ref đã upload blob nhưng create TypeError; intent đã dùng, không gửi lại. R2 s2 thiếu đường input private hợp lệ. MPS lỗi float64. CPU đạt hai pilot, dự toán 26,937 giờ vượt cap 14 giờ; equivalence chỉ 2/8. Các receipt nằm trong outputs/v14_20261107T161546Z và REPRODUCTION_REPORT.md.

Ledger giữ nguyên: aajayagh 22,236671547642224; lquangnhtt 1,456868022821111; tổng 23,693539570463336/60 T4-h, gate 58. Không có submission GPU mới. Ba dòng registry v13 chưa commit và raw log cũ giữ nguyên local; không stage chúng.

## Assumed - Chưa xác minh

Nguyên nhân primitive của CLAP CPU-T4 chưa xác minh. Chưa biết dataset mới có tồn tại server-side sau TypeError. Chưa có bằng chứng nghe hoặc Pareto improvement. Không suy QA báo cáo đạt thành tái lập khoa học đạt.

## Bước tiếp theo chính xác

Gói để dùng: [monday/README.md](monday/README.md). Xem [REPORT_v14.md](REPORT_v14.md) và [ACCEPTANCE_v14.json](ACCEPTANCE_v14.json) cho nghiệm thu có điều kiện. Các trạng thái BLOCKED được liệt kê trong BACKLOG_STATUS.md, cần thay đổi điều kiện bên ngoài trước khi chạy tiếp.

Khi tiếp nhận lần sau, kiểm STOP, HEAD/PR, khóa, ledger, intent và quota mới trước mọi tác vụ tài khoản. Không phát lại upload đã ghi intent. Không dùng các tài khoản ngoài aajayagh/lquangnhtt. Kế hoạch nghe chưa là quyền tuyển người. PR #4 giữ draft, không merge.

Bản handoff/backlog trước lần rà soát này được giữ trong handoff/BEFORE_QA_CLOSE_20261107T172956Z. Receipt giao Git và kiểm registry ghi riêng trong outputs/v14_20261107T161546Z. Mốc chạy liên tục tới 22:00 ngày 08/11 chưa đáp ứng; không tự chấm PASS.
