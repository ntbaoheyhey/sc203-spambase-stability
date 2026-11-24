# Ba review giả lập cho bài A — v30

Cập nhật20/11/2026. Đây là phản biện do Codex tự viết để kiểm claim, không phải review nhận từ ISMIR hoặc dự đoán acceptance. Trạng thái hiện tại NOT_READY_FOR_TARGET_SUBMISSION; localisation test60 đã hoàn tất. Không thay prereg hoặc verdict K để đáp ứng phản biện.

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
| Attribution chưa nhận dạng nguyên nhân | Full test60 NO_DOMINANT_STAGE: A/B vượt envelope nhưng mọi paired A−B CI chứa0 | Không operational dominance, equivalence/causal attribution; native FAIL và residual identity limitations giữ |
| Metric không thay người nghe | H7 full64 đã có12 CONCORDANT_SIGN với H1 raw PQ/ViSQOL; báo như secondary, không12 replication độc lập | Validation music-codec không tự chuyển sang restoration; không listening trong SC203 |
| Speedup lẫn I/O/hardware | Báo actual timing scope, source code và hardware metadata | PR5 giữ final carry; baseline cũ thiếu pin hardware, K7a có bất đối xứng export |
| Paper khó tái lập | Khóa commits, data/weight/evaluator hashes, source units, supports và receipts | Không xuất waveform/weights hoặc mở quyền mới chỉ để tiện reviewer |

[Báo cáo N của C2](../v32/C2_N_DISPOSITION.md) đã hoàn tất tại `c65619341a` (report commit `96786d3168`), C1 đã kiểm SHA/timing/copied primary và gates. Blind prereg `3e92262967` có trước VERDICT C1-012 và ánh xạ SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE sang **N / no V/T search**. Không method fit, scientific GPU hay confirm; đây là disposition của gate, không là thất bại thực nghiệm của một phương pháp đã đánh giá. Mục tiêu paper có phương pháp mới chưa đạt. Cohort144/240 giữ nguyên; checkpoint exposure UNKNOWN, artist/album independence UNPROVED, waveform hashes pending. Bản final N chưa merge vào C1; C2-026 pin `13cb5d1b4b` trong cùng batch NONBLOCKING không merge trước `2026-11-20T05:02:08+00:00`. F8 vẫn trống.

C3 đã kiểm báo cáo N tại `ca4be529ae`: 18 contrasts/54 số hiển thị khớp primary được kiểm độc lập; prereg/cohort/timeline ghi nhận không có sai khác cụ thể trong scope đó. Records không loại trừ unlogged prior reads/jobs; artist/waveform/checkpoint independence và synthetic-power numerical audit còn ngoài chứng nhận. [Receipt tiếp nhận C1](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). N/no V/T/confirm giữ nguyên.


Cập nhật v32b 2026-11-20T02:21:23.343330+00:00: full localisation test60 COMPLETE/verified; core30/30, supplement60/60, bundles6/6. Report đã pushcbbefac055: **SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE**. Primary48 đủ ở ba model/raw-aligned; A−F/B−F CI dưới>0 nhưng mọi paired A−B CI chứa0. Không equivalence/causal attribution; tên umbrella không quy nguyên nhân cho separator. [Report](../v29/LOCALISATION_REPORT.md), [diễn giải](../v32/LOCALISATION_INTERPRETATION.md), [review metadata C1](../../outputs/v32/provenance/localisation_full_reviewed.json), [resume/API](../../outputs/v32/provenance/resume_v32b.json). H2-Q WIN_SHORT_GRID; H1/H3/H4/H5/H7 giữ verdict. H6 metadata798nguồn/5586item, F8 trống. PDF R2 và bản đọc16trang giữ snapshot lịch sử.

Cơ sở hiệu chuẩn phản biện: [L1 và ba bộ review công khai đã đọc](LEARNING_v30.md) cho thấy các reviewer cụ thể hỏi về miền khái quát hóa, định nghĩa tái lập và đóng góp nghiên cứu; không dùng chúng dự đoán acceptance. Bổ sung câu trả lời bắt buộc: source-bootstrap có điều kiện trên seed/checkpoint, H3 arm order gắn với worker, và hash PASS không đồng nghĩa quality claim PASS. Những giới hạn này được giữ khi điền aggregate, không mở thêm seed/cell/endpoint sau outcome.

Bổ sung R2 về FAD: reviewer có thể hỏi vì sao ghép cặp và cùng n chưa đủ loại bias phụ thuộc phân phối. Trả lời bằng scope finite-sample của estimator và giới hạn coverage, không hứa paired-bootstrap đã debias hoặc thay evaluator sau outcome. [L5/L6 và nguồn](LEARNING_v30.md).

Câu trả lời R3 sau full test60: không dùng loss Mel/ViSQOL có hướng để thay geometry gate sau outcome. Primary đầy đủ không biến2322 dòng secondary missing/NA thành COMPLETE. C3 đã tái tính primary test60; subgroup/no-vocal/head-tail và waveform vẫn ngoài chứng nhận. Review metadata C1 không được gọi là tái tính độc lập. B và baseline giữ blind freeze của C2/C4, cùng harness do C4 sở hữu sau merge/pin.

[FAD intake C3](../v32/C3_FAD_INTAKE.md): tại `ca4be529ae`, ba point MISMATCH (K1 raw, H1 raw/aligned) vẫn được phép tính thứ ba xác nhận; K1 aligned MATCH_INDEPENDENT. Bốn CI MATCH_WITHIN_MC và NI upper PASS theo tolerance đã khóa. Cả ba diagnostic dùng cutoff gốc đều tái lập point C1; đây là kiểm implementation sau quan sát, không là evidence thống kê độc lập. Giữ số C1 gốc có nhãn pinned estimator và số C3 riêng; không đổi estimator, tolerance, verdict hoặc chứng nhận full five-gate WIN. [Receipt cập nhật](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json), [deviation](../v32/DEVIATIONS.md).

[C4 scalar harness](../v32/C4_SCALAR_INTAKE.md) đã merge tại `07ee6d87fb` từ lane pin `8c0027edf4`: 189 path đúng prefix, 19 source bundled trùng từng byte với package H1 gốc. Hai nguồn TRAIN cố định, năm arm × sáu hàng mỗi nguồn = 60 scalar rows; receipts Kaggle ghi sai khác tối đa 0 cho PQ/ViSQOL/Mel-SSIM/directional KL và exact support/lag/evaluator binding. C3 đã nhận pin C1 để kiểm độc lập. FAD distribution, vocal scoring, full harness admission và FREEZE còn mở; không C2 dev/confirm theo nhánh N.

C3 đã kiểm các aggregate H2-Q/H3/H4/H7 tại `c7679aaab5a`: 144/48/72/12 đối chiếu, tổng276 MATCH_INDEPENDENT. C1 kiểm669 input pins, AST/payload nguyên bytes, bốn exact refs COMPLETE/private-v1/source và output hashes. H3 giữ hai NULL và Resemble whole ViSQOL NI FAIL; H4 giữ NO_RESOLVED_MECHANISM; H7 có384channel-RMS/12sign labels khớp. Phạm vi là saved scalar aggregation/decision logic; không chứng nhận FAD/runtime/structural aliases/waveform scoring hoặc secondary test60. [Intake](../v32/C3_SECONDARY_INTAKE.md), [receipt](../../outputs/v32/provenance/c3_secondary_intake.json).

## Kiểm lại evidence sau C3-013/014

Độ nhạy tail có bằng chứng mô tả, nhưng không giải quyết artist/album clustering, full NI robustness hoặc perceptual noise floor. Raw Mel/KL C4 có independent30+30match, chưa full harness. C3 tại `b4586170bac3`: tám tail vectors K1/H1 giữ cận dưới dương sau LOO và loại1/2/4/8 effect lớn nhất; chỉ độ nhạy sau outcome, chưa full NI/compound WIN hoặc perceptual validation. Raw C4 có30Mel-SSIM/30KL MATCH_INDEPENDENT ở tolerance đãkhóa; loại PQ/ViSQOL/aligned/FAD/vocal/full harness. [Intake](../v32/C3_ROBUSTNESS_INTAKE.md).

H6 vẫn chưa reuse-admissible chỉ nhờ identity hashes. H6 có một khác biệt export contract trong cached source: PCM_16 so với candidate snapshot FLOAT. Chưa live runtime/output-byte proof, không whole-cohort ruling hoặc quyền reuse/recompute; F8 trống. [Audit nguồn](../v32/H6_EXPORT_COMPATIBILITY.md).
