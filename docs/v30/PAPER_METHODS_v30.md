# Phương pháp bài A — miền áp dụng của chính sách dừng

Bản thảo ngày20/11/2026 giờ Việt Nam; H1 và H7 đã có full-cohort kết quả, H3 full16 đã hoàn tất: AudioSR/Resemble NULL raw/aligned, Apollo structural NULL và summary POLICY_CLASS_OBSERVED_QUALITY_MIXED. H4 full16 NO_RESOLVED_MECHANISM; H2-Q full16×6 WIN_SHORT_GRID. Các biểu thức dưới đây là phân tích source và hình học, không là thí nghiệm mới hoặc thay đổi prereg. [Kế hoạch bằng chứng](PAPER_PLAN_v30.md) giữ trạng thái NOT_READY_FOR_TARGET_SUBMISSION. Bài B thuộc C2 theo v32; blind prereg đã push trước VERDICT C1-012 và dẫn tới N/no V/T search. Báo cáo N đã hoàn tất; chưa có phương pháp B được fit/đánh giá.

## 1. Input coverage và valid output là hai điều kiện riêng

Xét input dài T mẫu, cửa sổ input L mẫu và stride S với0<S<L. Vòng lặp lấy mọi start<T tạo `ceil(T/S)` chunks. Nếu mỗi chunk thực sự tạo valid output trên toàn cửa sổ tương ứng, số chunks tối thiểu phủ input là `1 + ceil(max(0,T−L)/S)`. Chênh giữa hai số chỉ mô tả các calls dư về **input coverage**. Nó chưa chứng minh có thể bỏ call mà vẫn bảo toàn valid output, reference clock hoặc stitch.

Ví dụ source đã khóa, không phải phép đo mới: nominal SonicMaster30s/stride20s với input30s cho hai starts0/20s, dù cửa sổ đầu đã phủ input. Nhưng decoder thực của setup này trả1320960 mẫu thay vì nominal1323000. PR5 đặt chunk/stride theo native clock1320960/880640; input30s vẫn cần hai chunks để phủ2040 mẫu cuối. Vì vậy H1 không crop input để tạo incremental gain: PR5+K1+ và PR5 có cùng plan trên miền đã khóa. [H1 prereg](prereg/H1.md), [PR5 source readback](../../outputs/v30/provenance/upstream_pr5/readback.json).

Điều kiện loại một chunk phải xét hợp các vùng output hợp lệ theo cùng clock, không chỉ `start+input_window>=T`. Delay, crop vùng context, resampling và fixed-size decoder output có thể làm hai điều kiện khác nhau. Đây là lý do audit code trong D6 không coi mọi `range(0,T,hop)` là defect. Một source pattern chỉ tạo candidate cho can thiệp ghép cặp; bằng chứng về hại/lợi phải đến từ outcome đã khóa.

## 2. Can thiệp là chính sách thực thi đầy đủ

K1+ so S_on với S_off giữ weights và settings ghim. Loại một start làm thay đổi số flow/decode calls, việc pad phần input cuối, carry đi vào call đó và các phép stitch phụ thuộc chunk cuối. Runtime và quality là effect của toàn policy trong implementation, không tự là effect riêng của FLOPs hoặc zero-padding. Quy tắc common support giúp tránh chấm phần không có ở một arm, nhưng không xóa khác biệt clock hoặc làm hai policy đồng nhất.

H1 đối chiếu PR5 nhằm tách credit clock fix upstream khỏi bằng chứng stopping-policy. PR5 giữ unused final carry trong code ghim; báo timing scope này. Baseline cũ thiếu hardware pins nên không gọi so sánh PR5–baseline là hardware-matched speedup. H2-Q giữ lưới độ dài khóa trước số, còn H2-G chỉ tính prevalence hình học từ duration metadata FMA; tỉ lệ catalog có extra starts không phải tỉ lệ người dùng được cải thiện hoặc tỉ lệ audio bị lỗi.

| Nghiên cứu | Can thiệp / đối chứng | Điều có thể kết luận khi đủ evidence | Điều không được suy |
|---|---|---|---|
| K1+ | Nominal full loop→coverage stopping trong setup ghim | Paired tail/whole quality và runtime trên TRAIN64 | Natural full-song hoặc mọi codec |
| H1 | Baseline, PR5, K1+, PR5+K1+ | Vai trò clock và phần thêm của K1+ trong miền30s | Clock fix là novelty SC203 |
| H2 | Sáu độ dài TRAIN16; census metadata riêng | Effect theo độ dài; prevalence của plan theo clock | Geometry là quality gain |
| H3 | Hai configured positives và Apollo negative | Paired replication hoặc mixed outcomes đúng rule | Prevalence toàn audio ecosystem hoặc ranking model |
| H4 | Pad×carry ở final chunk, first chunk cố định | Conditional sensitivity P/C/I | Phân rã toàn bộ nguyên nhân K1+ hoặc causal perception |

## 3. Generality có đối chứng và phạm vi cấu hình

H3 chọn AudioSR/Resemble và Apollo trước outcome, cùng16 TRAIN sources/prefix28s và chunk15s/overlap2s. Hai positive plans0/13/26s so0/13s; Apollo vốn có0/13s và ghi structural alias. Không chạy hai output giống nhau rồi giả chúng là replication độc lập. Apollo aggregate đã verified ghi chênh0/CI[0;0] do alias; control này không hiệu chuẩn false-positive rate của metric hoặc bootstrap. [Kết quả và phạm vi](H3_REPORT.md). Giữ native preprocessing/stitch; mono conversion và resampling đã pin theo model. Vì representation khác nhau, chỉ đọc paired deltas trong mỗi model.

Resemble dùng low-level context khác defaults wrapper và speech enhancer được thử trên music; Apollo chỉ là option chunk của source đã pin. AudioSR study cũ vượt gate reserved14GiB vẫn giữ nguyên; H3 là nghiên cứu mới dùng actual-device feasibility trước quality. Ba source commits/weights/runtime pins và giới hạn đều ở [H3 prereg](prereg/H3.md). AudioSR/Resemble full16 đều NULL raw/aligned dù runtime giảm; Resemble whole ViSQOL NI FAIL. Summary POLICY_CLASS_OBSERVED_QUALITY_MIXED là nhánh prereg bao gồm cả hai NULL, không replicated quality benefit. Kết quả thu hẹp claim; không sửa rule hoặc chọn lại model sau số.

## 4. Cơ chế và phép đo

H4 cố định saved first decoded chunk và baseline Z1; ba cells còn lại thay reflect/zero và carry ON/OFF ở final chunk. P/C/I là các contrast factorial trên metric, không tham số VAE/transformer được nhận dạng trực tiếp. Chiều effect được khóa để đọc theo đúng sign; cả PQ/ViSQOL và raw/aligned phải qua adjusted intervals mới resolved. Full16 cho NO_RESOLVED_MECHANISM: cả ba contrasts đều UNRESOLVED; aligned carry PQ CI95 dương riêng lẻ không qua adjusted rule và không cùng ViSQOL. Các whole trade-offs không dùng chọn cell đẹp. H4 không so runtime reuse-first-chunk với full baseline để nhận speedup. [H4 prereg](prereg/H4.md), [kết quả](H4_REPORT.md).

Nhãn WIN của K/H3 là quy tắc metric và non-inferiority đã prereg, không human preference. Các CI dùng đơn vị nguồn; windows, variants và embedding dimensions không làm tăng n. H5 chỉ hiệu chỉnh sáu target-superiority claims hồi cứu, không xác lập FWER cho composite WIN hoặc toàn lịch sử pilot/selection. H7 Zimtohrli là secondary, có DTW/energy adjustment nội bộ; nó không thay raw primary hoặc tự xác nhận perceptual gain.

Localisation v29 là nghiên cứu riêng: test60 khóa để định vị operational paths bằng pseudo-stems. Native FAIL, nhãn tự động, shared separator bias và thiếu true stems được giữ. Resum identity từ residual accompaniment không đo stem accuracy. Không dùng test60 chọn cấu hình bài A hoặc coi nó là official evaluation; F8 vẫn trống.

## 5. Đơn vị bất định và timing

Source-bootstrap mô tả biến động giữa các nguồn trong cohort tái dùng, có điều kiện trên checkpoint, seed và settings ghim. Nó không phải phân phối qua lần train, seed sinh hoặc hardware. Đối chiếu policy ở hai model H3 là hai phép đo trong cấu hình cụ thể; không biến n=16 thành mẫu đại diện mọi implementation.

H3 counterbalance arm order theo cohort index, đồng thời chia worker theo chính parity đó: worker0 S_off→S_on, worker1 S_on→S_off. Mỗi source pair ở cùng GPU nhưng order gắn với worker; không nhận dạng riêng order effect. Timing giữ export/setup scope đã prereg, không hậu kiểm để trừ chi phí hoặc sửa CI. Apollo chỉ một execution với alias; structural NULL không là hai timing replicates. [Evidence metadata](../../outputs/v31/provenance/h3_runtime_design_readback.json).

## 6. Bản đồ uncertainty của từng nghiên cứu

| Nghiên cứu | Đơn vị và phạm vi bất định | Điều giữ ngoài claim |
|---|---|---|
| H1 | Source-bootstrap64, CI pointwise; incremental alias là identity đại số | Không FWER chung, không equivalence từ alias |
| H2-Q | Source-bootstrap16, cùng draws cho sáu lengths; gate grid riêng | Không coi sáu prefixes là sáu cohort độc lập hoặc prevalence quality |
| H3 | Source-bootstrap16/model, cùng nguồn và recipe đã khóa | Không prevalence ecosystem hoặc sampling qua checkpoints/seeds |
| H4 | Sáu raw endpoints P/C/I×PQ/ViSQOL; percentile adjusted0.05/12 và1−0.05/12, thêm aligned agreement | Bootstrap không có finite-sample exact FWER; không chọn cell |
| H5 | Bonferroni2 trong mỗi target claim, Holm trên sáu claims | Calibration p xấp xỉ; whole NI/FAD và selection history chưa được bảo đảm cùng |
| H7 | Source-bootstrap64, ba contrasts×hai vùng (6 endpoints);12 sign comparisons với hai metrics H1 | Không12 replication hoặc perceptual validation |

Bảng đọc theo các prereg đã commit, không tạo phép kiểm mới. [H5](H5_REPORT.md), [H7](H7_REPORT.md), [nguồn và suy luận L6](LEARNING_v30.md).

FAD dùng đúng cohort size và pinned estimator của từng prereg. Cùng nguồn/cùng draws giúp giữ cặp, nhưng không chứng minh bias hữu hạn triệt tiêu giữa arms;10000draws không tăng số nguồn hoặc thực hiện FAD∞. Vì vậy FAD NI là kết luận theo margin của estimator đã khóa, không chứng nhận perceptual equivalence. [Nguồn và suy luận L5/L6](LEARNING_v30.md).

## 7. Triển khai số học FAD và kiểm chứng độc lập

Các số FAD C1 được báo theo pinned estimator: float64, sample covariance ddof1, đối xứng hóa ma trận rồi eigendecomposition. Mỗi căn ma trận PSD cắt eigenvalues dưới `10*eps64*d*max(lambda_max,1)` về0. Code gốc `pinned_fad.py` SHA256 `1254703c13b182adb00cce42bba755181cb0d40c93f146b050abbd9f2524e1be` được giải mã/kiểm bằng AST, không chạy trên Mac.

C3 có ba point ngoài tolerance tương đối đã khóa, xác nhận bằng phép tính thứ ba; bốn CI vẫn MATCH_WITHIN_MC và NI upper PASS. Cả ba diagnostic tại ca4be529ae tái lập số C1 khi áp cutoff quan sát; đây là kiểm implementation, không phải evidence thống kê độc lập. Vì vậy mathematical-formula agreement không được mô tả là machine-point identity. Giữ point/CI/verdict C1 gốc, ghi riêng point C3 tại [intake](../v32/C3_FAD_INTAKE.md) và [deviation](../v32/DEVIATIONS.md). Không hậu kiểm đổi cutoff, tolerance hoặc estimator để làm PASS.

Kiểm chứng scalar bổ sung của C3 ghim mã trước execution, dùng source-bootstrap10.000 draws/seed20261119, mean/CI và gate đã khóa cho H2-Q/H3/H4/H7. C1 kiểm exact source, input/output hashes và payload bằng AST; không thực thi numerical code trên Mac. Phạm vi kết quả và phần chưa chứng nhận được ghi tại [intake](../v32/C3_SECONDARY_INTAKE.md). Đây là audit của nghiên cứu đã hoàn tất, không thiết kế lại estimator hoặc cohort.

## Phạm vi audit sau outcome

C3 tại `b4586170bac3`: tám tail vectors K1/H1 giữ cận dưới dương sau LOO và loại1/2/4/8 effect lớn nhất; chỉ độ nhạy sau outcome, chưa full NI/compound WIN hoặc perceptual validation. Raw C4 có30Mel-SSIM/30KL MATCH_INDEPENDENT ở tolerance đãkhóa; loại PQ/ViSQOL/aligned/FAD/vocal/full harness. [Intake](../v32/C3_ROBUSTNESS_INTAKE.md).

C1 kiểm frozen package theo source/hash tại submission; source revision về sau được ghi riêng, không ép package lịch sử giống mã mới. Không thay estimator, tolerance, cohort hoặc verdict. H6 có một khác biệt export contract trong cached source: PCM_16 so với candidate snapshot FLOAT. Chưa live runtime/output-byte proof, không whole-cohort ruling hoặc quyền reuse/recompute; F8 trống. [Audit nguồn](../v32/H6_EXPORT_COMPATIBILITY.md).

## Điểm vào tái lập hiện hành

[Hướng dẫn Paper A](../v32/PAPER_A_REPRODUCTION.md) khóa riêng commit nguồn H5 và reference outputs, private input/version/hash, CPython3.13.16, ABI/dependencies và expected artifact/scientific-field checks. [Replay đã kiểm](../v32/C3_REPRODUCTION_INTAKE.md) chỉ là nguyên mã từ source snapshot trên Kaggle; private-repository checkout và đường README mới chưa được chạy end-to-end. Source parity FAD C4 không thay các phép tính độc lập C3 hoặc ba point discrepancies. Không rerun completed K/H từ tài liệu này.
