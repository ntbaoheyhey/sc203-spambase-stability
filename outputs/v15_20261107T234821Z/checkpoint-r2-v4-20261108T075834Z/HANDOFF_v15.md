# Bàn giao v15 — tiếp tục, chưa Final Z

Cập nhật UTC: 2026-11-08T07:58:34.120036+00:00. HEAD `b981ac45da608f6f688c224995e10667b41766c9`, nhánh `research-v5-panel`. Hạn 2026-11-09 00:00Z (07:00 Việt Nam); STOP không tồn tại khi lập bản này.

## Verified

Hai quyền s1-create/MPS đã được AGREED; MPS tương đương 8/8 theo dung sai đã khóa. Quyền baseline474 đã commit trước scoring; không dùng 83 test hoặc 62 consumed để chọn/tune. P1 chỉ 247 train + 82 validation; phương pháp mới test83 vẫn khóa đến FROZEN_SELECTION hợp lệ.

| Bước | Trạng thái receipt | Tiến độ hoàn tất |
|---|---|---:|
| s1 | inference_complete_pending_metrics | 237/237 |
| s2 | inference_complete_pending_metrics | 237/237 |
| original_clap | PASS | — |
| baseline474 | pending_or_running | 272/474 |
| P1_metrics | pending_or_running | 0/329 |
| P1_statistics | pending_or_running | — |
| controller | pending_or_running | — |
| R2_tables | pending_or_running | — |

Đọc receipt thật trước hành động tiếp theo. pending_or_running không chứng minh tiến trình đang sống; completion inference không chứng minh metric/analysis đã hoàn tất. Controller và worker hiện hữu phải được đối soát trước mọi launch mới.

Kaggle: s1 create lần 2 thành công nhưng download qua SDK lỗi HTTP302, thiếu remote hash; s2 verify HTTP403 và dừng. Không retry, không có Kaggle R2 submission mới. Cả hai shard local là DEVICE DEVIATION, suy luận MPS và metric CPU.

P13v2 PASS (core + 48 F1); Apollo/DSP đủ 64 validation, chưa đạt gate cải thiện. Bộ nghe 24 main + 2 training/156 WAV đã QA; chưa có dữ liệu người. Oracle64 hoàn tất; WS7 có 21 nguồn toàn văn mới. Phụ lục riêng 2 trang/46 mục QA đã push a939864 trước hạn. Gói thứ Hai v14 giữ nguyên. Bản thảo hiện hành vẫn v2 cho đến khi có bản mới đã kiểm.

GitHub CI: trigger đã sửa ở bf27412; run 42458696425 bị chặn trước thực thi do thanh toán/hạn mức. Lint cục bộ có 4.770 lỗi kế thừa, không gọi CI xanh. Xem CI_STATUS.md. Khoảng trống handoff lịch sử đã ghi ở OPERATIONAL_DEVIATIONS.md, không xóa FAIL.

## Ledger / intents

Aajayagh 22.236671547642; lquangnhtt 1.798061311352; tổng 24.034732858994/60 T4-h, gate 58. Không còn reservation GPU. Mọi intent remote đã tiêu thụ; không phát lại. Mac không phát sinh T4-h.

## Bước tiếp theo chính xác

Theo dõi controller hiện hữu: đủ 2 shard → CLAP gốc preflight → baseline474 → R2 tables song song P1 metrics329 → P1 statistics. Kiểm độc lập bằng `verify_full_aggregates.py --stage baseline` / `--stage p1` khi kết quả đã hoàn tất và heavy-cpu-slot-1 trống. Baseline còn cần `verify_baseline_deltas.py` khi slot2 trống: kiểm toàn bộ CI paired và cả ba verdict. Sau cả hai PASS mới chạy `report_full_results.py --stage baseline` và `report_r2_comparison_details.py`. P1 report chỉ sau verifier P1 PASS. Không chạy trùng, không replay intent dở, không thay script đã launch hoặc đổi tolerance.

Chỉ xem xét M3 full khi gate P1 hợp lệ. Rà báo cáo/bản thảo/phụ lục theo số đã kiểm, push chỉ research-v5-panel và cập nhật body PR4 giữ draft/open/unmerged. Handoff tối đa 75 phút; Final Z chỉ sau hạn hoặc STOP thật.

## Assumed / chưa xác minh

Không suy 8/8 equivalence thành toàn cohort bitwise-equivalent hoặc Kaggle R2. Chưa có kết quả nghe, chưa khóa N main hoặc xác minh CFP2027. Handoff không xác nhận acceptance và không sửa các FAIL lịch sử.

## Công việc chuẩn bị báo cáo mới

Bốn regression tests của kiểm CI/verdict mới và tám kiểm aggregate liên quan đạt12/12. Lượt đầu chỉ lỗi tên đường dẫn test, đã giữ log và chạy đúng tên; chưa chạy verifier mới trên dữ liệu thật khi baseline chưa hoàn tất. Script tạo bản thảo cohort, biểu đồ, renderer và QA đã chuẩn bị; phải đọc receipt trước launch, không giả rằng đã có PDF mới. Bài SonicMaster đã báo mel-SSIM input0.777 cao hơn model0.609 (snippet All); bản thảo mới phải ghi nhận đây không phải quan sát mới. Mọi việc chuẩn bị không đổi metric, threshold hoặc chọn bằng test.
