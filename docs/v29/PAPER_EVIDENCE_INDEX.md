# Chỉ mục evidence cho bản thảo SC203

Cập nhật tích hợp 2026-11-20T03:08:19.434814+00:00: [C3 kiểm test60 primary](../v32/C3_TEST60_INTAKE.md) tại `5332cfc7a1`: 60 identities, 66 comparisons, 288 floor checks và 576 loss checks khớp; gates/verdict/subreason khớp. Waveform và bảng secondary chưa được xác minh độc lập. C1 chỉ đối chiếu hash/flags, arithmetic do C3 chạy Kaggle.

[FAD intake C3](../v32/C3_FAD_INTAKE.md): bốn result đã kiểm hash; K1 raw và H1 raw/aligned còn point MISMATCH, K1 aligned MATCH_INDEPENDENT. Bốn CI MATCH_WITHIN_MC/NI upper PASS theo tolerance đã khóa. Tại `5332cfc7a1`, hai phép tính thứ ba H1 có output/proof xác nhận khác point C1; K1 third/cutoff chưa đủ evidence. Không đổi estimator, tolerance hoặc verdict, chưa gọi full five-gate WIN đã kiểm độc lập.

[Cohort Method B](../v32/C2_COHORT_INTAKE.md) tại `29abee2612` được C1 kiểm 384 hàng/352 shard, 110 identity pins và 4.374 exclusions. Blind prereg `3e92262967` đã push/kiểm trước khi C1 gửi verdict qua C1-012; C2 ACK ánh xạ **N / no V/T search** vì SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE. Chưa mở scientific GPU/confirm/F8. Cohort144/240 giữ nguyên; checkpoint exposure UNKNOWN, artist/album independence UNPROVED và waveform hashes pending.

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
