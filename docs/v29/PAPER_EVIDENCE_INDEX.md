# Chỉ mục evidence cho bản thảo SC203

Cập nhật tích hợp 2026-11-20T03:08:19.434814+00:00: [C3 kiểm test60 primary](../v32/C3_TEST60_INTAKE.md) tại `5332cfc7a1`: 60 identities, 66 comparisons, 288 floor checks và 576 loss checks khớp; gates/verdict/subreason khớp. Waveform và bảng subgroup/no-vocal/head-tail của test60 chưa được xác minh độc lập. C1 chỉ đối chiếu hash/flags, arithmetic do C3 chạy Kaggle.

[FAD intake C3](../v32/C3_FAD_INTAKE.md): tại `ca4be529ae`, ba point MISMATCH (K1 raw, H1 raw/aligned) vẫn được phép tính thứ ba xác nhận; K1 aligned MATCH_INDEPENDENT. Bốn CI MATCH_WITHIN_MC và NI upper PASS theo tolerance đã khóa. Cả ba diagnostic dùng cutoff gốc đều tái lập point C1; đây là kiểm implementation sau quan sát, không là evidence thống kê độc lập. Giữ số C1 gốc có nhãn pinned estimator và số C3 riêng; không đổi estimator, tolerance, verdict hoặc chứng nhận full five-gate WIN. [Receipt cập nhật](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json), [deviation](../v32/DEVIATIONS.md).

[Báo cáo N của C2](../v32/C2_N_DISPOSITION.md) đã hoàn tất tại `c65619341a` (report commit `96786d3168`), C1 đã kiểm SHA/timing/copied primary và gates. Blind prereg `3e92262967` có trước VERDICT C1-012 và ánh xạ SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE sang **N / no V/T search**. Không method fit, scientific GPU hay confirm; đây là disposition của gate, không là thất bại thực nghiệm của một phương pháp đã đánh giá. Mục tiêu paper có phương pháp mới chưa đạt. Cohort144/240 giữ nguyên; checkpoint exposure UNKNOWN, artist/album independence UNPROVED, waveform hashes pending. Bản final N chưa merge vào C1; C2-026 pin `13cb5d1b4b` trong cùng batch NONBLOCKING không merge trước `2026-11-20T05:02:08+00:00`. F8 vẫn trống.

C3 đã kiểm báo cáo N tại `ca4be529ae`: 18 contrasts/54 số hiển thị khớp primary được kiểm độc lập; prereg/cohort/timeline ghi nhận không có sai khác cụ thể trong scope đó. Records không loại trừ unlogged prior reads/jobs; artist/waveform/checkpoint independence và synthetic-power numerical audit còn ngoài chứng nhận. [Receipt tiếp nhận C1](../../outputs/v32/provenance/c3_cutoff_and_N_intake.json). N/no V/T/confirm giữ nguyên.

[C4 scalar harness](../v32/C4_SCALAR_INTAKE.md) đã merge tại `07ee6d87fb` từ lane pin `8c0027edf4`: 189 path đúng prefix, 19 source bundled trùng từng byte với package H1 gốc. Hai nguồn TRAIN cố định, năm arm × sáu hàng mỗi nguồn = 60 scalar rows; receipts Kaggle ghi sai khác tối đa 0 cho PQ/ViSQOL/Mel-SSIM/directional KL và exact support/lag/evaluator binding. C3 đã nhận pin C1 để kiểm độc lập. FAD distribution, vocal scoring, full harness admission và FREEZE còn mở; không C2 dev/confirm theo nhánh N.

Bổ sung H6: [identity metadata đầy đủ](../v32/H6_IDENTITY_ADDENDUM.md) đã đối chiếu1.000source/7.000item tại revision đãpin và1.894shard hashes. Inventory cache798source/5.586item khớp toàn bộ;202source/1.414item chưa có trong17cặp cache không đồng nghĩa thiếu trên Kaggle. Chưa waveform/reference bytes, exact-config reuse, final protocol/FREEZE/F8; không official package. PDF v32 giữ snapshot prose trước bổ sung này.

Đọc liền mạch: [bản đọc v32 PDF](../v32/PAPER_READING_COPY.pdf) hoặc [Markdown](../v32/PAPER_READING_COPY.md). Bản ghép từ prose `7cf11c6344fee590a014a5447121fd44b2e97bb6` có 14 trang A4 đã kiểm trực quan; 119 khối văn bản, 130 lượt liên kết Markdown và 82 URL duy nhất trong PDF khớp. [Receipt review](../../outputs/v32/provenance/reading_copy_reviewed.json) tách khỏi render và khỏi recomputation khoa học. [Bản 16 trang v29](PAPER_READING_COPY.pdf) cùng [receipt cũ](../../outputs/v29/provenance/paper_reading_copy_reviewed.json) giữ nguyên lịch sử.

[C3 tiếp nhận lần đầu](../v32/C3_PRIMARY_INTAKE.md) / [receipt](../../outputs/v32/provenance/c3_primary_intake.json) ghim commit `b4815782254b4bc0f667b719122b1174da41bec3`: scalar K1+/H1, runtime, H1 cấu trúc, H2-G và H5 khớp trong phạm vi đã khóa. FAD độc lập, V3 waveform, V4 test60 và kiểm manuscript còn thiếu; không đánh đồng với review metadata C1 hoặc full five-gate WIN. Đây là phần bổ sung sau snapshot prose của PDF.

Đường đọc ngắn: [tóm tắt](PAPER_ABSTRACT_DRAFT.md) → [mở đầu](PAPER_INTRO_DRAFT.md) → [phương pháp K](PAPER_METHODS_DRAFT.md) và [methods v30](../v30/PAPER_METHODS_v30.md) → [kết quả K](../v28/PAPER_RESULTS_DRAFT.md) và [kết quả bài A v30](../v30/PAPER_RESULTS_v30.md) → [thảo luận](PAPER_DISCUSSION_DRAFT.md) → [readiness hiện hành](PAPER_READINESS.md). Các report H bên dưới giữ bảng đầy đủ và authority riêng. [R2](../v26/BAO_CAO_MENTOR_R2.md) là báo cáo mentor cập nhật; [PDF R2](../v26/BAO_CAO_MENTOR_R2.pdf) giữ snapshot lịch sử. Bản đọc v32 đã gồm kết quả H và full test60. Đây là tài liệu nội bộ của draft PR #4, chưa là bản nộp venue hoặc công bố artifact.

Tóm tắt và thảo luận bổ sung ngày 19/11 giờ Việt Nam chỉ diễn giải evidence hiện có. Số làm tròn trong tóm tắt được đối chiếu trực tiếp receipt; kết quả, R2/PDF và hình giữ nguyên. [Kiểm nội dung, liên kết và hashes](../../outputs/v29/provenance/paper_sections_reviewed.json).

Cập nhật v32: [H2-Q](../v30/H2_REPORT.md) đã WIN_SHORT_GRID full16×6, với proof/result đã commitac10633a83; [bảng đầy đủ](../v30/results/H2_AGGREGATE.md). B do C2 là paper chính; A giữ audit âm theo [quyết định](../v32/DECISIONS.md).

## Kết luận và authority

| Câu hỏi | Kết quả và phạm vi | Report | Receipt/result authority |
|---|---|---|---|
| K1+: bỏ chunk dư | WIN trên TRAIN 64; tail primary, whole NI và runtime. Không natural-song/general model claim. | [K1+](../v28/K1PLUS_SCALE_VERDICT.md) | [Receipt](../../outputs/v28/provenance/k1plus_scale_verdict_verified.json) |
| K2: peak scaling | WIN confirmation 56; gain metric nhỏ, runtime tăng. | [K2](K2_SCALE_VERDICT.md) | [Receipt](../../outputs/v29/provenance/k2_scale_verdict_verified.json) |
| K3: decode support | Raw NULL; aligned INCONCLUSIVE. Pooled common vẫn INCOMPLETE, p0 bất biến. | [K3](K3_SCALE_VERDICT.md) | [Receipt primary](../../outputs/v29/provenance/k3_scale_verdict_verified.json) |
| K5: lưới Euler | WIN confirmation 56; gain nhỏ, FAD xấu đi trong NI, runtime tăng. | [K5](../v28/K5_SCALE_VERDICT.md) | [Receipt](../../outputs/v28/provenance/k5_scale_verdict_verified.json) |
| K7a: carry OFF | WIN confirmation 56 qua PQ nhỏ; ViSQOL/runtime CI cắt 0; proxy và I/O caveat giữ nguyên. | [K7a](K7A_SCALE_VERDICT.md) | [Receipt](../../outputs/v29/provenance/k7_scale_verdict_verified.json) |
| K7b: latent consensus | NULL confirmation 56; hai primary CIs âm; không là equivalence hay benchmark phủ định A²SB. | [K7b](K7B_SCALE_VERDICT.md) | [Receipt](../../outputs/v29/provenance/k7b_scale_verdict_verified.json) |
| K6: oracle conditioning | KILL tuyến đã thử; không mở input/self-reference. | [K6](../v28/K6_PILOT_VERDICT.md) | [Decision](../../outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/pilot-decision.json) |
| K4 và long proxy | Exploratory INCONCLUSIVE; proxy không là nhạc liên tục thật. | [K4](../v27/K4_POSITION_REPORT.md), [long proxy](../v28/K1PLUS_LONG_PROXY_REPORT.md) | Các report dẫn hash/result gốc riêng; không gộp vào scale |
| V0: split-before-codec | KILL theo degraded pseudo-vocal point gate; CI PQ cắt 0, không suy harm được xác nhận. | [V0](../v28/V_TRACK.md) | [Decision](../../outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/decision.json) |
| v29: định vị lỗi | Full test60 SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE; primary48 đủ/raw-aligned; mọi paired A−B CI chứa0. Native FAIL giữ nguyên. | [Report](LOCALISATION_REPORT.md), [diễn giải](../v32/LOCALISATION_INTERPRETATION.md) | [Proof](../../outputs/v29/provenance/v29-test-aggregate-r1_verified.json), [review metadata C1](../../outputs/v32/provenance/localisation_full_reviewed.json); không là C3 recomputation |
| AudioSR: study cũ | NOT_CHEAP_AT_LOCKED_SETTINGS; reserved-memory gate fail, không OOM; study cũ không quality. | [Cost probe](AUDIOSR_COST_VERDICT.md) | Giữ park; H3 là nghiên cứu mới với gate phần cứng khóa trước quality |
| H1: đối chứng PR5 | Full64: PR5−baseline WIN raw/aligned; PR5+K1+−PR5 structural NULL ở30s. Không hardware-matched baseline speedup. | [H1](../v30/H1_REPORT.md) | [Proof](../../outputs/v30/provenance/v30-h1-aggregate-r1_verified.json) |
| H2: độ dài | Census geometry hoàn tất; Q full16×6 WIN_SHORT_GRID:25/29.9s WIN,20.1s NULL;10/20s controls identity. | [H2](../v30/H2_REPORT.md) | Geometry và chất lượng là hai câu hỏi riêng; không suy số calls thành speedup |
| H3: ba implementation | Full16 COMPLETE: AudioSR/Resemble đều NULL raw/aligned; Apollo structural alias NULL. Formal MIXED không ngầm có một quality WIN. | [H3](../v30/H3_REPORT.md), [bảng đầy đủ](../v30/results/H3_AGGREGATE.md) | [Summary proof](../../outputs/v30/provenance/v30-h3-summary-r1_verified.json); runtime giảm ở hai ứng viên, Resemble whole ViSQOL NI FAIL |
| H4: pad × carry | Full16 NO_RESOLVED_MECHANISM; P/C/I đều UNRESOLVED. Mọi adjusted primary interval raw/aligned cắt0. | [H4](../v30/H4_REPORT.md), [bảng đầy đủ](../v30/results/H4_AGGREGATE.md) | [Proof](../../outputs/v30/provenance/v30-h4-aggregate-r1_verified.json); không equivalence, cell selection hoặc phân rã toàn bộ K1+ |
| H5: multiplicity | Bốn target claims K1+/K2/K5/K7a survive Holm6; composite WIN FWER chưa xác lập. | [H5](../v30/H5_REPORT.md) | [Proof](../../outputs/v30/provenance/h5_verified.json) |
| H7: metric secondary | Full64 COMPLETE_SECONDARY;12 CONCORDANT_SIGN với H1; không perceptual validation. | [H7](../v30/H7_REPORT.md) | [Proof](../../outputs/v30/provenance/v30-h7-aggregate-r1_verified.json) |

## Hình, methods và giới hạn

- [Hình scale](K_SCALE_FIGURE.md) chỉ render mean/CI từ receipts hoàn tất; mỗi K có cohort và vùng primary riêng, không gộp effect. [Sơ đồ coverage](CHUNK_COVERAGE_FIGURE.md) chỉ vẽ geometry có sẵn, tách input coverage khỏi output support.
- [Chronology K7](../../outputs/v29/provenance/k7_protocol_chronology_verified.json) kiểm các byte và thời điểm commit/submission; không nhận đây là registry prereg độc lập.
- [Numerical ruling](../../outputs/v28/provenance/decision_parity_v28b_ruling.json) giữ atol scalar/embedding và exact identity, cùng exact FAIL lịch sử. [Ghi chú](../v28/NUMERICAL_REPRODUCIBILITY.md) không mở comparator hoặc suy bound toàn cohort từ một fixture.
- [Runtime K7a](../../outputs/v29/provenance/k7a_runtime_scope_reading.json) có bất đối xứng chunk I/O và carry encoding được giữ; không suy isolated conditioning cost hoặc điều chỉnh số sau outcome.
- [Learning](LEARNING_v29.md) ghi miền hiệu lực metric, CI pointwise và giới hạn selection/continuation. NULL không là equivalence; NI không là No Improvement. Không có listening hoặc validated robotic detector.
- [Bibliography cốt lõi](PAPER_REFERENCES.md) ghi đúng phạm vi đọc; [upstream PR5](../v27/UPSTREAM_PRIOR_ART.md) và [A²SB](../v26/learn/K7_PRIOR_ART_UPDATE.md) được credit riêng. Claims chưa kiểm của A không đi vào paper.

Các kết quả K nằm trên official TRAIN; “fresh” chỉ nói về lịch sử tuyển chọn SC203. Test60 chỉ localisation theo ruling v29b, không chọn hoặc tune; phần test còn lại chưa có F8. Không dùng bảng này để phát lệnh chạy lại, mở arm/model/cohort mới, đổi gate hoặc công bố dữ liệu. Manifest/result lịch sử và các lỗi hạ tầng vẫn bất biến.

C3 đã kiểm các aggregate H2-Q/H3/H4/H7 tại `c7679aaab5a`: 144/48/72/12 đối chiếu, tổng276 MATCH_INDEPENDENT. C1 kiểm669 input pins, AST/payload nguyên bytes, bốn exact refs COMPLETE/private-v1/source và output hashes. H3 giữ hai NULL và Resemble whole ViSQOL NI FAIL; H4 giữ NO_RESOLVED_MECHANISM; H7 có384channel-RMS/12sign labels khớp. Phạm vi là saved scalar aggregation/decision logic; không chứng nhận FAD/runtime/structural aliases/waveform scoring hoặc secondary test60. [Intake](../v32/C3_SECONDARY_INTAKE.md), [receipt](../../outputs/v32/provenance/c3_secondary_intake.json).

## Bổ sung C1 v32b

- [C3 robustness và raw C4](../v32/C3_ROBUSTNESS_INTAKE.md): post-hoc sensitivity và60metric comparisons, scope hẹp.
- [C4 source/CLI/access](../v32/C4_FOLLOWUP_INTAKE.md): hạ tầng, chưa FREEZE/full admission.
- [H6 export contract](../v32/H6_EXPORT_COMPATIBILITY.md): một cached source, chưa runtime/cohort reuse ruling.

## Bổ sung kiểm chứng ngày20/11/2026

[H5 source-snapshot replay](../v32/C3_REPRODUCTION_INTAKE.md) của C3 tại `bb7cd2b05afc` đã được C1 kiểm 5 input pins, 3 output hashes và 20 trường khoa học. Table/source-deltas khớp nguyên bytes. [Hướng dẫn tái lập Paper A](../v32/PAPER_A_REPRODUCTION.md) được liên kết từ README, khóa source/reference/input/runtime; lệnh mới chỉ được kiểm metadata/cú pháp, chưa chứng nhận private GitHub/README route. Đây không là estimator độc lập mới hoặc full-paper reproduction.

[C4 FAD/CLI/SEP](../v32/C4_FAD_CLI_INTAKE.md) tại `b6799dd33cad`: saved-vector TRAIN64 FAD khớp 12 points/contrasts và 7 controls theo pinned implementation C1; C1 kiểm bundle 19 source hashes và hai function ASTs. SM5 nguyên CLI PR5 xuất PCM_16 đúng 1323000 frames trên hai nguồn cố định; SEP r3 đủ support 1320960, không metric/training. Giữ r1/r2 failures, SM0 length khác và các gap author-score/environment/adapter parity. Không full harness/FREEZE hoặc quyền C2 dev/confirm.

[Ledger C3](../v32/C3_MANUSCRIPT_INTAKE.md) tại `55ba3bf0fd6c`: 5268 numeric occurrences/32 docs; C1 kiểm vị trí token, 13 evidence hashes và 814 saved-value bindings, gồm 128 manuscript bindings chọn trước khi intake. Labels là 771 MATCH_INDEPENDENT, 12 MATCH_WITHIN_MC, 5 lần lặp FAD MISMATCH, 26 PROVENANCE_OK và 4454 NOT_TRACEABLE. NOT_TRACEABLE gồm ngày/cấu hình, không là kết luận số sai. Snapshot không chứng nhận prose mới, toàn manuscript hoặc peer review chính thức; ba FAD discrepancies vẫn giữ.
