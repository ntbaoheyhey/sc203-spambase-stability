SC203 kiểm toán chính sách chunk của SonicMaster bằng can thiệp giữ weights và phép đo ghép cặp theo nguồn. K1+ cho bằng chứng cải thiện tail và runtime trong implementation ghim; sáu primary scale đã hoàn tất. v29b đang định vị lỗi vocal trên đúng test60 đã khóa. v30 đã có H1 structural NULL, H2 census độ dài và H5 Holm hồi cứu; H1/H2 quality và generality/cơ chế chưa hoàn tất.

| Track | Verdict và phạm vi đã khóa |
|---|---|
| K1+ | WIN TRAIN64; hai tail endpoints và năm whole NI gates PASS, runtime giảm. FAD chỉ NI. |
| K2 / K5 | WIN confirmation56, gain nhỏ và runtime tăng; K5 FAD xấu đi trong margin NI. |
| K3 | Raw NULL; aligned INCONCLUSIVE do last3 ViSQOL37/56. Pooled common INCOMPLETE, p0 không recompute. |
| K7a | WIN qua gain PQ nhỏ; ViSQOL/runtime CI cắt0. Runtime có bất đối xứng I/O, không xác nhận speedup. |
| K7b | NULL; hai primary CI âm, whole NI PASS, runtime tăng. |
| K6 / V0 / K4 | KILL oracle / KILL tested route / exploratory INCONCLUSIVE. |

K bootstrap10000/seed20261117, source units và estimator giữ nguyên. WIN không là perceptual preference; NULL không là equivalence; NI không là superiority. CI pointwise chưa có conditional/family-wise coverage, confirmation56 chứa confirmation8 từng mở scale. Target3s chưa có validation cảm nhận riêng. Không chạy lại K đã COMPLETE.

Ruling v29a/v29b trước test giữ native vocal, dựng accompaniment=mixture−vocal cho cả ba separator; native FAIL được bảo toàn, resum ghi NOT_APPLICABLE_IDENTITY. Diagnostic TRAIN1592523 không xác nhận clipping, residual native chủ yếu DC; không loại nguồn. Ba inference test60 đã COMPLETE/verified, gồm Mel r2; r1 ERROR giữ nguyên. Scoring30core+60supplement đã commit và chạy theo routing sáu owner khóa. Snapshot19/11 09:32 UTC:0/30core và30/60supplement verified; chưa đủ90proof nên chưa test A/B/F/verdict. Raw primary, aligned same-direction,≥2/3concordance/veto,48vocal và bootstrap10000/seed20261118 giữ nguyên. Không true stems; nhãn tự động và pseudo-reference có bias; attribution chỉ operational.

H1 đủ64inference/hashverified: PR5/P5K1 có cùng plan[0,880640] ở input1323000, alias khóa trước outcome. Chín/16score shards verified; chưa full quality aggregate hoặc hardware-matched speedup. Exact upstream PR5 `cdf43061f2474e54ec91bd0b4903eb3e5d15a229` được credit clock geometry. H2-G census106558duration hợp lệ đã hoàn tất; H2-Q inferenceTRAIN16×6lengths verified và24score packages đã commit, chưa quality verdict. H5 COMPLETE: K1+/K2/K5/K7a target-superiority còn qua Bonferroni2endpoint/claim rồi Holm6; compound WIN FWER gồmNI/FAD và lịch sử selection chưa xác lập, verdict K không đổi.

H7 Zimtohrli secondary trên existingTRAIN64 đã prereg/pin trước số; environment build trên spareCPU, không fixture waveform hoặc inference mới. H6 candidate/pins/script metadata đã chuẩn bị, trạng thái DRAFT_G3_FREEZE_F8_PENDING. Readiness vẫn **NOT_READY_FOR_TARGET_SUBMISSION**. AudioSR cũ park, không OOM/quality verdict; H3 là nghiên cứu mới. MethodB chỉ sau verdict test60. F8 trống, official evaluation không chạy; không gọi official test pristine vì có phần đã được quan sát.

Verification: metadata/hashes/AST, source/submodule/archive pins, exactrefs/no duplicates; mọi waveform/model/metric/bootstrap ở Kaggle. Một dispatcher/caffeinate, lịch15phút cùngID giữ nguyên; không đổi localisation routing hoặc chạy lại K COMPLETE. Năm legacy dirtyfiles giữ hash. AGR43-C1/D4-C1/AGR47-C1 đã đóng sau kiểm độc lập; D6/D7/D9/D10 đã nhập SHA/kiểm3claims/file và giao đúng một correction/file. Literature/learning và mockreviews được phân biệt với peer review thật. R2 Markdown hiện hành; các PDF giữ ngày snapshot lịch sử.


Tài liệu chính:

- [R2 Markdown hiện hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/BAO_CAO_MENTOR_R2.md), [pipeline audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/PIPELINE_AUDIT.md)
- [Localisation và native appendix](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/LOCALISATION_REPORT.md), [hợp đồng scorer/aggregate](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/LOCALISATION_IMPLEMENTATION.md)
- [Verdicts và evidence K](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_EVIDENCE_INDEX.md), [kế hoạch v30](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v30/PAPER_PLAN_v30.md)
- [Bản đọc PDF16 trang, snapshot khoa học18/11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_READING_COPY.pdf): chưa cập nhật tiến độ v29b/v30; không là bản nộp venue.

PR#4 giữ draft, base `research-v4-rescope`. Không merge, publish, PR thứ hai hoặc listening.
