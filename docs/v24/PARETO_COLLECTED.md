# Thu báo cáo Pareto đã đăng ký

**Chưa có bảng frontier đầy đủ; không chạy phép phân tích khi thiếu đầu vào.**

Đã kiểm: hồ sơ cuối v23 ghi 54/55 owner DONE và owner 13 RUNNING. Ngày 14/11, owner 13 đã COMPLETE và đã thu result.json. Các số này là số owner, không phải chất lượng.

Tuy nhiên, bộ đầu vào cho hàm assemble hiện có chỉ ghi 7 export Pareto theo tài khoản; thiếu export của sirvesta128 (đường dẫn blend-plan-pareto-seals-sirvesta128-v23 không tồn tại). Hàm assemble trong src/sonic_panel/pareto_final_report.py yêu cầu tập owner/requests của các export bằng toàn bộ tập đã đăng ký trước khi run_report. Kết quả score owner 13 không thay thế được export tổng hợp còn thiếu.

Bằng chứng: outputs/v16_20261108T162135Z/v23/final-dependency-reconcile/2026-11-12T154220.594417+0000/receipt.json; docs/v23/PARETO_REPORT_STATUS.md; outputs/v24/jobs/blend-score-owner-13-certified-v23/manifest.json.

Theo WP1 v24, dừng sub-item ở đây; không xây export/seal mới, không chạy bootstrap trên tập thiếu. X/S blend so với M1/B1-0/S/X: chưa có số frontier để báo cáo.
