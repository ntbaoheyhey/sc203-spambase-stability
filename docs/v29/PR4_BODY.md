v32: B do C2 là paper chính hướng ISMIR2027; A giữ audit trung thực/tích hợp hoặc bài ngắn. C1 tích hợp duy nhất; C3 kiểm độc lập; C4 sở hữu baseline/harness cho B. [Quyết định](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/DECISIONS.md).

SC203 kiểm toán chính sách chia chunk của SonicMaster bằng can thiệp giữ weights và phép đo ghép cặp theo nguồn. Sáu primary scale K đã hoàn tất; v29b ưu tiên định vị lỗi vocal trên test60 khóa trước outcome. v30 bổ sung đối chứng PR5, độ dài, generality và cơ chế. Hồ sơ vẫn **NOT_READY_FOR_TARGET_SUBMISSION**.

| Track | Kết quả và phạm vi |
|---|---|
| K1+ | WIN TRAIN64; tail PQ/ViSQOL và năm whole NI PASS; runtime giảm. FAD chỉ NI. |
| K2 / K5 | WIN confirmation56, gain nhỏ, runtime tăng; K5 FAD tăng trong margin NI. |
| K3 | Raw NULL; aligned INCONCLUSIVE do last3 ViSQOL37/56. Pooled common INCOMPLETE; p0 không recompute. |
| K7a / K7b | PQ WIN nhỏ, speedup chưa xác nhận / NULL. K7a runtime có bất đối xứng export. |
| K6 / V0 / K4 | KILL oracle / KILL tuyến đã thử / exploratory INCONCLUSIVE. |
| H1 | Full64 verified: PR5−baseline WIN raw/aligned; tail PQ +0.250546 [0.183708; 0.327760], ViSQOL +0.196547 [0.162861; 0.232092], năm whole NI PASS. PR5+K1+−PR5 NULL_STRUCTURAL_IDENTICAL_PLAN ở30s; nominal K1+−PR5 chỉ descriptive. |
| H2 | Geometry106558duration hợp lệ:49,2980% nominal/50,1924% native có chunk dư; không phải quality/speedup. Q full16×6 WIN_SHORT_GRID:25/29.9s WIN,20.1s NULL; controls10/20 identity; không full-song claim. |
| H3 | Full16 COMPLETE/verified: POLICY_CLASS_OBSERVED_QUALITY_MIXED; AudioSR/Resemble đều NULL raw/aligned, Apollo structural NULL. Resemble whole ViSQOL NI FAIL; hai paired runtime deltas −20.204688 [−29.746862;−10.557539] và −16.539453 [−17.053510;−16.181564] s/source. Không replicated quality benefit; MIXED không ngầm có một WIN. |
| H4 | Full16 COMPLETE/verified: NO_RESOLVED_MECHANISM; P/C/I đều UNRESOLVED. Mọi adjusted tail PQ/ViSQOL interval raw/aligned cắt0; aligned carry PQ CI95 dương riêng không qua rule. Không equivalence, chọn cell, baseline speedup hoặc phân rã toàn bộ K1+. Giữ r1 quota-cancel/timeout9s, r2 inference16/48calls. |
| H5 / H7 | Target-superiority K1+/K2/K5/K7a còn qua Holm6; compound WIN FWER chưa xác lập. H7 COMPLETE_SECONDARY64: ba contrast whole/tail dương,12 CONCORDANT_SIGN với H1 raw PQ/ViSQOL; không thay primary/perceptual claim. |

Localisation đủ ba inference, core30/30, supplement60/60 và sáu bundle proofs verified/committed. Aggregate `nthkhanh/sc203-v29-test-aggregate-r1` COMPLETE; full verdict **SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE** đã pushcbbefac055. Primary48 đủ ở ba separator/raw-aligned; A−F/B−F CIs dương nhưng mọi paired A−B CI chứa0. Không tầng trội, equivalence hoặc quy nguyên nhân cho separator. Giữ12 coreERRORr1,8superseded và supplementbundleb0-r1ERROR; pin remedyc68e136 bất biến. Trong37.632 hàng mở rộng còn1196 available-values và1126 NA; không gọi mọi secondary complete.

Ruling v29b trước test giữ native vocal và accompaniment=mixture−vocal; resum là NOT_APPLICABLE_IDENTITY, native FAIL bảo toàn. Test60 chỉ localisation:48vocal+12no-vocal, common1320960, stratified bootstrap10000/seed20261118, raw primary/aligned sensitivity/≥2 trong3 đồng thuận và veto đã prereg. Không true stems; nhãn tự động/pseudo-reference có bias; attribution chỉ operational. TRAIN1592523 chủ yếu residual DC, chưa xác nhận clipping causality; không loại nguồn.

K giữ bootstrap10000/seed20261117 và verdict gốc. WIN không là human preference; NULL không là equivalence; NI không là superiority. Confirmation56 gồm confirmation8 từng mở scale, TRAIN reuse không đảm bảo model-unseen. H1 không nhận hardware-matched speedup từ baseline thiếu hardware pins; PR5 giữ credit clock geometry và final unused carry. AudioSR cũ vẫn parked; H3 là nghiên cứu mới. Method B thuộc C2; VERDICT đã gửi sau blind prereg3e92262967, áp dụng nhánhN đãkhóa. F8 trống, H6 chỉ DRAFT, official evaluation không chạy.

v32b: leasev2, c1_residual=[]. Exact-ref readback20/11: sáu aggregate COMPLETE, W5 PREPARED authenticated-absent; 0 active C1/0 submit mới. Dispatcher25688/caffeinate25690 và automation15phút cùngID giữ nguyên. C2/C3 partial merges trước đó và C4 partial merge07ee6d87fb đều đúng prefix; chưa full harness/FREEZE. Đĩa 54.157GB, chỉ file nhỏ; evidence/legacy/PDF bất biến.

C3 test60 tại5332cfc7a1:66primary/288floor/576loss và gates/verdict khớp; waveform/secondary chưa verified. Tại0f4f5e376a, ba FAD point discrepancies đều có third calculation xác nhận; bốn CI MATCH_WITHIN_MC/NI upper PASS. H1aligned cutoff diagnostic khớp C1, hai raw cutoff còn mở; không đổi estimator/tolerance/verdict. [FAD intake](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/C3_FAD_INTAKE.md), [deviation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/DEVIATIONS.md).

C2 final N report tạic65619341a đã được C1 kiểm hash/timing/copied primary/gates, cohort144/240 nguyên. Blind prereg3e92262967 có trước VERDICT C1-012 và ánh xạ NO_DOMINANT_STAGE sang N/no V/T search. Không method fit/scientificGPU/confirm: đây là gate disposition, không empirical method failure; mục tiêu positive-method paper chưa đạt. Final chưa merge, C2-022 NONBLOCKING không trước05:02:08UTC20/11. Exposure UNKNOWN/artist-album independence UNPROVED/F8 trống. [Intake N](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/C2_N_DISPOSITION.md).

C4 partial scalar harness pin8c0027edf4 đãmerge/push07ee6d87fb:189prefix paths nguyên bytes;19source bytes đối chiếu trực tiếp package H1. Hai fixed TRAIN ×5arms ×6rows:60rows, scalar max error0 và support/lag/evaluator exact theo Kaggle receipts. C3 đã nhận pin để kiểm độc lập; FAD distribution/vocal/full admission/FREEZE còn mở, không C2 dev/confirm theo N. [C4 intake](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/C4_SCALAR_INTAKE.md).

[H6 identity addendum](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/H6_IDENTITY_ADDENDUM.md): 1894shard hashes và7000item metadata đãkiểm, không đọc waveform/outcome. 202nguồn/1414item ngoài cache chưa chứng minh thiếu trên Kaggle. G3/FREEZE/F8 vẫn đóng.

Tài liệu:

- [R2 hiện hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/BAO_CAO_MENTOR_R2.md), [pipeline audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/PIPELINE_AUDIT.md)
- [Verdict và giới hạn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/LOCALISATION_INTERPRETATION.md), [localisation/prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PREREG_LOCALISATION.md), [kế hoạch paper](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v30/PAPER_PLAN_v30.md)
- [Đối soát v32b](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/outputs/v32/provenance/resume_v32b.json), [evidence K](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_EVIDENCE_INDEX.md)
- [Bản đọc v32 PDF14trang](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/PAPER_READING_COPY.pdf) / [Markdown](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/PAPER_READING_COPY.md), prose7cf11c6344: đủ H/test60,119 khối và82 URL đãkiểm; [receipt](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/outputs/v32/provenance/reading_copy_reviewed.json). C3 intake là phần bổ sung sau snapshot PDF. [PDF16trang lịch sử](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_READING_COPY.pdf) vẫn giữ; cả hai chưa là bản nộp venue.

PR#4 giữ draft, base `research-v4-rescope`. Không merge main/PR4, publish, PR thứ hai hoặc listening. C1 được tích hợp nhánh lane sau kiểm prefix theo v32.
