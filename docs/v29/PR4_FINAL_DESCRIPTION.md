v32: B do C2 là paper chính hướng ISMIR2027; A giữ audit trung thực/tích hợp hoặc bài ngắn. C1 tích hợp duy nhất; C3 kiểm độc lập. [Quyết định](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v32/DECISIONS.md).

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

Localisation có ba inference test60 verified, core30/30 và supplement60/60 score proofs. Bốn supplement bundles verified; final chỉ sau đủ90proof và sáu bundles, không subset verdict. Routing core nthkhanh/maitvng và final nthkhanh giữ nguyên. Giữ12 core ERROR r1,8 superseded và bundleb0-r1ERROR. Chín PREPARED được sửa riêng pin tài liệu lịch sử, giữ bytes/SHA/code/gate; admission sau commitc68e136.

Ruling v29b trước test giữ native vocal và accompaniment=mixture−vocal; resum là NOT_APPLICABLE_IDENTITY, native FAIL bảo toàn. Test60 chỉ localisation:48vocal+12no-vocal, common1320960, stratified bootstrap10000/seed20261118, raw primary/aligned sensitivity/≥2 trong3 đồng thuận và veto đã prereg. Không true stems; nhãn tự động/pseudo-reference có bias; attribution chỉ operational. TRAIN1592523 chủ yếu residual DC, chưa xác nhận clipping causality; không loại nguồn.

K giữ bootstrap10000/seed20261117 và verdict gốc. WIN không là human preference; NULL không là equivalence; NI không là superiority. Confirmation56 gồm confirmation8 từng mở scale, TRAIN reuse không đảm bảo model-unseen. H1 không nhận hardware-matched speedup từ baseline thiếu hardware pins; PR5 giữ credit clock geometry và final unused carry. AudioSR cũ vẫn parked; H3 là nghiên cứu mới. Method B chỉ thiết kế sau verdict test60. F8 trống, H6 chỉ DRAFT, official evaluation không chạy.

v31 exact-ref audit20:00UTC: {"RUNNING": 10, "COMPLETE": 1}; snapshot tuần tự, khôngduplicate/lỗi mới/activeGPU. Dispatcher25688/caffeinate25690 duy nhất; toàn bộ30core đã admit, cap5CPU/account. Commit trước admission, exact-ref guard trước mỗi submit; một dispatcher dưới caffeinate, automation cũ15phút cùngID. Mọi numerical execution trên Kaggle; Mac chỉ orchestration/metadata/hash/AST. D8-C1/D5-C1 đóng có exclusions; D11-C1/AGR48-C1 đã nhập SHA và đóng đúng một vòng sau kiểm ba claims/file; exclusions ghi riêng, không dùng toàn bảng HIGH làm evidence. Năm legacy dirty files giữ nguyên.

Tài liệu:

- [R2 hiện hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/BAO_CAO_MENTOR_R2.md), [pipeline audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/PIPELINE_AUDIT.md)
- [Localisation/prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PREREG_LOCALISATION.md), [kế hoạch paper](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v30/PAPER_PLAN_v30.md)
- [Đối soát v31](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/outputs/v31/provenance/wake_reconcile_20261120T014033Z.json), [evidence K](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_EVIDENCE_INDEX.md)
- [PDF16trang](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_READING_COPY.pdf) là snapshot18/11, chưa cập nhật tiến độ v29b/v30; không phải bản nộp venue.

PR#4 giữ draft, base `research-v4-rescope`. Không merge main/PR4, publish, PR thứ hai hoặc listening. C1 được tích hợp nhánh lane sau kiểm prefix theo v32.
