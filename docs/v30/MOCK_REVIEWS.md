# Ba review giả lập cho bài A — v30

Ngày19/11/2026. Đây là phản biện do Codex tự viết để kiểm claim, không phải review nhận từ ISMIR hoặc dự đoán acceptance. Trạng thái hiện tại NOT_READY_FOR_TARGET_SUBMISSION; localisation test60 ưu tiên1. Không thay prereg hoặc verdict K để đáp ứng phản biện.

## R1 — Đóng góp mới và miền áp dụng

**Đánh giá giả lập: reject, confidence cao về thiếu đối chứng.** Bỏ một vòng lặp dư có ích, nhưng bản thảo chưa phân biệt đầy đủ hiệu quả với PR5 upstream. Sáu nhánh trong một pipeline không tạo sáu replication độc lập. Proxy dài ghép variant không đại diện bài nhạc dài tự nhiên. Cụm “lớp lỗi phổ biến” hiện vượt evidence.

| Phản biện | Kế hoạch trả lời | Evidence cần trước claim |
|---|---|---|
| K1+ có thêm gì sau PR5? | H1 báo riêng incremental và upstream-fix; giữ NULL structural nếu plan giống nhau | Đủ64 plan proofs, score/FAD/runtime và exact PR5 commit |
| Lỗi xảy ra bao nhiêu và ở độ dài nào? | H2 khóa length grid, phân bố metadata thật và mẫu số; tách geometry khỏi quality | Bảng miền có chunk dư và paired outcome theo length |
| Chỉ là bug một repo? | H3 chọn hai positive models và đối chứng âm trước outcome, kiểm D6 độc lập | Same-defect code pins và paired measurements; cost fail không thay quality evidence |
| Cơ chế bị nhập nhằng | H4 tách pad/carry theo giả thuyết trước outcome | Ablation đủ cohort, không chọn arm đẹp sau số |

Nếu H1 chỉ cho thấy PR5 đã bao phủ lợi ích trên miền30s, sửa claim thành audit và miền áp dụng; không cố giữ claim vượt upstream. Không dùng số commit, fixtures hoặc acceptance của paper khác để trả lời novelty.

## R2 — Thống kê và dữ liệu xác nhận

**Đánh giá giả lập: major revision/reject.** CIs pointwise không kiểm toàn họ K. OR giữa PQ/ViSQOL và go/no-go pilot khiến cách đọc “WIN” dễ quá mạnh. Confirmation56 vẫn chứa8 nguồn đã dùng mở scale; TRAIN tái dùng không đảm bảo model-unseen. Chưa có official test được duyệt.

| Phản biện | Kế hoạch trả lời | Giới hạn phải giữ |
|---|---|---|
| Nhiều phép thử | H5 khóa họ sáu target-superiority claims, xử lý OR endpoints và Holm, đặt cạnh verdict gốc | Hồi cứu; không hiệu chuẩn toàn lịch sử selection/pilot, không nhận CI endpoints là p-values |
| Thiếu xác nhận độc lập | H6 chuẩn bị cấu hình/script/compute và F8 để nhóm quyết | Không chạy khi F8 trống, không gọi test60 localisation là final test |
| Không đủ primary/CI | Giữ missingness/INCONCLUSIVE/INCOMPLETE và tất cả NULL/KILL | Không điền NA=0, không đổi cohort hoặc gom windows thành n |
| Reuse TRAIN | Ghi rõ cohort recruitment, pilot overlap và model-training exposure chưa biết | Không gọi H1 fresh confirmation |

Nếu H5 không có phép kiểm hợp lệ cho một claim, ghi INCOMPLETE hoặc phạm vi hẹp thay vì dựng p-value từ CI. FAD NI và target superiority là câu hỏi khác nhau; không gọi bảng superiority đã điều chỉnh là toàn bộ WIN đã kiểm FWER.

## R3 — Ý nghĩa chất lượng, localisation và tái lập

**Đánh giá giả lập: reject nếu giữ claim causal/perceptual mạnh.** Sep(C) là pseudo-reference, nhãn vocal tự động và các separator có thể cùng bias. B=S−Cv không can thiệp riêng transformer. PQ gain nhỏ, cửa sổ3s và runtime chứa I/O chưa chứng minh người nghe thích hơn hoặc chi phí riêng của carry.

| Phản biện | Kế hoạch trả lời | Evidence/giới hạn |
|---|---|---|
| Attribution chưa nhận dạng nguyên nhân | Test60 dùng floor,48 vocal đầy đủ,≥2/3 đồng thuận, aligned và metric veto đã khóa | Chỉ operational dominance; native FAIL giữ phụ lục, residual identity không là accuracy |
| Metric không thay người nghe | H7 secondary đã chọn trước số, báo concordance và bất đồng | Validation music-codec không tự chuyển sang restoration; không listening trong SC203 |
| Speedup lẫn I/O/hardware | Báo actual timing scope, source code và hardware metadata | PR5 giữ final carry; baseline cũ thiếu pin hardware, K7a có bất đối xứng export |
| Paper khó tái lập | Khóa commits, data/weight/evaluator hashes, source units, supports và receipts | Không xuất waveform/weights hoặc mở quyền mới chỉ để tiện reviewer |

Sau verdict localisation mới thiết kế B trên TRAIN; prior art MSR và postfilter phải đứng cạnh proposed method. Một kết quả âm hợp lệ có thể thu hẹp câu hỏi, không buộc phải tạo phương pháp mới bằng tuning test.


Cập nhật v31 2026-11-19T17:22:44.098285+00:00: Localisation core 11/30, supplement 60/60 và 4/6 bundles verified; core còn 10 RUNNING và 9 PREPARED, giữ routing. H1 đủ 16/16 score proofs, aggregate đang chạy; H2-Q 14/24 score proofs, chưa quality verdict. H7 đủ 4/4 score proofs, aggregate sau H1. H3 cả AudioSR, Resemble và Apollo đều inference 16/16 verified, mỗi job kiểm 24 hashes; đủ 12 scorer đã submit, Apollo p1 vừa verified 39 output hashes. H4 r2 đủ 16 nguồn/48 final-chunk calls/21 hashes verified; bốn CPU scorer trên hoangan269 đang chạy. R1 quota-cancel/timeout 9s giữ evidence. D11-C1/AGR48-C1 đóng 1/1 có exclusions. H5 COMPLETE; H6 DRAFT/F8 trống, K không chạy lại. Không thay các giới hạn hoặc đánh giá readiness ở trên. [Snapshot trước proof Apollo p1](../../outputs/v31/provenance/progress_20261119T172124Z.json), [proof Apollo p1](../../outputs/v30/provenance/v30-h3-apollo-score-p1-r1_verified.json), [audit exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T171914Z.json).

Cơ sở hiệu chuẩn phản biện: [L1 và ba bộ review công khai đã đọc](LEARNING_v30.md) cho thấy các reviewer cụ thể hỏi về miền khái quát hóa, định nghĩa tái lập và đóng góp nghiên cứu; không dùng chúng dự đoán acceptance. Bổ sung câu trả lời bắt buộc: source-bootstrap có điều kiện trên seed/checkpoint, H3 arm order gắn với worker, và hash PASS không đồng nghĩa quality claim PASS. Những giới hạn này được giữ khi điền aggregate, không mở thêm seed/cell/endpoint sau outcome.
