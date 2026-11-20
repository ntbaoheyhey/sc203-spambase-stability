---
title: "SonicMaster: audit có đối chứng và định vị vocal"
subtitle: "Bản đọc nội bộ v32 - chưa phải bản nộp venue"
author: "SC203 / C1"
date: "20/11/2026"
documentclass: article
papersize: a4
fontsize: 10pt
geometry: margin=18mm
mainfont: Times New Roman
sansfont: Arial
monofont: Menlo
colorlinks: true
toc-title: "Mục lục"
header-includes:
  - \emergencystretch=4em
  - \AtBeginDocument{\raggedright}
  - \setlength{\parskip}{0.35em}
---

\clearpage

Bài B do C2 sở hữu là paper chính theo quyết định v32. Tài liệu này tập hợp
phần audit A và localisation của C1; chưa mô tả hoặc chọn phương pháp B.
Hồ sơ vẫn **NOT_READY_FOR_TARGET_SUBMISSION**. F8 trống; test60 chỉ được dùng
định vị lỗi, không tune, chọn phương pháp hoặc đánh giá official.

Đây là bản đọc từ prose đã commit và kết quả Kaggle đã verified. Không có metric,
bootstrap hoặc waveform mới trên Mac. Các liên kết ghim snapshot nguồn; báo cáo
gốc giữ đầy đủ tables, missingness, prereg và mọi giới hạn khoa học.

Snapshot nguồn: [7cf11c6344fe](https://github.com/ntbaoheyhey/sc203-spambase-stability/commit/7cf11c6344fee590a014a5447121fd44b2e97bb6).


# Tóm tắt

Chính sách chia đoạn có thể thay đổi đầu ra và chi phí của một mô hình phục hồi âm nhạc dù weights không đổi. Chúng tôi kiểm toán implementation SonicMaster đã ghim bằng can thiệp ghép cặp theo nguồn trên TRAIN, với cohort, support và quy tắc quyết định khóa trước kết quả. Đối chứng upstream làm thu hẹp kết luận: PR5 đã cải thiện chất lượng so với baseline trên64 nguồn, còn thêm K1+ vào PR5 có cùng execution plan trên toàn bộ input30s. Vì vậy dữ liệu này không xác lập một phương pháp cải thiện thêm trên PR5. [H1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H1_REPORT.md).

So với vòng lặp baseline còn xử lý chunk dư, K1+ tăng tail PQ+0,307 [CI95:0,230;0,396], ViSQOL+0,221 [0,185;0,258] và đạt năm whole non-inferiority gates trên64 nguồn. Contrast đo toàn bộ hệ quả của stopping policy, chưa cô lập padding hay carry. H2 trên16 TRAIN tái dùng đạt WIN_SHORT_GRID ở hai trong ba độ dài mới:25s và29,9s WIN,20,1s NULL;10/20s là controls identity. Census FMA ghi khoảng49–50% catalog có chunk dư theo hai clock, nhưng prevalence hình học không là tỷ lệ bài được cải thiện hoặc speedup. [K1+](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/K1PLUS_SCALE_VERDICT.md), [H2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H2_REPORT.md).

Kiểm tra hai implementation khác cho AudioSR và Resemble đều NULL theo quality gate, dù paired runtime giảm; Resemble còn không đạt whole ViSQOL non-inferiority. Apollo là đối chứng structural NULL. Factorial pad×carry trên16 TRAIN cho NO_RESOLVED_MECHANISM, chưa phân giải nguyên nhân của hiệu ứng SonicMaster. Những kết quả âm là phần chính của audit, không được thay bằng claim generality chất lượng hoặc causal attribution. [H3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md), [H4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H4_REPORT.md).

Các phân tích bổ sung báo gain nhỏ và trade-off ở những nhánh K khác, cùng multiplicity và metric concordance có phạm vi giới hạn. TRAIN được tái dùng, CI chủ yếu pointwise, FAD còn bias hữu hạn và không có human listening. Test60 chỉ dùng định vị vocal theo prereg; native TRAIN FAIL và residual-mode deviation được giữ minh bạch. Full test60 cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE: cả hai path vượt envelope nhưng paired distance A−B CI chứa0 ở cả ba separator/raw-aligned, nên chưa xác định được tầng trội. Bằng chứng hỗ trợ audit implementation có đối chứng và miền hiệu lực hẹp; chưa hỗ trợ phương pháp mới, xác nhận cảm nhận hoặc đánh giá official test. [Evidence](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_EVIDENCE_INDEX.md), [localisation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LOCALISATION_REPORT.md).


# Vấn đề và prior art

Trong pipeline SonicMaster được khảo sát, chất lượng đầu ra phụ thuộc cả vào mô hình đã huấn luyện và cách triển khai suy luận. Vòng lặp chia chunk có thể tiếp tục xử lý khi chunk trước đã phủ hết input; encode/decode có thể tạo support khác chiều dài đầu vào; chính sách biên độ, lưới tích phân và cách truyền thông tin giữa các chunk cũng xác định tín hiệu được xuất. Vì những thao tác này nằm ở các tầng khác nhau, một chênh lệch metric đầu ra chưa đủ để quy lỗi cho một tầng hoặc nhận nó là tiến bộ của mô hình. SC203 đặt câu hỏi cụ thể: trong implementation đã ghim, can thiệp nào có bằng chứng ghép cặp về metric và runtime, và bằng chứng đó cho phép kết luận tới đâu?

Nghiên cứu giữ weights cố định và thay từng cơ chế theo các đối chứng đã khóa. Thay đổi hình học clock được phân biệt với chính sách dừng sau khi đã phủ tín hiệu. Độ dài export đầy đủ được phân biệt với chất lượng ở đuôi. Hiệu ứng conditioning bằng carry latent được phân biệt với fusion trên cùng lưới và initialization. Những phân biệt này xác định contrast cần đo; chúng không tự bảo đảm rằng một can thiệp sẽ có lợi. [Đối chứng và miền áp dụng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_METHODS_DRAFT.md).

## Phần đóng góp có bằng chứng

Kết quả chính là phép cô lập chunk dư cùng so sánh quality/runtime theo nguồn trên cohort TRAIN đã khóa. K1+ cho thấy chính sách dừng trong cấu hình này cải thiện các endpoint đuôi đã chọn và giảm chi phí suy luận. K2 và K5 cho gain metric nhỏ với chi phí/trade-off riêng; K7a đạt WIN qua PQ nhỏ khi bỏ carry trên proxy, với ViSQOL và runtime CI cắt 0. K3 và K7b không đạt quy tắc WIN trên endpoint chính; các kết quả âm được giữ cạnh kết quả dương. [Các verdict và CI](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/PAPER_RESULTS_DRAFT.md).

Phần phương pháp báo tường minh đơn vị nguồn, support của metric, lựa chọn pilot, continuation, missingness và phạm vi bootstrap. Đây là cách làm cho bằng chứng có thể kiểm lại, chưa phải một estimator mới hoặc chứng minh coverage sau mọi bước chọn. Các receipt nối package đã commit với source/cohort hashes và kết quả Kaggle; lịch sử này không được gọi là đăng ký trước qua một registry độc lập. [Phương pháp và chronology](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_METHODS_DRAFT.md).

Theo câu hỏi của mentor về vocal, nghiên cứu kiểm điều kiện dùng separator làm công cụ định vị lỗi. Native TRAIN screen không đủ hai model; v29b khóa deviation trước test, giữ native vocal và dựng accompaniment residual cho cả ba model. Full test60 đã verified/committed với SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE: primary đủ48 vocal, cả hai path vượt envelope nhưng paired A−B CI chứa0 ở cả ba separator/raw-aligned. Native FAIL được giữ; residual identity không là accuracy evidence. Chưa quy lỗi VAE/restoration path hoặc giọng robot. [Báo cáo localisation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LOCALISATION_REPORT.md), [ruling](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/TEST_SUBSET_RULING.md).

## Ranh giới với prior art và kết luận rộng

Upstream SonicMaster PR5 đã nêu shortfall và đề xuất clock geometry trước SC203. Đóng góp dự kiến của SC203 là cô lập chính sách chunk dư và đo tác động ghép cặp trong implementation đã thử; không nhận phát hiện hình học đó là mới. [Đối chiếu revision đã ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v27/UPSTREAM_PRIOR_ART.md).

Paper SonicMaster cũng đã đặt vấn đề latent artifacts và độ nhất quán khi nối đoạn. SC203 không nhận phát hiện vấn đề này là mới hoặc dùng nhận định của tác giả thay bằng chứng attribution; [đối chiếu phạm vi với v5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LEARNING_v29.md).

[A²SB v2, §3.6](https://arxiv.org/html/2501.11311v2) đã dùng các cửa sổ chồng lấn và gộp output trong từng bước sampling. K7b là một adaptation với matched controls trên latent SonicMaster, không là phát minh consensus cho audio. NULL của K7b cũng không phải replication phủ định A²SB: representation và thuật toán khác nhau. [Đối chiếu mã và phạm vi](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v26/learn/K7_PRIOR_ART_UPDATE.md).

Trong MIR, [mir_eval](https://colinraffel.com/publications/ismir2014mir_eval.pdf) đối chiếu các implementation metric; [mir_ref](https://arxiv.org/html/2312.05994v1) làm minh bạch các thành phần đánh giá representation. Đây là các tiền lệ phần mềm có phạm vi riêng, không chứng minh contribution hoặc mức sẵn sàng của SC203. [Kiểm nguồn độc lập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/AGR46_C1_REVIEW.md).

Các kết luận hiện tại giới hạn ở metric dự đoán và runtime của setup đã kiểm. H1 đã xác nhận PR5 thắng baseline theo metrics, còn PR5+strict stopping có cùng plan với PR5 ở input30s; H2-G là census geometry riêng. H3 mới đã hoàn tất trên16 nguồn: AudioSR và Resemble đều NULL raw/aligned, Apollo structural alias NULL. Hai ứng viên giảm runtime nhưng không có replicated quality benefit; Resemble còn không đạt whole ViSQOL NI. AudioSR study cũ giữ park. K7 là proxy ghép variants; không có listening hoặc detector robotic đã validate. Framing thích hợp là audit pipeline có controls và kết quả âm, chưa đủ hồ sơ target venue. [Kế hoạch claim/evidence](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/PAPER_PLAN_v30.md), [H3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md), [readiness](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_READINESS.md).


# Phương pháp và phạm vi bất định

Bản thảo ngày20/11/2026 giờ Việt Nam; H1 và H7 đã có full-cohort kết quả, H3 full16 đã hoàn tất: AudioSR/Resemble NULL raw/aligned, Apollo structural NULL và summary POLICY_CLASS_OBSERVED_QUALITY_MIXED. H4 full16 NO_RESOLVED_MECHANISM; H2-Q full16×6 WIN_SHORT_GRID. Các biểu thức dưới đây là phân tích source và hình học, không là thí nghiệm mới hoặc thay đổi prereg. [Kế hoạch bằng chứng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/PAPER_PLAN_v30.md) giữ trạng thái NOT_READY_FOR_TARGET_SUBMISSION. Bài B thuộc C2 theo v32; prereg mù của C2 phải commit/push trước khi C1 gửi verdict localisation test60.

## 1. Input coverage và valid output là hai điều kiện riêng

Xét input dài T mẫu, cửa sổ input L mẫu và stride S với0<S<L. Vòng lặp lấy mọi start<T tạo `ceil(T/S)` chunks. Nếu mỗi chunk thực sự tạo valid output trên toàn cửa sổ tương ứng, số chunks tối thiểu phủ input là `1 + ceil(max(0,T−L)/S)`. Chênh giữa hai số chỉ mô tả các calls dư về **input coverage**. Nó chưa chứng minh có thể bỏ call mà vẫn bảo toàn valid output, reference clock hoặc stitch.

Ví dụ source đã khóa, không phải phép đo mới: nominal SonicMaster30s/stride20s với input30s cho hai starts0/20s, dù cửa sổ đầu đã phủ input. Nhưng decoder thực của setup này trả1320960 mẫu thay vì nominal1323000. PR5 đặt chunk/stride theo native clock1320960/880640; input30s vẫn cần hai chunks để phủ2040 mẫu cuối. Vì vậy H1 không crop input để tạo incremental gain: PR5+K1+ và PR5 có cùng plan trên miền đã khóa. [H1 prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/prereg/H1.md), [PR5 source readback](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v30/provenance/upstream_pr5/readback.json).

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

H3 chọn AudioSR/Resemble và Apollo trước outcome, cùng16 TRAIN sources/prefix28s và chunk15s/overlap2s. Hai positive plans0/13/26s so0/13s; Apollo vốn có0/13s và ghi structural alias. Không chạy hai output giống nhau rồi giả chúng là replication độc lập. Apollo aggregate đã verified ghi chênh0/CI[0;0] do alias; control này không hiệu chuẩn false-positive rate của metric hoặc bootstrap. [Kết quả và phạm vi](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md). Giữ native preprocessing/stitch; mono conversion và resampling đã pin theo model. Vì representation khác nhau, chỉ đọc paired deltas trong mỗi model.

Resemble dùng low-level context khác defaults wrapper và speech enhancer được thử trên music; Apollo chỉ là option chunk của source đã pin. AudioSR study cũ vượt gate reserved14GiB vẫn giữ nguyên; H3 là nghiên cứu mới dùng actual-device feasibility trước quality. Ba source commits/weights/runtime pins và giới hạn đều ở [H3 prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/prereg/H3.md). AudioSR/Resemble full16 đều NULL raw/aligned dù runtime giảm; Resemble whole ViSQOL NI FAIL. Summary POLICY_CLASS_OBSERVED_QUALITY_MIXED là nhánh prereg bao gồm cả hai NULL, không replicated quality benefit. Kết quả thu hẹp claim; không sửa rule hoặc chọn lại model sau số.

## 4. Cơ chế và phép đo

H4 cố định saved first decoded chunk và baseline Z1; ba cells còn lại thay reflect/zero và carry ON/OFF ở final chunk. P/C/I là các contrast factorial trên metric, không tham số VAE/transformer được nhận dạng trực tiếp. Chiều effect được khóa để đọc theo đúng sign; cả PQ/ViSQOL và raw/aligned phải qua adjusted intervals mới resolved. Full16 cho NO_RESOLVED_MECHANISM: cả ba contrasts đều UNRESOLVED; aligned carry PQ CI95 dương riêng lẻ không qua adjusted rule và không cùng ViSQOL. Các whole trade-offs không dùng chọn cell đẹp. H4 không so runtime reuse-first-chunk với full baseline để nhận speedup. [H4 prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/prereg/H4.md), [kết quả](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H4_REPORT.md).

Nhãn WIN của K/H3 là quy tắc metric và non-inferiority đã prereg, không human preference. Các CI dùng đơn vị nguồn; windows, variants và embedding dimensions không làm tăng n. H5 chỉ hiệu chỉnh sáu target-superiority claims hồi cứu, không xác lập FWER cho composite WIN hoặc toàn lịch sử pilot/selection. H7 Zimtohrli là secondary, có DTW/energy adjustment nội bộ; nó không thay raw primary hoặc tự xác nhận perceptual gain.

Localisation v29 là nghiên cứu riêng: test60 khóa để định vị operational paths bằng pseudo-stems. Native FAIL, nhãn tự động, shared separator bias và thiếu true stems được giữ. Resum identity từ residual accompaniment không đo stem accuracy. Không dùng test60 chọn cấu hình bài A hoặc coi nó là official evaluation; F8 vẫn trống.

## 5. Đơn vị bất định và timing

Source-bootstrap mô tả biến động giữa các nguồn trong cohort tái dùng, có điều kiện trên checkpoint, seed và settings ghim. Nó không phải phân phối qua lần train, seed sinh hoặc hardware. Đối chiếu policy ở hai model H3 là hai phép đo trong cấu hình cụ thể; không biến n=16 thành mẫu đại diện mọi implementation.

H3 counterbalance arm order theo cohort index, đồng thời chia worker theo chính parity đó: worker0 S_off→S_on, worker1 S_on→S_off. Mỗi source pair ở cùng GPU nhưng order gắn với worker; không nhận dạng riêng order effect. Timing giữ export/setup scope đã prereg, không hậu kiểm để trừ chi phí hoặc sửa CI. Apollo chỉ một execution với alias; structural NULL không là hai timing replicates. [Evidence metadata](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v31/provenance/h3_runtime_design_readback.json).

## 6. Bản đồ uncertainty của từng nghiên cứu

| Nghiên cứu | Đơn vị và phạm vi bất định | Điều giữ ngoài claim |
|---|---|---|
| H1 | Source-bootstrap64, CI pointwise; incremental alias là identity đại số | Không FWER chung, không equivalence từ alias |
| H2-Q | Source-bootstrap16, cùng draws cho sáu lengths; gate grid riêng | Không coi sáu prefixes là sáu cohort độc lập hoặc prevalence quality |
| H3 | Source-bootstrap16/model, cùng nguồn và recipe đã khóa | Không prevalence ecosystem hoặc sampling qua checkpoints/seeds |
| H4 | Sáu raw endpoints P/C/I×PQ/ViSQOL; percentile adjusted0.05/12 và1−0.05/12, thêm aligned agreement | Bootstrap không có finite-sample exact FWER; không chọn cell |
| H5 | Bonferroni2 trong mỗi target claim, Holm trên sáu claims | Calibration p xấp xỉ; whole NI/FAD và selection history chưa được bảo đảm cùng |
| H7 | Source-bootstrap64, ba contrasts×hai vùng (6 endpoints);12 sign comparisons với hai metrics H1 | Không12 replication hoặc perceptual validation |

Bảng đọc theo các prereg đã commit, không tạo phép kiểm mới. [H5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H5_REPORT.md), [H7](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H7_REPORT.md), [nguồn và suy luận L6](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/LEARNING_v30.md).

FAD dùng đúng cohort size và pinned estimator của từng prereg. Cùng nguồn/cùng draws giúp giữ cặp, nhưng không chứng minh bias hữu hạn triệt tiêu giữa arms;10000draws không tăng số nguồn hoặc thực hiện FAD∞. Vì vậy FAD NI là kết luận theo margin của estimator đã khóa, không chứng nhận perceptual equivalence. [Nguồn và suy luận L5/L6](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/LEARNING_v30.md).


# Kết quả có đối chứng upstream

Bản thảo20/11/2026, chỉ tổng hợp các aggregate đủ cohort đã verified. Các số dưới đây được chép và làm tròn từ báo cáo Kaggle; không chạy lại metric hoặc bootstrap. [Kết quả K](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/PAPER_RESULTS_DRAFT.md) giữ verdict gốc; [methods v30](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/PAPER_METHODS_v30.md) mô tả các nghiên cứu bổ sung. H2-Q đã có aggregate WIN_SHORT_GRID; localisation test60 đã cho NO_DOMINANT_STAGE và H6/F8 chưa cho phép official evaluation. Vì vậy đây chưa là kết quả xác nhận cuối của phương pháp.

## 1. Đối chứng upstream thu hẹp claim incremental

Trên64 nguồn TRAIN tái dùng, PR5 cải thiện so với baseline theo cả primary raw và aligned sensitivity. Raw tail PQ tăng0,250546 [CI95:0,183708;0,327760] và tail ViSQOL tăng0,196547 [0,162861;0,232092]. Cả năm whole non-inferiority gates đều đạt. Whole FAD có delta−0,001353 [−0,008967;0,005101]: đạt NI theo margin đã khóa, chưa có superiority. Các endpoint/runtime đủ64, không missing. [H1: bảng đầy đủ và proof](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H1_REPORT.md).

Tuy nhiên, strict stopping thêm vào PR5 không đổi execution plan ở input30s đã khóa. Native clock của PR5 dùng chunk1320960 và stride880640; input1323000 vẫn cần hai starts0/880640. PR5+K1+ alias chính waveform và timing record của PR5 trên64 nguồn, cho `NULL_STRUCTURAL_IDENTICAL_PLAN`. Delta0 và CI[0;0] biểu diễn identity cấu trúc, không phải hai execution độc lập hoặc kiểm định equivalence.

Contrast K1+ nominal−PR5 đã prereg cho mục đích mô tả: raw tail PQ+0,056507 [0,014000;0,108347], ViSQOL+0,024073 [0,007869;0,042346]. Các khoảng này không đo lợi ích incremental của PR5+K1+−PR5. Common support1320960 loại2040 mẫu cuối mà K1+ nominal không có valid output; kết quả không chứng minh fidelity toàn input. Runtime PR5−baseline là+0,548976 [0,036904;1,167875] s/source, nhưng baseline lịch sử thiếu hardware pins và PR5 giữ final unused carry/export. Không nhận hardware-matched speedup hoặc tác dụng riêng của clock từ timing này.

## 2. Prevalence hình học có mẫu số riêng

H2-G đọc duration metadata của catalog FMA:106558/106574 ID hợp lệ;16 duration bằng0 được giữ trong danh sách invalid. Với nominal clock,52531 tracks (49,2980%) có một chunk dư theo quy tắc input coverage. Với native PR5 clock, con số là53484 (50,1924%). Tỷ lệ calls dư tương ứng chỉ3,4316% và3,4779% trên tổng calls gốc. [H2-G: census, bins, sensitivity±1s và hashes](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H2_REPORT.md).

Hai mẫu số trả lời hai câu hỏi khác nhau. Tỷ lệ tracks có extra start không phải tỷ lệ audio bị suy giảm, tỷ lệ người dùng được lợi hoặc phần trăm GPU runtime tiết kiệm. Duration catalog có độ phân giải hữu hạn; sensitivity±1s đã khóa không là confidence bound cho độ dài thật. H2-Q full16 TRAIN×sáu prefixes10/20/20.1/25/29.9/30s đã cho `WIN_SHORT_GRID`:25/29.9s WIN cả raw/aligned,20.1s NULL, controls10/20s alias identity. 30s reuse output cũng WIN theo target H2. Đủ primary/runtime16 và FAD10000 draws mỗi mode/length, missing=[]. Gate25s có raw tail PQ+0,105730 [0,053325;0,159933], ViSQOL+0,114277 [0,086154;0,149086]; năm whole NI đạt. Đây là effect trong grid TRAIN tái dùng, không fresh/full-song confirmation. Các CI pointwise, FAD16 còn bias, timing gồm export và hardware của30s reuse chưa recorded. [H2-Q đầy đủ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H2_REPORT.md), [bảng copy từ aggregate](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/results/H2_AGGREGATE.md).

## 3. Generality của pattern không đồng nghĩa replication chất lượng

H3 chọn trước outcome hai configured implementations có cùng pattern input coverage (AudioSR và Resemble Enhance), cùng Apollo làm đối chứng cấu trúc. Input28s, chunk15s và overlap2s cho hai candidates giảm starts0/13/26s xuống0/13s. Apollo có cùng plan0/13s cho cả hai policy và dùng alias. Mỗi model có đủ16 TRAIN nguồn tái dùng, full aggregate không missing; bootstrap10000/seed20261119, CI pointwise. [H3: prereg, pins, tất cả NI và raw/aligned](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md).

| Model | Raw tail PQ Δ [CI95] | Raw tail ViSQOL Δ [CI95] | Quality verdict raw/aligned | Paired runtime Δ s/source [CI95] |
|---|---|---|---|---|
| AudioSR | −0,024562 [−0,073109;0,004172] | −0,033970 [−0,050477;−0,018130] | NULL / NULL; whole NI5/5 PASS | −20,204688 [−29,746862;−10,557539] |
| Resemble Enhance | 0,064807 [−0,006067;0,146604] | −0,085185 [−0,255901;0,004826] | NULL / NULL; whole ViSQOL NI FAIL | −16,539453 [−17,053510;−16,181564] |
| Apollo | 0 [0;0], alias | 0 [0;0], alias | Structural identity | 0 [0;0], cùng timing record |

AudioSR giảm thời gian nhưng tail ViSQOL giảm với CI loại0. Năm whole NI đạt không chứng nhận tail được bảo toàn. Resemble có tail PQ point estimate dương nhưng CI cắt0, còn whole ViSQOL lowerCI−0,090095 thấp hơn margin−0,02. Runtime giảm không đáp ứng quality gate của hai model.

Summary H3 là `POLICY_CLASS_OBSERVED_QUALITY_MIXED`, tên nhánh prereg bao gồm trường hợp ít nhất một candidate NULL. Ở đây cả hai đều NULL; nhãn MIXED không hàm ý có một quality WIN. Pattern input coverage xuất hiện ở các implementations đã kiểm, nhưng cải thiện quality không được replication trong hai cấu hình này. Apollo chỉ xác nhận adapter có cùng plan; alias không hiệu chuẩn false-positive rate, equivalence hoặc independent replication.

Phạm vi gồm context low-level không mặc định và speech→music của Resemble, native preprocessing/stitch riêng từng model, TRAIN reuse, FAD16 bias và timing có export. Arm order gắn với worker; không nhận dạng riêng order effect. Các kết quả không xếp hạng absolute quality giữa models hoặc cho phép thay model/length/endpoint để tìm kết quả dương.

## 4. Padding và carry chưa giải quyết cơ chế

H4 giữ saved first decoded chunk và baseline Z1, chỉ chạy48 final-chunk calls mới cho factorial zero/reflect×carryON/OFF trên16 TRAIN nguồn. P là reflect−zero, C là carryOFF−ON và I là tương tác. Rule đã khóa yêu cầu hai tail metrics PQ/ViSQOL và raw/aligned cùng dấu, với adjusted intervals loại0. Full aggregate cho `NO_RESOLVED_MECHANISM`; cả P/C/I đều `UNRESOLVED`. [H4: toàn bộ12 hàng primary và các whole trade-offs](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H4_REPORT.md).

| Contrast raw | PQ mean / adjusted interval | ViSQOL mean / adjusted interval |
|---|---|---|
| P | 0,005809 / [−0,055043;0,057090] | 0,004317 / [−0,013117;0,020252] |
| C | 0,010225 / [−0,001736;0,029312] | −0,000531 / [−0,003788;0,002574] |
| I | 0,003710 / [−0,006752;0,015547] | −0,003044 / [−0,010309;0,003103] |

Adjusted intervals dùng quantiles0.05/12 và1−0.05/12; mọi interval raw/aligned đều chứa0. Aligned carry PQ CI95 riêng lẻ là[0,000202;0,023892], nhưng adjusted interval[−0,001559;0,029372] và ViSQOL không resolve. Chọn endpoint này sẽ bỏ rule prereg. Kết quả không chứng minh pad/carry vô tác động hoặc tương đương, cũng không phân rã toàn bộ nguyên nhân của K1+. Nominal clock, first chunk cố định và TRAIN reuse giới hạn diễn giải. Runtime chỉ phản ánh phần execution mới; không so với full baseline để nhận speedup.

## 5. Multiplicity và metric bổ sung giữ vai trò giới hạn

H5 kiểm sáu target-superiority claims hồi cứu, Bonferroni2 trong mỗi OR claim rồi Holm6. K1+/K2/K5/K7a còn qua điều chỉnh, p Holm lần lượt0,00119988/0,00119988/0,00639936/0,03479652; K3 và K7b không reject. Đây không là verdict WIN mới. Whole NI/FAD và lịch sử pilot/selection chưa có family-wise guarantee chung: `COMPOSITE_WIN_FWER_NOT_ESTABLISHED`. P nhỏ không thay effect size hoặc xác nhận ý nghĩa cảm nhận. [H5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H5_REPORT.md).

H7 Zimtohrli đủ64 nguồn cho ba contrasts K1+ nominal−baseline, PR5−baseline và K1+ nominal−PR5, ở whole/tail. Cả sáu endpoint có CI theo chiều distance giảm;12 đối chiếu dấu với H1 raw PQ/ViSQOL là `CONCORDANT_SIGN`. Đây là đồng thuận mô tả trên cùng outputs, không12 replication độc lập hoặc human validation. Zimtohrli có internal DTW/energy matching; contrast nominal−PR5 vẫn chỉ mô tả trên common support. [H7: toàn bộ CI và settings](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H7_REPORT.md).

Các nghiên cứu hoàn tất hỗ trợ câu chuyện hẹp về tác động phụ thuộc implementation của stopping policy. H1 thu hẹp claim incremental sau upstream fix; H3 không cho replicated quality benefit; H4 giữ cơ chế chưa giải quyết. Localisation đã đủ60 nguồn/90 score proofs/sáu bundles và cho SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE. A/B đều vượt envelope nhưng CI paired A−B chứa0 ở cả ba separator/raw-aligned, primary48 đầy đủ. Không nhận dạng được tầng trội hoặc equivalence; test60 không là final official evaluation. [Bảng và giới hạn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v32/LOCALISATION_INTERPRETATION.md). H6/F8 còn DRAFT và đánh giá `NOT_READY_FOR_TARGET_SUBMISSION` giữ nguyên. [Claim-to-evidence và các phần còn thiếu](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/PAPER_PLAN_v30.md).


# Localisation test60

**SEPARATOR_FLOOR_TOO_HIGH**; subreason: `NO_DOMINANT_STAGE`. Render 2026-11-20T02:07:10.566784+00:00 từ [aggregate Kaggle](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/result.json) đã verified; không tính lại metric, CI hoặc verdict tại Mac.

Cohort khóa60 nguồn:48 vocal+12 no-vocal, sáu nhóm, X/C/Cv/V/S, common1320960. Native vocal giữ nguyên; accompaniment=mixture−vocal; resum NOT_APPLICABLE_IDENTITY không là stem accuracy. F8 trống; không đánh giá official hoặc mở waveform ngoài60.

Ba separators: htdemucs, scnet_small, melband_kj. Stratified source-bootstrap10000/seed20261118; vocal8 và no-vocal2 nguồn/nhóm, cùng draws giữa metrics/models. Raw primary, aligned sensitivity; verdict được chép nguyên từ worker theo ≥2/3, floor và veto đã prereg.

## A, B và sàn trên vocal whole

A=d(Sep(Cv),Sep(C)); B=d(Sep(S),Sep(Cv)); F là empirical separator envelope. Mỗi ô: mean [CI95]; số nguồn finite/expected. Không phải PQ distance hoặc true-stem error bound.

| Separator | Mode | A | B | F |
|---|---|---|---|---|
| htdemucs | raw | 0.705261 [0.661681; 0.749860] (48/48) | 0.698353 [0.627409; 0.770486] (48/48) | 0.261980 [0.231055; 0.302756] (48/48) |
| htdemucs | aligned | 0.705227 [0.661627; 0.749831] (48/48) | 0.707016 [0.634630; 0.781041] (48/48) | 0.261980 [0.231055; 0.302756] (48/48) |
| scnet_small | raw | 0.702619 [0.659980; 0.745671] (48/48) | 0.706700 [0.634951; 0.780344] (48/48) | 0.249606 [0.217184; 0.295430] (48/48) |
| scnet_small | aligned | 0.702587 [0.659962; 0.745641] (48/48) | 0.715372 [0.641625; 0.790816] (48/48) | 0.249606 [0.217184; 0.295430] (48/48) |
| melband_kj | raw | 0.723319 [0.675815; 0.775075] (48/48) | 0.701127 [0.630897; 0.771749] (48/48) | 0.265634 [0.232256; 0.311531] (48/48) |
| melband_kj | aligned | 0.723296 [0.675785; 0.775070] (48/48) | 0.701714 [0.634590; 0.769805] (48/48) | 0.265634 [0.232256; 0.311531] (48/48) |

## Paired contrasts quyết định

| Separator | Mode | Contrast | Mean [CI95] (n) |
|---|---|---|---|
| htdemucs | raw | A_minus_F | 0.443280 [0.403799; 0.482805] (48/48) |
| htdemucs | raw | B_minus_F | 0.436373 [0.377537; 0.497028] (48/48) |
| htdemucs | raw | A_minus_B | 0.006908 [-0.058019; 0.071671] (48/48) |
| htdemucs | raw | B_minus_A | -0.006908 [-0.071671; 0.058019] (48/48) |
| htdemucs | raw | loss_mel_A_minus_B | 0.156811 [0.132336; 0.181705] (48/48) |
| htdemucs | raw | loss_mel_B_minus_A | -0.156811 [-0.181705; -0.132336] (48/48) |
| htdemucs | raw | loss_visqol_A_minus_B | 0.454873 [0.360683; 0.548588] (48/48) |
| htdemucs | raw | loss_visqol_B_minus_A | -0.454873 [-0.548588; -0.360683] (48/48) |
| htdemucs | aligned | A_minus_F | 0.443247 [0.403761; 0.482762] (48/48) |
| htdemucs | aligned | B_minus_F | 0.445035 [0.386626; 0.504572] (48/48) |
| htdemucs | aligned | A_minus_B | -0.001788 [-0.067713; 0.062799] (48/48) |
| htdemucs | aligned | B_minus_A | 0.001788 [-0.062799; 0.067713] (48/48) |
| htdemucs | aligned | loss_mel_A_minus_B | 0.155902 [0.131314; 0.181004] (48/48) |
| htdemucs | aligned | loss_mel_B_minus_A | -0.155902 [-0.181004; -0.131314] (48/48) |
| htdemucs | aligned | loss_visqol_A_minus_B | 0.454820 [0.360465; 0.548273] (48/48) |
| htdemucs | aligned | loss_visqol_B_minus_A | -0.454820 [-0.548273; -0.360465] (48/48) |
| scnet_small | raw | A_minus_F | 0.453013 [0.401062; 0.499934] (48/48) |
| scnet_small | raw | B_minus_F | 0.457094 [0.398283; 0.518553] (48/48) |
| scnet_small | raw | A_minus_B | -0.004081 [-0.073589; 0.064432] (48/48) |
| scnet_small | raw | B_minus_A | 0.004081 [-0.064432; 0.073589] (48/48) |
| scnet_small | raw | loss_mel_A_minus_B | 0.180118 [0.154099; 0.206458] (48/48) |
| scnet_small | raw | loss_mel_B_minus_A | -0.180118 [-0.206458; -0.154099] (48/48) |
| scnet_small | raw | loss_visqol_A_minus_B | 0.460316 [0.389884; 0.532112] (48/48) |
| scnet_small | raw | loss_visqol_B_minus_A | -0.460316 [-0.532112; -0.389884] (48/48) |
| scnet_small | aligned | A_minus_F | 0.452981 [0.401004; 0.499873] (48/48) |
| scnet_small | aligned | B_minus_F | 0.465765 [0.407507; 0.526238] (48/48) |
| scnet_small | aligned | A_minus_B | -0.012785 [-0.084063; 0.057051] (48/48) |
| scnet_small | aligned | B_minus_A | 0.012785 [-0.057051; 0.084063] (48/48) |
| scnet_small | aligned | loss_mel_A_minus_B | 0.179821 [0.153743; 0.206085] (48/48) |
| scnet_small | aligned | loss_mel_B_minus_A | -0.179821 [-0.206085; -0.153743] (48/48) |
| scnet_small | aligned | loss_visqol_A_minus_B | 0.459808 [0.389141; 0.531808] (48/48) |
| scnet_small | aligned | loss_visqol_B_minus_A | -0.459808 [-0.531808; -0.389141] (48/48) |
| melband_kj | raw | A_minus_F | 0.457685 [0.420177; 0.495398] (48/48) |
| melband_kj | raw | B_minus_F | 0.435492 [0.375363; 0.497669] (48/48) |
| melband_kj | raw | A_minus_B | 0.022192 [-0.042752; 0.085700] (48/48) |
| melband_kj | raw | B_minus_A | -0.022192 [-0.085700; 0.042752] (48/48) |
| melband_kj | raw | loss_mel_A_minus_B | 0.169322 [0.144738; 0.193663] (48/48) |
| melband_kj | raw | loss_mel_B_minus_A | -0.169322 [-0.193663; -0.144738] (48/48) |
| melband_kj | raw | loss_visqol_A_minus_B | 0.457342 [0.378521; 0.534299] (48/48) |
| melband_kj | raw | loss_visqol_B_minus_A | -0.457342 [-0.534299; -0.378521] (48/48) |
| melband_kj | aligned | A_minus_F | 0.457662 [0.420157; 0.495391] (48/48) |
| melband_kj | aligned | B_minus_F | 0.436080 [0.375196; 0.499621] (48/48) |
| melband_kj | aligned | A_minus_B | 0.021582 [-0.044082; 0.085457] (48/48) |
| melband_kj | aligned | B_minus_A | -0.021582 [-0.085457; 0.044082] (48/48) |
| melband_kj | aligned | loss_mel_A_minus_B | 0.169188 [0.144597; 0.193478] (48/48) |
| melband_kj | aligned | loss_mel_B_minus_A | -0.169188 [-0.193478; -0.144597] (48/48) |
| melband_kj | aligned | loss_visqol_A_minus_B | 0.457439 [0.379353; 0.534042] (48/48) |
| melband_kj | aligned | loss_visqol_B_minus_A | -0.457439 [-0.534042; -0.379353] (48/48) |

## Gate receipt và missingness

Không tính lại ngưỡng trong renderer. Primary thiếu nguồn không được thay bằng available-case verdict.

- VAE: pass_all=False; raw_geometry=[]; aligned_confirmed=[]; metrics_agree=[]; opposite_direction_veto=[].

- TRANSFORMER: pass_all=False; raw_geometry=[]; aligned_confirmed=[]; metrics_agree=[]; opposite_direction_veto=[].

[Missing records](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/missing.json), [leakage/no-vocal](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/leakage.json), [draw IDs/hash](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/draws.json). Pitch có NA khi thiếu jointly voiced frames; no-vocal không tham gia primary vocal verdict.


# Provenance và giới hạn localisation

Cohort SHA `3b81e33b3b50da96c8635e70d02bfdae260d9e9f7d6d82c66e1d9e8beb6a36ba`; residual selection SHA `580f257ea0c869cd28346ebb352024fab502abffe57f5ba08bbb2375a098f1d6`; prereg SHA `75a1ae133581f55a40dfb230c55c3e746c70b2b3e43122c4d2dd530021c84693`; result SHA `c9dbfd6bdccf774ddad86a7b87c58cd4fc85174c8edd2e0f69f2f9be240378c8`. [Proof](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v29/provenance/v29-test-aggregate-r1_verified.json) pin submission commit `925619bf3b503dbcafb518947eaa1e80010402a8`.
[Inference index](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v29/provenance/test_inference_index.json) giữ model/config/weight/output hashes; [calibration TRAIN](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v29/provenance/train_selection_residual_v29b.json) giữ f_s. F=max(TRAIN f_s,cross-separator C distances), không chọn theo Cv/S outcomes.

[Native FAIL lịch sử](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LOCALISATION_NATIVE_MODE_APPENDIX.md) giữ nguyên; [TRAIN1592523](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/TRAIN_OUTLIER_1592523.md) không dùng loại nguồn. Không true stems; nhãn HTDemucs tự động, pseudo-reference và shared separator bias; CI pointwise không bao phủ systematic model bias hoặc familywise inference. LOCALISED_TRANSFORMER chỉ restoration-path dominance, không transformer-only causality; LOCALISED_VAE không chứng minh đường còn lại vô lỗi. Không nghe, không WIN, không tune test60. Method B thuộc C2 theo v32; C1 không thiết kế hoặc chọn phương pháp từ test60. C2 nhận verdict sau khi gửi SHA prereg mù đã commit/push.


# Thảo luận

Bản nội bộ ngày 19/11/2026 giờ Việt Nam, nối [tóm tắt](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_ABSTRACT_DRAFT.md), [phương pháp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_METHODS_DRAFT.md) và [kết quả](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/PAPER_RESULTS_DRAFT.md). Phần dưới diễn giải evidence đã kiểm; không mở thí nghiệm hoặc thay quy tắc quyết định.

## Vị trí bài A sau đối chứng upstream

Quyết định v32 đặt bài B do C2 là paper chính; A là audit tích hợp hoặc bài ngắn. H1 không có incremental benefit của K1+ trên PR5 ở30s; H3 hai quality NULL và H4 cơ chế unresolved giữ nguyên. H2 WIN_SHORT_GRID ở25/29.9s là evidence trong grid TRAIN, không cứu claim phương pháp mới hoặc generality full-song. [Quyết định](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v32/DECISIONS.md), [H2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H2_REPORT.md).

## Chính sách dừng là đối tượng can thiệp

K1+ cho bằng chứng ghép cặp rằng xử lý thêm chunk sau khi input đã được phủ có thể làm xấu các endpoint đuôi và tăng chi phí trong cấu hình SonicMaster được thử. Việc một chunk không bổ sung coverage chưa đủ để kết luận output của nó không có tác dụng: model phi tuyến, carry conditioning và phép trộn vẫn có thể thay đổi vùng đã phủ. So sánh S_on−S_off cung cấp phép đo cho chính quyết định dừng đó. Kết quả hữu ích ở mức implementation vì nó nối một điều kiện vòng lặp cụ thể với metric và runtime của cùng nguồn. [K1+ scale](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/K1PLUS_SCALE_VERDICT.md), [coverage và support](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/CHUNK_COVERAGE_FIGURE.md).

Contrast này bao gồm các hệ quả đi kèm chính sách: số chunk được encode, model calls, carry, stitch và export. Nó chưa tách riêng ảnh hưởng của zero padding khỏi các thành phần ấy. Runtime cũng giữ thứ tự arm và first-call effects của protocol, không là benchmark phần cứng với nhiều lần chạy độc lập. Do đó không diễn giải gain thành một định luật rằng bỏ chunk cuối luôn cải thiện mọi pipeline. Sửa clock geometry và dừng chunk dư là hai can thiệp khác nhau; upstream PR5 đã có phần geometry trước SC203. [Phương pháp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_METHODS_DRAFT.md), [prior art](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v27/UPSTREAM_PRIOR_ART.md).

K3 bổ sung một phân biệt quan trọng: tăng support giải mã không tự bảo đảm chất lượng ở đuôi. Raw full/last3 không đạt WIN, dù whole FAD ở bảng phụ giảm. Aligned last3 ViSQOL chỉ có 37/56 nguồn vì 19 cửa sổ không còn đủ độ dài sau alignment; INCONCLUSIVE ở đây giữ nguyên thiếu evidence, không phải xác nhận không có effect. Pooled common vẫn INCOMPLETE và không được thay bằng một kết luận trên subset. [K3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/K3_SCALE_VERDICT.md).

## Gain nhỏ cần giữ trade-off và miền đo

K2, K5 và K7a đạt quy tắc WIN nhưng không cho cùng một loại lợi ích. K2 tăng hai primary whole metrics với runtime tăng. K5 tăng ViSQOL rất nhỏ trong khi FAD xấu đi, dù vẫn nằm trong biên không kém hơn, và runtime tăng. K7a chỉ đạt superiority ở PQ trên các cửa sổ blend của proxy; CI ViSQOL và runtime cắt 0. Những khác biệt này cần đi cùng nhãn WIN, vì nhãn đó không có nghĩa mọi metric đều tốt lên hoặc người nghe sẽ thích đầu ra hơn. [K2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/K2_SCALE_VERDICT.md), [K5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/K5_SCALE_VERDICT.md), [K7a](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/K7A_SCALE_VERDICT.md).

Ở K7a, L10 ghi decoded chunks trong vùng wall_s còn N10 không ghi; cả hai vẫn encode carry. Delta runtime đo đường chạy đã khóa và chứa chênh I/O, không đo riêng chi phí conditioning hoặc một fast path đã bỏ encode. Không có cơ sở báo speedup, trừ I/O khỏi số đã đo hoặc dựng CI điều chỉnh sau outcome. Gain PQ cũng không định vị lỗi ở transformer nói chung. [Đối chiếu source và flags](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v29/provenance/k7a_runtime_scope_reading.json).

PQ dự đoán production quality; ViSQOL là metric dự đoán theo recipe và support cụ thể. Các target ngắn được dùng theo contract thực thi, nhưng chưa có validation cảm nhận riêng cho miền đó. FAD đo khoảng cách ở mức cohort; ghép cặp và giữ cùng cỡ mẫu không tự loại finite-sample bias. Nghiên cứu không có human listening hoặc detector robotic đã validate, nên hiệu ứng metric được giữ đúng đơn vị và phạm vi, không đổi thành preference hay bằng chứng giảm robotic. [Phạm vi metric đã đọc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LEARNING_v29.md), [numerical reproducibility](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/NUMERICAL_REPRODUCIBILITY.md).

## Localisation chưa nhận dạng được tầng gây lỗi

Native TRAIN screen chỉ giữ Mel-Band; HTDemucs/SCNet fail resum max. Đây là kết quả lịch sử được bảo toàn, không là gate hiện hành sau deviation v29b. Reviewer ruling trước test giữ vocal native và dựng accompaniment residual cho cả ba separator; mọi screen khác và TRAIN calibration giữ nguyên. Full aggregate test60 đã verified/committed với SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE. Cả A/B vượt operational envelope ở ba model/raw-aligned, nhưng CI paired A−B đều chứa0; không model nào đạt geometry dominance. Umbrella không quy nguyên nhân cho separator kém; kết quả không là equivalence hoặc causal attribution. [Diễn giải đầy đủ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v32/LOCALISATION_INTERPRETATION.md). [Ruling](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/TEST_SUBSET_RULING.md), [native appendix](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LOCALISATION_NATIVE_MODE_APPENDIX.md), [report](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LOCALISATION_REPORT.md).

Với accompaniment residual, tổng stems đúng mixture do phép dựng ngay cả khi vocal sai. Resum identity không đo accuracy; native resum chỉ phản ánh mixture fidelity. Cross-separator agreement không loại shared bias hoặc biến pseudo-reference thành true stem. Deviation đã ghi trước test dùng floor max(TRAIN consistency,cross-separator C distances), không chọn theo Cv/S. Test60 giữ đủ48 vocal+12 no-vocal và không loại nguồn1592523 từ chẩn đoán TRAIN. [Prereg/deviation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PREREG_LOCALISATION.md), [TRAIN outlier](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/TRAIN_OUTLIER_1592523.md).

V0 và v29 trả lời hai câu hỏi riêng. V0 KILL tuyến split-before-codec đã thử, không được mở lại từ gain mix. V29 dùng separator như công cụ đo và đã có full-cohort verdict NO_DOMINANT_STAGE theo residual ruling. Theo v32, Method B do C2 sở hữu và prereg các nhánh mù trước verdict; C1 chỉ chuyển verdict đầy đủ đã verified/committed. Pilot chỉ trên TRAIN/fresh theo gate khóa trước, không tune từ test60 hoặc nhận separation nói chung vô ích. [V0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/V_TRACK.md), [v29](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LOCALISATION_REPORT.md), [authority v30](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/REQUEST_v30.md).

## Kết quả âm giới hạn từng giả thuyết đã thử

K6 KILL chỉ loại cấu hình oracle clean-first reference dưới headroom gate đã khóa, không là upper bound cho mọi cách conditioning. K7b NULL giữ bằng chứng primary PQ và ViSQOL giảm trên proxy; nó không phải equivalence và không bác bỏ A²SB, vốn khác representation và thuật toán. K4 exploratory INCONCLUSIVE không được dùng để kết luận mọi lỗi biên đều vắng mặt. Mỗi verdict gắn với contrast, cohort và endpoint riêng; không gộp chúng thành một kết luận chung về codec, transformer hoặc latent fusion. [K6](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/K6_PILOT_VERDICT.md), [K7b](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/K7B_SCALE_VERDICT.md), [A²SB](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v26/learn/K7_PRIOR_ART_UPDATE.md), [K4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v27/K4_POSITION_REPORT.md).

Giữ các kết quả âm cạnh gain giúp phân biệt việc đạt quy tắc quyết định với câu hỏi cơ chế còn chưa giải đáp. NULL không thay cho phép chứng minh tương đương; INCONCLUSIVE không thay cho kết quả âm đủ evidence; KILL theo pilot không chứng minh một họ phương pháp không thể hữu ích. Các nhãn này cần đọc cùng effect, CI, missingness và lý do gate. [Chỉ mục verdict](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_EVIDENCE_INDEX.md).

## Phạm vi thống kê, dữ liệu và khả năng tổng quát

Đơn vị resampling là nguồn. K1+ dùng đủ 64 nguồn gồm pilot 16; các scale có selection dùng confirmation 56 loại selection 8 nhưng giữ confirmation 8 đã quyết định mở scale. CI source-bootstrap pointwise mô tả cohort cuối theo estimator đã khóa; chưa được hiệu chuẩn conditional hoặc family-wise cho chuỗi lựa chọn, continuation và OR endpoints. Không dùng số cửa sổ hoặc số hàng registry làm tăng n, và không gọi toàn bộ confirmation 56 độc lập với quyết định pilot. [Phương pháp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_METHODS_DRAFT.md).

Các nguồn K thuộc official TRAIN; fresh chỉ mô tả lịch sử tuyển chọn SC203, không chứng minh model-unseen. Proxy K7 ghép variants của cùng excerpt. AudioSR study cũ giữ NOT_CHEAP_AT_LOCKED_SETTINGS; H3 là nghiên cứu mới với actual-device gate khóa trước quality, hai configured positives và Apollo control. AudioSR/Resemble full16 đều NULL raw/aligned, Apollo là structural alias NULL. Summary H3 COMPLETE với POLICY_CLASS_OBSERVED_QUALITY_MIXED; tên nhánh này bao gồm cả hai NULL, không khẳng định một model thắng. Code pattern và feasibility chỉ định phạm vi thực nghiệm. [AudioSR lịch sử](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/AUDIOSR_COST_VERDICT.md), [H3 và scope](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md).

AudioSR cho thấy lợi ích thời gian có thể đi cùng suy giảm metric ở đuôi. Bỏ call thứ ba giảm paired runtime20,204688 [10,557539;29,746862] s/source, nhưng tail ViSQOL có delta−0,033970 [−0,050477;−0,018130], còn PQ−0,024562 [−0,073109;+0,004172] chưa có superiority. Năm whole NI đạt chỉ giới hạn mức kém hơn theo margin trên toàn clip, không chứng nhận tail an toàn hoặc hai waveform tương đương. Điều kiện phủ đủ input không xác định tác dụng của phần xử lý và stitch tiếp theo; bằng chứng này thu hẹp mọi khẳng định rằng strict stopping luôn cải thiện quality. Giữ đủ16 TRAIN tái dùng, cấu hình28s/15s/2s, CI pointwise và order gắn worker; không đổi model, độ dài hoặc gate để tìm kết quả dương. [Bảng raw/aligned, FAD và timing](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/results/H3-AUDIOSR_AGGREGATE.md).

Provenance ghi package, cohort, evaluator, source hashes và kết quả cùng exact ref; những liên kết đó giúp kiểm claim và phát hiện lệch snapshot. Chúng không khắc phục bias của pseudo-reference, xác nhận validity cảm nhận hoặc biến lịch sử Git thành đăng ký trước qua registry độc lập. Tương tự, numerical parity trên một fixture không bound sai số toàn cohort hoặc mọi backend. [Chronology](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v29/provenance/k7_protocol_chronology_verified.json), [ruling numerical](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/NUMERICAL_REPRODUCIBILITY.md).

Resemble bổ sung một giới hạn khác: tail PQ point estimate dương nhưng CI cắt0, tail ViSQOL CI cũng cắt0; whole ViSQOL NI thất bại, raw lowerCI−0,090095 dưới margin−0,02. Runtime giảm16,539453 [16,181564;17,053510] s/source chỉ là lợi ích thời gian của setup này. Cùng hình học calls3→2 không tạo replicated quality benefit. Giữ speech enhancer trên music và context low-level khác defaults; không suy kết quả cho native speech hoặc mọi cấu hình. [Resemble và summary](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md).

H4 cho NO_RESOLVED_MECHANISM trên full16: P/C/I đều UNRESOLVED, mọi adjusted tail PQ/ViSQOL interval ở cả raw/aligned chứa0. Carry OFF có aligned PQ CI95 dương, nhưng adjusted interval cắt0 và ViSQOL không resolved; lấy riêng endpoint này sẽ bỏ quy tắc đã khóa. Kết quả giữ mở vấn đề cơ chế, không xác nhận zero-padding/carry gây toàn bộ suy giảm K1+ hoặc chứng minh chúng vô tác động. Can thiệp chỉ trên nominal final chunk, first chunk cố định và TRAIN tái dùng; không đổi cell, cohort hoặc gate sau số. [Bảng và scope H4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H4_REPORT.md).

## Đóng góp hiện tại và khoảng trống của bài

Bằng chứng mạnh nhất hiện tại là can thiệp chính sách dừng có đối chứng trong một implementation và báo cáo các trade-off cùng kết quả âm. Clock geometry của upstream PR5, stepwise audio consensus của A²SB và thảo luận latent artifacts/segment consistency trong SonicMaster được credit như prior art. Phần thảo luận này không nhận các ý tưởng đó là mới và không suy tính mới chỉ từ việc hoàn tất các job. [Mở đầu và prior art](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_INTRO_DRAFT.md).

Framing phù hợp là audit pipeline trong miền đã kiểm. Attribution vocal, generality ngoài setup và ý nghĩa cảm nhận vẫn chưa được hỗ trợ; do đó đánh giá NOT_READY_FOR_TARGET_SUBMISSION giữ nguyên. Các khoảng trống là giới hạn khoa học của evidence hiện có, không phải lý do mở arm/model/cohort mới hoặc nới gate sau outcome. Một bản thảo đầy đủ hơn về diễn giải giúp người đọc đánh giá đúng kết quả, nhưng không tự nâng mức đóng góp lên A*/A hoặc Q1/Q2. [Paper decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v28/PAPER_DECISION.md), [readiness](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/PAPER_READINESS.md).

## Đối chứng upstream, census và đa so sánh trong v30

H1 phát hiện giới hạn quan trọng cho claim incremental: PR5 dùng native chunk1320960/stride880640 nên input1323000 vẫn cần hai starts[0,880640]. Strict stop không bỏ call nào; alias P5K1=P5 đã kiểm trên64 nguồn. K1+ nominal WIN không tự chứng minh tốt hơn clock fix upstream. Full64 aggregate cho PR5−baseline WIN (raw/aligned). Contrast mô tả K1+ nominal−PR5 có tail PQ+0,0565 [0,0140;0,1083] và ViSQOL+0,0241 [0,0079;0,0423] trên common1320960; đây không phải incremental effect của P5K1−P5. Final2040 nằm ngoài support chung và baseline thiếu hardware pins, nên không nhận fidelity toàn input hoặc hardware-matched speedup. [H1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H1_REPORT.md).

H2-G đo hai mẫu số khác nhau:49,2980%/50,1924% tracks có extra starts theo nominal/native clock, nhưng tỷ lệ calls dư chỉ3,4316%/3,4779%. Không suy runtime giảm một nửa hoặc chất lượng xấu trên nửa catalog; duration metadata và corpus FMA giới hạn external validity. H2-Q giữ lưới prefix10–30s trên16 TRAIN, chưa thay natural full-song validation. [H2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H2_REPORT.md).

H5 đã kiểm sáu target-superiority claims: K1+/K2/K5/K7a còn qua Holm6, K3/K7b không reject. Whole NI/FAD và chuỗi selection/continuation chưa có FWER chung; COMPOSITE_WIN_FWER_NOT_ESTABLISHED giữ nguyên. Phân tích hồi cứu này không biến gains nhỏ thành perceptual benefit, không đổi verdict K. [H5 và p-values gốc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H5_REPORT.md).

H7 Zimtohrli đủ64 nguồn cho cả ba contrast ở whole/tail theo chiều improvement dương;12 đối chiếu dấu với H1 raw PQ/ViSQOL đều concordant. Đồng thuận này chỉ mô tả các metric trên cùng output, không là12 replication độc lập hoặc perceptual validation. Internal DTW/energy matching cũng làm H7 khác sensitivity raw clock. K1+ nominal−PR5 vẫn là contrast mô tả; structural NULL của incremental P5K1−P5 không đổi. [H7 và toàn bộ CI](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H7_REPORT.md).


# H6: phạm vi chuẩn bị

Kiểm ngày20/11/2026, chỉ đọc metadata định danh trong các file cases/stage đã có. [Inventory](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v32/provenance/h6_metadata_inventory.json) có SHA256 `8f37c0be59a6076728f7f7328cfe67d74afb64b1156f7b47cf2ef8894f1af257`; [kiểm độc lập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/outputs/v32/provenance/h6_metadata_reviewed.json) xác nhận34 file hashes và liên kết cases→stage của17 cặp. Không sử dụng score fields, đọc waveform hoặc chạy model/metric/bootstrap trên Mac.

Kho cục bộ chứa5936 record, trong đó350 lần xuất hiện lặp; còn5586 item riêng thuộc798 nguồn, đúng7 item/nguồn. Không có item ánh xạ tới nhiều source. Một cases benchmark chưa có stage_manifest cục bộ nên không được dùng để chứng nhận provenance. Đây là độ phủ của metadata đã cache, chưa chứng minh thiếu dữ liệu trên Kaggle hoặc thiếu trong official dataset.

Danh sách mục tiêu1000 nguồn/7000 item **chưa được xác minh đầy đủ**. Identity mapping hiện có không xác nhận waveform/config/weights/evaluator khớp, không cho phép reuse kết quả và không chọn phương pháp cuối. Cần khóa exact list, variant/reference mapping và reuse bindings trong FREEZE trước khi lập ledger evaluation. Gói A cũng chưa đại diện final method của bài B do C2 sở hữu.

H6 giữ DRAFT; G3/FREEZE/tổng budget/F8 còn mở. Không có official package mới và không mở waveform ngoài test60. [Gói xin F8](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/F8_REQUEST_PACKAGE.md) tiếp tục là tài liệu chuẩn bị cho nhóm, không là lệnh chạy.


# Trích dẫn cốt lõi

Danh mục giữ phạm vi đọc đã kiểm; các nguồn bổ sung của H1-H7 được dẫn trực tiếp trong báo cáo tương ứng. Chưa là bibliography đầy đủ.

## melechovsky2025sonicmaster

[SonicMaster, arXiv2508.03448v5](https://arxiv.org/abs/2508.03448v5), Melechovsky, Mehrish, Roy và Herremans; v5 ngày11/09/2026

Định danh mô hình và mục tiêu restoration/mastering. Metadata/abstract đã mở lại; các claim về vòng lặp SC203 dựa vào code ghim, không suy từ abstract. Record có journal reference ICML2026, nhưng entry ở đây trích đúng bản arXiv đã đọc, không tự điền volume/pages.

## sonicmaster2026pr5

[PR5 upstream](https://github.com/AMAAI-Lab/SonicMaster/pull/5), `zonnart17-collab`; head cdf43061f2474e54ec91bd0b4903eb3e5d15a229

Credit clock geometry/shortfall theo [audit lưu ngày17/11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v27/UPSTREAM_PRIOR_ART.md). Không gọi đây là paper hoặc kết quả SC203; trạng thái open trong audit là snapshot lịch sử.

## kong2025a2sb

[A²SB, arXiv2501.11311v2](https://arxiv.org/abs/2501.11311v2), Kong và cộng sự; v2 ngày13/08/2025

§3.6 và code mỗi bước sampling đã kiểm trong [prior-art note](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v26/learn/K7_PRIOR_ART_UPDATE.md). Không nhận audio consensus là ý tưởng mới của K7b; không suy NULL adaptation latent là phủ định paper. Không gán venue từ trang metadata không có venue.

## tjandra2025audiobox

[Meta Audiobox Aesthetics, arXiv2502.05139v1](https://arxiv.org/abs/2502.05139v1), Tjandra và cộng sự

§2.1–2.2/5.5 đã mở lại khi kiểm AGR45; tách điểm dự đoán PQ, CE và human pairwise evaluation. Không là calibration gain SC203. [Review](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/AGR45_REVIEW.md).

## chinen2020visqol

[ViSQOL v3, arXiv2004.09584v1](https://arxiv.org/abs/2004.09584v1), Chinen và cộng sự; QoMEX2020

Tên, thứ tự tác giả và năm từ arXiv; venue/DOI từ [IEEE](https://ieeexplore.ieee.org/abstract/document/9123150/). Giới hạn độ dài/mode trong bản thảo dựa vào Guidelines riêng phía dưới, không nói paper đã validate restoration3s.

## visqolguidelines

[ViSQOL README Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines), đọc18/11/2026

Tài liệu live được ghi ngày truy cập, không giả làm immutable commit. Sample rate/mode, downmix, độ dài khuyến nghị và gộp treatments đã đọc.

## gui2023fad

[Adapting Frechet Audio Distance for Generative Music Evaluation, arXiv2311.01616v2](https://arxiv.org/abs/2311.01616v2), Gui, Gamper, Braun và Emmanouilidou; v2 ngày05/03/2024

Các mục §3.1–3.3/4.1–4.4 đã ghi trong [Learning L9/L11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LEARNING_v29.md). Entry giữ bản arXiv; dòng “Submitted to IEEE ICASSP2024” không tự chứng minh acceptance. Không áp estimator mới cho SC203.

## evans2024stable

[Stable Audio Open, arXiv2407.14358v2](https://arxiv.org/abs/2407.14358v2), Evans và cộng sự

§2.1/4.1/5.2 đã đọc trong [Learning L4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/LEARNING_v29.md). Reconstruction VAE là bối cảnh; không chứng minh nguyên nhân giọng robot của SC203.

## liu2023audiosr

[AudioSR, arXiv2309.07314v1](https://arxiv.org/abs/2309.07314v1), Liu, Chen, Tian, Wang và Plumbley

Metadata/abstract nhận diện model; nhận định chunking dựa vào [code revision ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v29/GENERALITY_CODE_READING.md), không suy từ abstract. Study cost v29 giữ nguyên; [H3 mới](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/7cf11c6344fee590a014a5447121fd44b2e97bb6/docs/v30/H3_REPORT.md) đã đo full16 và cho quality NULL, không phải kết luận của paper AudioSR.

## leroux2018sdr

[SDR — half-baked or well done?, arXiv1811.02508v1](https://arxiv.org/abs/1811.02508v1), Le Roux, Wisdom, Erdogan và Hershey

§2–4 đã đọc trong Learning L11; phân biệt định nghĩa metric và mục tiêu đo. Không dùng để gọi SI-SDR là detector robotic hoặc true-stem ground truth.

## koopmeiners2012conditional

[Koopmeiners, Feng và Pepe, Statistics in Medicine 31(5), 420–435 (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3641588/), DOI 10.1002/sim.4430

Metadata, abstract và §1–2.1 đã mở lại. Conditional estimation sau futility khác tính chất trung bình qua stopping times; mô hình normal/independent increments không tự cho coverage của bootstrap SC203.

## chang2020futility

[Chang, Song, Monaco và Ivanova, Journal of Biopharmaceutical Statistics 30(6), 1050–1059 (2020)](https://pubmed.ncbi.nlm.nih.gov/32926648/), DOI 10.1080/10543406.2020.1818253

Tên/thứ tự tác giả và citation từ PubMed/publisher; §1 của bản PMC qua search extraction. Phân biệt futility và early efficacy, không suy false-positive của quy tắc SC203. Direct open PMC/PubMed bị chặn trong lần này; không nhận là đã mở toàn bài mới.

## howard2018confidence

[Howard, Ramdas, McAuliffe và Sekhon, arXiv1810.08240v9](https://arxiv.org/abs/1810.08240v9), 06/08/2022

Metadata/abstract xác nhận khái niệm confidence sequence với coverage theo thời gian. SC203 không dùng phương pháp này; entry trích bản arXiv đã đọc, không nhập nhằng với bản journal năm 2021.

## parmar2022cleanfid

[Parmar, Zhang và Zhu, CVPR 2022, 11410–11420](https://openaccess.thecvf.com/content/CVPR2022/html/Parmar_On_Aliased_Resizing_and_Surprising_Subtleties_in_GAN_Evaluation_CVPR_2022_paper.html)

Metadata/BibTeX của CVF qua search extraction; direct open trả 403. Nội dung dùng ở L8 dựa vào trang dự án đã đọc. Đây là tiền lệ audit ảnh, không là validation audio hoặc yêu cầu chính thức của venue SC203.

## engstrom2020implementation

[Engstrom và cộng sự, arXiv2005.12729v1](https://arxiv.org/abs/2005.12729v1), 25/05/2020

Metadata/abstract đã mở lại; record ghi ICLR 2020 version. Minh họa vấn đề attribution cho chi tiết implementation trong RL; không chứng minh giá trị của một fix SonicMaster hoặc bảo đảm acceptance.

## raffel2014mireval

[mir_eval, Raffel và cộng sự, ISMIR 2014](https://colinraffel.com/publications/ismir2014mir_eval.pdf)

§1–2, §4–5; implementation và phép đối chiếu.

## plachouras2023mirref

[mir_ref, Plachouras, Alonso-Jiménez và Bogdanov, arXiv2312.05994v1](https://arxiv.org/html/2312.05994v1)

§2–4; [metadata workshop NeurIPS 2023](https://arxiv.org/abs/2312.05994), không main conference.
