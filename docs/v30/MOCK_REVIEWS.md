# Ba review giả lập cho bài A — v30

Ngày19/11/2026. Đây là phản biện do Codex tự viết để kiểm claim, không phải review nhận từ ISMIR hoặc dự đoán acceptance. Trạng thái hiện tại NOT_READY_FOR_TARGET_SUBMISSION; localisation test60 ưu tiên1. Không thay prereg hoặc verdict K để đáp ứng phản biện.

Quyết định v32: B do C2 là paper chính; A là phần audit hoặc bài ngắn. Không tìm thêm model/gate sau H3 để cứu claim. H2 WIN_SHORT_GRID chỉ thu hẹp câu trả lời về length≤30s; không khắc phục novelty sau PR5, cơ chế unresolved hoặc chất lượng không replication. [Quyết định](../v32/DECISIONS.md).

## R1 — Đóng góp mới và miền áp dụng

**Đánh giá giả lập sauH1: reject, confidence cao về khoảng trống generality.** Đối chứng upstream đã có: PR5 thắng baseline; strict stopping thêm vàoPR5 có structural NULL ở30s. Sáu nhánh trong một pipeline không tạo sáu replication độc lập. Proxy dài ghép variant không đại diện bài nhạc dài tự nhiên. Cụm “lớp lỗi phổ biến” hiện vượt evidence.

| Phản biện | Kế hoạch trả lời | Evidence cần trước claim |
|---|---|---|
| K1+ có thêm gì sau PR5? | H1 đã có upstream-fix WIN/incremental structural NULL; contrast nominal−PR5 giữ mô tả | Đủ64 plan proofs, score/FAD/runtime và exact PR5 commit |
| Lỗi xảy ra bao nhiêu và ở độ dài nào? | H2 đã full16×6:25/29.9s WIN,20.1s NULL; controls identity; census tách khỏi quality | Bảng miền có chunk dư và paired outcome theo length |
| Chỉ là bug một repo? | H3 đã hoàn tất: cùng pattern input coverage ở hai implementation, cả hai quality NULL dù runtime giảm; Apollo là structural control | Không trả lời bằng claim replicated quality benefit; giữ paired negative outcomes và whole ViSQOL NI FAIL của Resemble |
| Cơ chế bị nhập nhằng | H4 full16 đã có NO_RESOLVED_MECHANISM; P/C/I đều UNRESOLVED | Chưa phân rã nguyên nhân K1+; aligned carry PQ CI95 riêng lẻ không qua adjusted rule; không chọn arm hoặc đổi gate |

AudioSR đã thu hẹp thêm claim: full16 NULL raw/aligned, tail ViSQOL âm dù whole NI đạt và runtime giảm. Phải báo negative quality evidence cạnh timing; không dùng calls3→2 để suy mọi model cải thiện. Resemble cũng NULL raw/aligned, whole ViSQOL NI FAIL; H3 tổng đã COMPLETE với hai NULL. Không thay model hoặc threshold sau số.

H1 đãthu hẹp claim: không có incremental gain khi thêm strict stop vàoPR5 ở30s. Tail delta nominal−PR5 dương trên common prefix không cho phép khôi phục claim incremental hoặc toàninput. Không dùng số commit, fixtures hoặc acceptance của paper khác để trả lời novelty.

## R2 — Thống kê và dữ liệu xác nhận

**Đánh giá giả lập: major revision/reject.** CIs pointwise không kiểm toàn họ K. OR giữa PQ/ViSQOL và go/no-go pilot khiến cách đọc “WIN” dễ quá mạnh. Confirmation56 vẫn chứa8 nguồn đã dùng mở scale; TRAIN tái dùng không đảm bảo model-unseen. Chưa có official test được duyệt.

| Phản biện | Kế hoạch trả lời | Giới hạn phải giữ |
|---|---|---|
| Nhiều phép thử | H5 đã hoàn tất: K1+/K2/K5/K7a target claims survive Holm6, K3/K7b NOT_REJECTED; đặt cạnh verdict gốc | Hồi cứu; composite WIN FWER chưa xác lập, không hiệu chuẩn toàn lịch sử selection/pilot |
| Thiếu xác nhận độc lập | H6 chuẩn bị cấu hình/script/compute và F8 để nhóm quyết | Không chạy khi F8 trống, không gọi test60 localisation là final test |
| Không đủ primary/CI | Giữ missingness/INCONCLUSIVE/INCOMPLETE và tất cả NULL/KILL | Không điền NA=0, không đổi cohort hoặc gom windows thành n |
| Reuse TRAIN | Ghi rõ cohort recruitment, pilot overlap và model-training exposure chưa biết | Không gọi H1 fresh confirmation |

H5 chỉ bổ sung evidence cho target-superiority trong họ đã khóa; không dựng p-value từ CI. FAD NI và target superiority là câu hỏi khác nhau; không gọi bảng superiority đã điều chỉnh là toàn bộ WIN đã kiểm FWER. Kết quả H3 âm không được khắc phục bằng thử thêm model, độ dài hoặc endpoint trong nghiên cứu đã đóng.

## R3 — Ý nghĩa chất lượng, localisation và tái lập

**Đánh giá giả lập: reject nếu giữ claim causal/perceptual mạnh.** Sep(C) là pseudo-reference, nhãn vocal tự động và các separator có thể cùng bias. B=S−Cv không can thiệp riêng transformer. PQ gain nhỏ, cửa sổ3s và runtime chứa I/O chưa chứng minh người nghe thích hơn hoặc chi phí riêng của carry.

| Phản biện | Kế hoạch trả lời | Evidence/giới hạn |
|---|---|---|
| Attribution chưa nhận dạng nguyên nhân | Test60 dùng floor,48 vocal đầy đủ,≥2/3 đồng thuận, aligned và metric veto đã khóa | Chỉ operational dominance; native FAIL giữ phụ lục, residual identity không là accuracy |
| Metric không thay người nghe | H7 full64 đã có12 CONCORDANT_SIGN với H1 raw PQ/ViSQOL; báo như secondary, không12 replication độc lập | Validation music-codec không tự chuyển sang restoration; không listening trong SC203 |
| Speedup lẫn I/O/hardware | Báo actual timing scope, source code và hardware metadata | PR5 giữ final carry; baseline cũ thiếu pin hardware, K7a có bất đối xứng export |
| Paper khó tái lập | Khóa commits, data/weight/evaluator hashes, source units, supports và receipts | Không xuất waveform/weights hoặc mở quyền mới chỉ để tiện reviewer |

C2 thiết kế B với prereg mù đã commit/push trước khi nhận verdict localisation; C1 chỉ tích hợp evidence theo v32. Prior art MSR và postfilter phải đứng cạnh proposed method. Một kết quả âm hợp lệ có thể thu hẹp câu hỏi, không buộc phải tạo phương pháp mới bằng tuning test.


Cập nhật v31 2026-11-19T20:03:02.525382+00:00: Localisation core21/30, supplement60/60 và bundles4/6 verified; core states={"COMPLETE": 21, "RUNNING": 9}. H3 full16 COMPLETE: AudioSR/Resemble đều NULL raw/aligned, Apollo structural NULL; formal MIXED không ngầm có quality WIN. H4 full16 COMPLETE: NO_RESOLVED_MECHANISM, P/C/I đều UNRESOLVED; mọi adjusted primary interval raw/aligned cắt0, không equivalence hoặc cell selection. H2-Q aggregate RUNNING; H1/H5/H7 hoàn tất. F8 trống, H6 DRAFT; Method B chỉ sau full test60 verdict. [Snapshot](../../outputs/v31/provenance/progress_20261119T200302Z.json), [exact refs](../../outputs/v31/provenance/wake_reconcile_20261119T200032Z.json), [H3](../v30/H3_REPORT.md), [H4](../v30/H4_REPORT.md). PDF giữ snapshot lịch sử.

Cơ sở hiệu chuẩn phản biện: [L1 và ba bộ review công khai đã đọc](LEARNING_v30.md) cho thấy các reviewer cụ thể hỏi về miền khái quát hóa, định nghĩa tái lập và đóng góp nghiên cứu; không dùng chúng dự đoán acceptance. Bổ sung câu trả lời bắt buộc: source-bootstrap có điều kiện trên seed/checkpoint, H3 arm order gắn với worker, và hash PASS không đồng nghĩa quality claim PASS. Những giới hạn này được giữ khi điền aggregate, không mở thêm seed/cell/endpoint sau outcome.

Bổ sung R2 về FAD: reviewer có thể hỏi vì sao ghép cặp và cùng n chưa đủ loại bias phụ thuộc phân phối. Trả lời bằng scope finite-sample của estimator và giới hạn coverage, không hứa paired-bootstrap đã debias hoặc thay evaluator sau outcome. [L5/L6 và nguồn](LEARNING_v30.md).
