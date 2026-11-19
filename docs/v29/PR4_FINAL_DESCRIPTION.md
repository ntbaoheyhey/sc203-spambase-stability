SC203 kiểm toán chính sách chunk của SonicMaster bằng can thiệp giữ weights và phép đo ghép cặp theo nguồn. K1+ cho bằng chứng cải thiện tail và runtime trong implementation ghim; sáu primary scale đã hoàn tất. v29b đang định vị lỗi vocal trên đúng test60 đã khóa. v30 bổ sung nghiên cứu PR5, độ dài/generality/cơ chế; chưa có H outcome.

| Track | Verdict và phạm vi đã khóa |
|---|---|
| K1+ | WIN TRAIN64; hai tail endpoints và năm whole NI gates PASS, runtime giảm. FAD chỉ NI. |
| K2 / K5 | WIN confirmation56, gain nhỏ và runtime tăng; K5 FAD xấu đi trong margin NI. |
| K3 | Raw NULL; aligned INCONCLUSIVE do last3 ViSQOL37/56. Pooled common INCOMPLETE, p0 không recompute. |
| K7a | WIN qua gain PQ nhỏ; ViSQOL/runtime CI cắt0. Runtime có bất đối xứng I/O, không xác nhận speedup. |
| K7b | NULL; hai primary CI âm, whole NI PASS, runtime tăng. |
| K6 / V0 / K4 | KILL oracle / KILL tested route / exploratory INCONCLUSIVE. |

K bootstrap10000/seed20261117, source units và estimator giữ nguyên. WIN không là perceptual preference; NULL không là equivalence; NI không là superiority. CI pointwise chưa có conditional/family-wise coverage, confirmation56 chứa confirmation8 từng mở scale. Target3s chưa có validation cảm nhận riêng. Không chạy lại K đã COMPLETE.

Ruling v29a/v29b trước test giữ native vocal, dựng accompaniment=mixture−vocal cho cả ba separator; native FAIL được bảo toàn, resum ghi NOT_APPLICABLE_IDENTITY. Diagnostic TRAIN1592523 cho thấy C không clipping ở ngưỡng đã kiểm và residual native chủ yếu DC; không loại nguồn hoặc sửa native vocal. HTDemucs/SCNet test60 COMPLETE và đã kiểm hashes; Mel r1 ERROR tuple/list settings trước input loop, remedy r2 đang RUNNING. Index/scoring chỉ mở sau đủ ba inference verified. Chưa có test60 A/B/F hoặc verdict. Scorer/aggregate khóa tại4c781f4644 trước outcomes: raw primary, aligned same-direction,≥2/3 concordance/veto, đủ48 vocal và bootstrap10000/seed20261118. Không true stems; nhãn tự động và pseudo-reference có bias; attribution chỉ operational.

Readiness vẫn **NOT_READY_FOR_TARGET_SUBMISSION**. H1 đã khóa prereg và adapter theo exact upstream PR5 `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`, giữ credit clock geometry. PR5/P5K1 có cùng plan trên input30s, alias đã khóa trước outcome;32/64 nguồn đã verified, scoring bắt đầu. Chưa có numerical H1 verdict, không claim incremental benefit hoặc hardware-matched speedup. AudioSR cũ park ở reserved-memory gate, không OOM hoặc quality verdict; H3 nếu mở là nghiên cứu mới. Method B chỉ thiết kế sau verdict test60. F8 trống; official test không chạy, ngoài60 không chạm.

Kiểm hiện hành: AST/scorer contract, hai inference60×5 metadata/hashes, exact refs và không duplicate; mọi numerical execution chỉ Kaggle. Một dispatcher có caffeinate; automation cùng ID/15 phút giữ nguyên. Account-pool cập nhật đồng thời được bảo toàn; localisation giữ owneraajayagh. Năm legacy dirty files không đổi. AGR43-C1 đóng1/1 với phạm vi được kiểm; D4 đã nhập/kiểm3 claims và giao correction1/1, AGR47 đã nhập/kiểm3 claims và giao correction1/1; default queue tiếp tục. L4/L5 và ba mock reviews đã ghi, không coi review giả lập là peer review thật.

Tài liệu chính:

- [R2 Markdown hiện hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/BAO_CAO_MENTOR_R2.md), [pipeline audit](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v26/PIPELINE_AUDIT.md)
- [Localisation và native appendix](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/LOCALISATION_REPORT.md), [hợp đồng scorer/aggregate](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/LOCALISATION_IMPLEMENTATION.md)
- [Verdicts và evidence K](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_EVIDENCE_INDEX.md), [kế hoạch v30](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v30/PAPER_PLAN_v30.md)
- [Bản đọc PDF16 trang, snapshot khoa học18/11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v29/PAPER_READING_COPY.pdf): chưa cập nhật tiến độ v29b/v30; không là bản nộp venue.

PR#4 giữ draft, base `research-v4-rescope`. Không merge, publish, PR thứ hai hoặc listening.
