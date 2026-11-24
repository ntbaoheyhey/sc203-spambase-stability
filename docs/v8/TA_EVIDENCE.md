# Đối chiếu bốn tiêu chí TA — SC203 v8

Trạng thái ngày 07/11/2026 khi R2 còn chuẩn bị dữ liệu. Bảng này phân biệt bằng chứng đã có ở validation với phần chưa kiểm trên cohort tái lập; chưa phải kết luận cuối R4.

| Tiêu chí | Bằng chứng đã kiểm | Mức đạt và phần còn thiếu |
| --- | --- | --- |
| Ghi mọi run và tham số trung gian | B2 có 3264 dòng registry trong 12 registry worker, đủ 48 cấu hình và ba baseline repeat trên 64 nguồn. F1 có 384 dòng metric blend, không nhận nhầm là inference mới. Cấu hình, spec và hash receipt truy được từ từng dòng. | Đã có cho B2/F1. R2 chưa có registry được công nhận; phải đủ baseline/input/target, intermediate và kiểm CPU theo PREREG trước khi đánh dấu đạt cho v8. |
| Hyperparameter importance | F1 có fANOVA/PED-ANOVA trên 48 điểm, 1000 bootstrap trial, CI, CV năm fold và phân tích biên độ so ngưỡng thực tiễn. `importance-consistency.json`: top-1 chỉ trùng 1/6 metric. | Đã thực hiện phân tích; độ ổn định và diễn giải còn giới hạn. Biên độ lớn chủ yếu phản ánh làm xấu, không chứng minh gain. Segment lẫn padding/ghép đoạn nên không xem là hiệu ứng độ dài thuần. |
| Nhắm CORE A/A* | Khảo sát trong `SCALEUP_OPTIONS.md` liên kết ICORE2026 đã mở; ACM Multimedia, ICML, ICLR và NeurIPS được ghi A*. | Đã xác minh một số venue mục tiêu, chưa chứng minh công việc đủ chất lượng hoặc novelty để nộp. Thiếu đánh giá đa mô hình/đa dataset và người nghe; ISMIR/ICASSP vẫn ghi chưa xác minh hạng trong khảo sát này. |
| Baseline mạnh nhưng còn khoảng cách thật | Baseline frozen SonicMaster, copy-input và target có receipt. F1 có 576 so sánh: 0/48 cấu hình đủ điều kiện. Gói F1 ghi khoảng cách baseline–target và no-op/oracle trên validation. | Có baseline và khoảng cách metric, chưa có bằng chứng cải thiện thực tiễn. Khoảng cách tới target không tự chứng minh cải thiện khả thi; oracle không phải mô hình triển khai. Chờ kết luận R2 và gate F trước E. |

## File và dòng registry

`outputs/v8_20261107T051659Z/ta-evidence-inputs.json` liệt kê chính xác 13 đường dẫn registry, SHA256 hiện tại và dòng đầu/cuối; đã đối chiếu hash và số dòng với registry-check F1. Đây là kiểm tính toàn vẹn, không thay cho replay metric độc lập.

- B2: các registry `outputs/v5_panel_20261106T025157Z/b2/downloads/sweep-a{1..6}/outputs/v5_panel_20261106T025157Z/b2/sweep-a{1..6}/worker-{0,1}/registry.jsonl`; số dòng theo từng file nằm trong receipt trên, tổng 3264. Mỗi dòng liên kết run/config/clip và receipt đã kiểm.
- F1: `outputs/v7b_20261107T042646Z/registry-f1.jsonl`, dòng 1–384. Ví dụ dòng 1 là `F1_blend_0/1745750_deg4`, dòng 2 là `F1_blend_0.25/1745750_deg4`, dòng 384 là `F1_blend_1.25/1406086_deg2`; tất cả ghi `inference_run=false`.
- Phân tích: `outputs/v7b_20261107T042646Z/comparisons.json`, `importance-consistency.json`, `blends.json`, `F1_PACKAGE.md`; khóa F1 SHA256 `54a6920d0bc34a29d6e7a9631bfe874046a2ddf382f7a6114cd710c6666fdb9e`.
- R1/R3: `docs/v8/REPRO_MATRIX.md`, `PREREG_v8.md`, `SCALEUP_OPTIONS.md`; receipt kiểm trích số và rubric tại `outputs/v8_20261107T051659Z/r1-independent-check.json` và `r3-preliminary-check.json`.

Không gán dòng registry giả cho xếp hạng venue hoặc khảo sát tài liệu: các nhận định này dùng nguồn và receipt, không phải run inference. R2/R4 sẽ bổ sung dòng thực sau khi được công nhận; không điền trước kết quả.
