# Kế hoạch paper v30

[Báo cáo N của C2](../v32/C2_N_DISPOSITION.md) đã hoàn tất tại `c65619341a` (report commit `96786d3168`), C1 đã kiểm SHA/timing/copied primary và gates. Blind prereg `3e92262967` có trước VERDICT C1-012 và ánh xạ SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE sang **N / no V/T search**. Không method fit, scientific GPU hay confirm; đây là disposition của gate, không là thất bại thực nghiệm của một phương pháp đã đánh giá. Mục tiêu paper có phương pháp mới chưa đạt. Cohort144/240 giữ nguyên; checkpoint exposure UNKNOWN, artist/album independence UNPROVED, waveform hashes pending. Bản final N chưa merge vào C1; C2-026 pin `13cb5d1b4b` trong cùng batch NONBLOCKING không merge trước `2026-11-20T05:02:08+00:00`. F8 vẫn trống.

C3 đã kiểm báo cáo N tại `ca4be529ae`: 18 contrasts/54 số hiển thị khớp primary được kiểm độc lập; prereg/cohort/timeline ghi nhận không có sai khác cụ thể trong scope đó. Records không loại trừ unlogged prior reads/jobs; artist/waveform/checkpoint independence và synthetic-power numerical audit còn ngoài chứng nhận. [Receipt tiếp nhận C1](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). N/no V/T/confirm giữ nguyên.

Quyết định người dùng20/11/2026 08:37VN, ghi ở v32: **bài B do C2 là paper chính hướng ISMIR2027**. Bài A trở thành phần audit trong bài chính hoặc bài ngắn riêng. [Quyết định](../v32/DECISIONS.md). H1 cho thấy upstream PR5 đã thu được lợi ích và K1+ không thêm trên PR5 ở30s; H3 hai quality NULL; H4 chưa resolve cơ chế. Không giữ claim phương pháp mới hoặc cứu novelty bằng các nhánh K.

Readiness: NOT_READY_FOR_TARGET_SUBMISSION. C1 giữ audit, localisation test60, H1–H7/H6 và PR4; C2 sở hữu toàn bộ Method B, C3 kiểm chứng độc lập; C4 sở hữu baseline/harness bài B. C1 đã gửi full verdict cho C3/C4; C2 đã nhận sau blind prereg đã commit/push và ACK nhánhN; không gửi partial scores. F8 trống, official test chưa được duyệt. Lịch ISMIR2027 trong request còn tentative, cần nguồn edition2027 trước dùng làm deadline chính thức. [Phân công v32](../v32/REQUEST_v32_LANES.md).

| Claim dự kiến | Bằng chứng hiện có | Còn thiếu | Track lấp |
|---|---|---|---|
| Bỏ chunk dư cải thiện tail trong setup SonicMaster ghim | K1+ scale/prereg/CI/runtime; H1 đủ64 cho PR5+K1+=PR5 về cấu trúc trên30s | H1 numerical hoàn tất: PR5−baseline WIN; incremental structural NULL; không claim thêm gain trênPR5 ở30s | H1 bốn arms |
| Là lỗi policy có miền áp dụng đo được | H2-G census106558 duration hợp lệ; khoảng49–50% catalog có chunk dư theo hai clock | H2-Q full16×6 WIN_SHORT_GRID:25/29.9s WIN,20.1s NULL; controls10/20 identity; không full-song hoặc prevalence quality/speedup | H2-Q |
| Stopping policy có tác động phụ thuộc implementation | H3 full16 COMPLETE: AudioSR/Resemble đều NULL raw/aligned; Apollo structural NULL; hai ứng viên runtime giảm | POLICY_CLASS_OBSERVED_QUALITY_MIXED; không có replicated quality benefit; Resemble whole ViSQOL NI FAIL. Giới hạn hai cấu hình/TRAIN tái dùng giữ nguyên | H3 hoàn tất |
| Sensitivity của pad và carry | H4 full16 COMPLETE: NO_RESOLVED_MECHANISM; P/C/I đều UNRESOLVED | Mọi adjusted tail PQ/ViSQOL interval raw/aligned cắt0; chưa phân rã nguyên nhân K1+, không equivalence hoặc chọn cell | H4 hoàn tất |
| K gains chịu kiểm tra multiplicity | Sáu verdict khóa; CI pointwise | H5 target Holm hoàn tất:4/6survive; compound WIN FWER chưa xác lập | H5 secondary, không đổi verdict |
| Kết quả có xác nhận cuối | Reading copy v32 14 trang đã kiểm | G3/final FREEZE/budget/F8 chưa đủ; gói dự thảo đã pin | H6 không execution |
| Metric có miền diễn giải rõ | PQ/ViSQOL + giới hạn đã báo | H7 COMPLETE_SECONDARY64; cả12 đối chiếu dấu cùng H1 raw PQ/ViSQOL; restoration/vocal validity vẫn chưa xác lập | L5/H7 |
| Định vị vocal | Full test60: SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE; primary48 đủ/raw-aligned | Không có tầng trội hoặc causal attribution; không chọn B từ test | v29b hoàn tất; C3 primary đã kiểm |

H1 numerical/structural và H2-G descriptive đã ghi riêng tại [H1](H1_REPORT.md), [H2](H2_REPORT.md); H2-G không đổi thành quality verdict. Không rerender reading copy chỉ vì wake; H3 hoàn tất với hai NULL không cung cấp quality replication; official test/F8 còn thiếu nên hồ sơ chưa ready. Các limitation selection TRAIN, nhãn tự động, pseudo-reference, metric không thay người nghe và CI pointwise giữ nguyên.

[Phương pháp bài A](PAPER_METHODS_v30.md) phân biệt input coverage, valid output/native clock và effect của toàn stopping policy; không dùng geometry thay quality evidence.

[Kết quả bài A](PAPER_RESULTS_v30.md) nối H1/H2-G/H3/H4/H5/H7 thành phần Results, giữ các kết quả âm cạnh gain và phân biệt quality với timing. H2-Q và localisation đã có aggregate đủ cohort; các report/receipt đã render giữ nguyên. Method B thuộc C2, baseline/harness thuộc C4 theo v32b.

[C4 scalar harness](../v32/C4_SCALAR_INTAKE.md) đã merge tại `07ee6d87fb` từ lane pin `8c0027edf4`: 189 path đúng prefix, 19 source bundled trùng từng byte với package H1 gốc. Hai nguồn TRAIN cố định, năm arm × sáu hàng mỗi nguồn = 60 scalar rows; receipts Kaggle ghi sai khác tối đa 0 cho PQ/ViSQOL/Mel-SSIM/directional KL và exact support/lag/evaluator binding. C3 đã nhận pin C1 để kiểm độc lập. FAD distribution, vocal scoring, full harness admission và FREEZE còn mở; không C2 dev/confirm theo nhánh N.

[FAD intake C3](../v32/C3_FAD_INTAKE.md): tại `ca4be529ae`, ba point MISMATCH (K1 raw, H1 raw/aligned) vẫn được phép tính thứ ba xác nhận; K1 aligned MATCH_INDEPENDENT. Bốn CI MATCH_WITHIN_MC và NI upper PASS theo tolerance đã khóa. Cả ba diagnostic dùng cutoff gốc đều tái lập point C1; đây là kiểm implementation sau quan sát, không là evidence thống kê độc lập. Giữ số C1 gốc có nhãn pinned estimator và số C3 riêng; không đổi estimator, tolerance, verdict hoặc chứng nhận full five-gate WIN. [Receipt cập nhật](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json), [deviation](../v32/DEVIATIONS.md).

C3 đã kiểm các aggregate H2-Q/H3/H4/H7 tại `c7679aaab5a`: 144/48/72/12 đối chiếu, tổng276 MATCH_INDEPENDENT. C1 kiểm669 input pins, AST/payload nguyên bytes, bốn exact refs COMPLETE/private-v1/source và output hashes. H3 giữ hai NULL và Resemble whole ViSQOL NI FAIL; H4 giữ NO_RESOLVED_MECHANISM; H7 có384channel-RMS/12sign labels khớp. Phạm vi là saved scalar aggregation/decision logic; không chứng nhận FAD/runtime/structural aliases/waveform scoring hoặc secondary test60. [Intake](../v32/C3_SECONDARY_INTAKE.md), [receipt](../../outputs/v32/provenance/c3_secondary_intake.json).

## Evidence bổ sung, quyết định nghiên cứu giữ nguyên

C3 tại `b4586170bac3`: tám tail vectors K1/H1 giữ cận dưới dương sau LOO và loại1/2/4/8 effect lớn nhất; chỉ độ nhạy sau outcome, chưa full NI/compound WIN hoặc perceptual validation. Raw C4 có30Mel-SSIM/30KL MATCH_INDEPENDENT ở tolerance đãkhóa; loại PQ/ViSQOL/aligned/FAD/vocal/full harness. [Intake](../v32/C3_ROBUSTNESS_INTAKE.md).

C4 tại `7218953a381a`: hai fixed TRAIN sources mỗi nguồn48VALID records/sáu raw C/X scalar parity rows,0restoration/separation calls mới; SM0 CLI khả thi nhưng output PCM_16 dài2200920frames và chưa author-score/environment/adapter-parity reproduction. Quyền đọc17H1kernels+metricwheels đãkiểm, không C1 IAM mutation. [Phạm vi](../v32/C4_FOLLOWUP_INTAKE.md).

H6 có một khác biệt export contract trong cached source: PCM_16 so với candidate snapshot FLOAT. Chưa live runtime/output-byte proof, không whole-cohort ruling hoặc quyền reuse/recompute; F8 trống. [Audit nguồn](../v32/H6_EXPORT_COMPATIBILITY.md).

## Bổ sung kiểm chứng ngày20/11/2026

[H5 source-snapshot replay](../v32/C3_REPRODUCTION_INTAKE.md) của C3 tại `bb7cd2b05afc` đã được C1 kiểm 5 input pins, 3 output hashes và 20 trường khoa học. Table/source-deltas khớp nguyên bytes. [Hướng dẫn tái lập Paper A](../v32/PAPER_A_REPRODUCTION.md) được liên kết từ README, khóa source/reference/input/runtime; lệnh mới chỉ được kiểm metadata/cú pháp, chưa chứng nhận private GitHub/README route. Đây không là estimator độc lập mới hoặc full-paper reproduction.

[C4 FAD/CLI/SEP](../v32/C4_FAD_CLI_INTAKE.md) tại `b6799dd33cad`: saved-vector TRAIN64 FAD khớp 12 points/contrasts và 7 controls theo pinned implementation C1; C1 kiểm bundle 19 source hashes và hai function ASTs. SM5 nguyên CLI PR5 xuất PCM_16 đúng 1323000 frames trên hai nguồn cố định; SEP r3 đủ support 1320960, không metric/training. Giữ r1/r2 failures, SM0 length khác và các gap author-score/environment/adapter parity. Không full harness/FREEZE hoặc quyền C2 dev/confirm.

[Ledger C3](../v32/C3_MANUSCRIPT_INTAKE.md) tại `55ba3bf0fd6c`: 5268 numeric occurrences/32 docs; C1 kiểm vị trí token, 13 evidence hashes và 814 saved-value bindings, gồm 128 manuscript bindings chọn trước khi intake. Labels là 771 MATCH_INDEPENDENT, 12 MATCH_WITHIN_MC, 5 lần lặp FAD MISMATCH, 26 PROVENANCE_OK và 4454 NOT_TRACEABLE. NOT_TRACEABLE gồm ngày/cấu hình, không là kết luận số sai. Snapshot không chứng nhận prose mới, toàn manuscript hoặc peer review chính thức; ba FAD discrepancies vẫn giữ.
