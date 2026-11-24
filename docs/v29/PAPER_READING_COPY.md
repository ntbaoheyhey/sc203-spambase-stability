---
title: "Chính sách suy luận trong SonicMaster"
subtitle: "Audit ghép cặp và giới hạn định vị lỗi vocal"
author: "SC203 — bản đọc nội bộ"
date: "19/11/2026"
documentclass: article
papersize: a4
fontsize: 11pt
geometry: margin=19mm
mainfont: Times New Roman
sansfont: Arial
monofont: Menlo
colorlinks: true
linkcolor: blue
urlcolor: blue
toc-title: "Mục lục"
header-includes:
  - \usepackage{pdfpages}
  - \emergencystretch=3em
  - \AtBeginDocument{\raggedright}
  - \setlength{\parskip}{0.35em}
---

**Bản đọc nội bộ, chưa phải bản nộp venue.** Đây là bản ghép các phần đã viết,
giữ kết quả và giới hạn của vòng nghiên cứu hiện hành. Đánh giá vẫn là
**NOT_READY_FOR_TARGET_SUBMISSION**. Localisation chưa đủ separator qua TRAIN;
test 60 chưa chạy và F8 trống. Bibliography ở cuối là bộ cốt lõi đã kiểm,
chưa phải danh mục đầy đủ.

Các liên kết bằng chứng được ghim vào snapshot nguồn bên dưới. PDF dùng lại hai
hình vector đã kiểm, không dựng lại hình hoặc tính metric/CI. R2/PDF mentor là
tài liệu riêng và không bị thay thế bởi bản đọc này.

Snapshot nguồn: [`905d5028caf499c48e0c2dbfad4654524d13b8fd`](https://github.com/ntbaoheyhey/sc203-spambase-stability/commit/905d5028caf499c48e0c2dbfad4654524d13b8fd).


# Tóm tắt

Các chính sách chia đoạn, giải mã, điều chỉnh biên độ và truyền thông tin giữa các đoạn có thể thay đổi đầu ra của một mô hình phục hồi âm nhạc dù weights giữ nguyên. Chúng tôi kiểm toán các chính sách này trong implementation SonicMaster đã ghim, bằng đối chứng ghép cặp theo nguồn trên official TRAIN, cohort và quy tắc quyết định khóa trước kết quả. Phân tích báo các metric tự động, runtime và khoảng tin cậy bootstrap theo nguồn; raw quyết định, aligned là phân tích độ nhạy.

Kết quả chính là việc dừng xử lý khi chunk đã phủ hết input. Trên 64 nguồn TRAIN, so với vòng lặp còn xử lý chunk dư, chính sách này tăng PQ ở đuôi +0,307 [CI95: +0,230; +0,396] và ViSQOL +0,221 [+0,185; +0,258]; runtime có delta −5,234 [−5,668; −4,733] giây/nguồn. Cả năm điều kiện không kém hơn trên toàn clip đều đạt. Contrast đo hệ quả đầy đủ của chính sách dừng trong pipeline, chưa cô lập zero padding như nguyên nhân duy nhất. [Evidence K1+](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md).

Trên các cohort xác nhận 56 nguồn, peak scaling và lưới Euler được chọn đạt gain metric nhỏ kèm runtime tăng; bỏ carry conditioning đạt gain PQ nhỏ trên proxy ghép variants, chưa xác nhận gain ViSQOL hoặc speedup. Can thiệp decode support và latent consensus không đạt quy tắc WIN. Các CI là pointwise và chưa hiệu chuẩn cho toàn bộ quá trình lựa chọn, tiếp tục từ pilot hoặc nhiều phép kiểm; các gain metric không được diễn giải thành lợi ích cảm nhận. [Evidence các scale](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_EVIDENCE_INDEX.md).

Để xét khả năng định vị lỗi vocal, chúng tôi sàng lọc ba separator trên TRAIN theo tiêu chí downstream đã khóa. Chỉ một separator đạt, thiếu điều kiện tối thiểu hai để mở tập test cố định; vì vậy chưa quy được lỗi cho VAE hoặc transformer. Generality ở model thứ hai chưa có phép đo chất lượng. Bằng chứng hiện tại hỗ trợ một audit có đối chứng về hành vi implementation, với kết quả âm và giới hạn nhận dạng rõ ràng; chưa xác lập khả năng tổng quát, cải thiện cảm nhận hoặc giảm giọng robotic. [Localisation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md), [phạm vi generality](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AUDIOSR_COST_VERDICT.md).


# Mở đầu

## Vấn đề và câu hỏi nghiên cứu

Trong pipeline SonicMaster được khảo sát, chất lượng đầu ra phụ thuộc cả vào mô hình đã huấn luyện và cách triển khai suy luận. Vòng lặp chia chunk có thể tiếp tục xử lý khi chunk trước đã phủ hết input; encode/decode có thể tạo support khác chiều dài đầu vào; chính sách biên độ, lưới tích phân và cách truyền thông tin giữa các chunk cũng xác định tín hiệu được xuất. Vì những thao tác này nằm ở các tầng khác nhau, một chênh lệch metric đầu ra chưa đủ để quy lỗi cho một tầng hoặc nhận nó là tiến bộ của mô hình. SC203 đặt câu hỏi cụ thể: trong implementation đã ghim, can thiệp nào có bằng chứng ghép cặp về metric và runtime, và bằng chứng đó cho phép kết luận tới đâu?

Nghiên cứu giữ weights cố định và thay từng cơ chế theo các đối chứng đã khóa. Thay đổi hình học clock được phân biệt với chính sách dừng sau khi đã phủ tín hiệu. Độ dài export đầy đủ được phân biệt với chất lượng ở đuôi. Hiệu ứng conditioning bằng carry latent được phân biệt với fusion trên cùng lưới và initialization. Những phân biệt này xác định contrast cần đo; chúng không tự bảo đảm rằng một can thiệp sẽ có lợi. [Đối chứng và miền áp dụng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_METHODS_DRAFT.md).

## Phần đóng góp có bằng chứng

Kết quả chính là phép cô lập chunk dư cùng so sánh quality/runtime theo nguồn trên cohort TRAIN đã khóa. K1+ cho thấy chính sách dừng trong cấu hình này cải thiện các endpoint đuôi đã chọn và giảm chi phí suy luận. K2 và K5 cho gain metric nhỏ với chi phí/trade-off riêng; K7a đạt WIN qua PQ nhỏ khi bỏ carry trên proxy, với ViSQOL và runtime CI cắt 0. K3 và K7b không đạt quy tắc WIN trên endpoint chính; các kết quả âm được giữ cạnh kết quả dương. [Các verdict và CI](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/PAPER_RESULTS_DRAFT.md).

Phần phương pháp báo tường minh đơn vị nguồn, support của metric, lựa chọn pilot, continuation, missingness và phạm vi bootstrap. Đây là cách làm cho bằng chứng có thể kiểm lại, chưa phải một estimator mới hoặc chứng minh coverage sau mọi bước chọn. Các receipt nối package đã commit với source/cohort hashes và kết quả Kaggle; lịch sử này không được gọi là đăng ký trước qua một registry độc lập. [Phương pháp và chronology](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_METHODS_DRAFT.md).

Theo câu hỏi của mentor về vocal, nghiên cứu còn kiểm điều kiện dùng separator làm công cụ định vị lỗi. TRAIN selection không đủ separator qua gate, nên không thực thi localisation test hoặc quy lỗi cho VAE/transformer. Kết quả này làm rõ điều chưa nhận dạng được từ thiết kế hiện hành; không chứng minh separation nói chung vô ích hoặc một tầng cụ thể gây giọng robot. [Báo cáo localisation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md).

## Ranh giới với prior art và kết luận rộng

Upstream SonicMaster PR5 đã nêu shortfall và đề xuất clock geometry trước SC203. Đóng góp dự kiến của SC203 là cô lập chính sách chunk dư và đo tác động ghép cặp trong implementation đã thử; không nhận phát hiện hình học đó là mới. [Đối chiếu revision đã ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/UPSTREAM_PRIOR_ART.md).

Paper SonicMaster cũng đã đặt vấn đề latent artifacts và độ nhất quán khi nối đoạn. SC203 không nhận phát hiện vấn đề này là mới hoặc dùng nhận định của tác giả thay bằng chứng attribution; [đối chiếu phạm vi với v5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md).

[A²SB v2, §3.6](https://arxiv.org/html/2501.11311v2) đã dùng các cửa sổ chồng lấn và gộp output trong từng bước sampling. K7b là một adaptation với matched controls trên latent SonicMaster, không là phát minh consensus cho audio. NULL của K7b cũng không phải replication phủ định A²SB: representation và thuật toán khác nhau. [Đối chiếu mã và phạm vi](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/learn/K7_PRIOR_ART_UPDATE.md).

Trong MIR, [mir_eval](https://colinraffel.com/publications/ismir2014mir_eval.pdf) đối chiếu các implementation metric; [mir_ref](https://arxiv.org/html/2312.05994v1) làm minh bạch các thành phần đánh giá representation. Đây là các tiền lệ phần mềm có phạm vi riêng, không chứng minh contribution hoặc mức sẵn sàng của SC203. [Kiểm nguồn độc lập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AGR46_C1_REVIEW.md).

Các kết luận hiện tại giới hạn ở metric dự đoán và runtime của setup đã kiểm. K7 sử dụng proxy ghép variants, không nhạc liên tục tự nhiên. Generality AudioSR chỉ tới cost probe và chưa đo quality; không có listening hoặc detector robotic đã validate. Framing thích hợp để tiếp tục bản thảo là audit pipeline có controls và kết quả âm. Mức sẵn sàng cho A*/A hoặc Q1/Q2 phải được đánh giá từ độ rộng đóng góp và giới hạn này, không suy từ một nhãn WIN. [Quyết định paper](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/PAPER_DECISION.md).


# Phương pháp

## Câu hỏi, đối chứng và đơn vị phân tích

SC203 kiểm các thay đổi cụ thể trong pipeline suy luận SonicMaster đã ghim, giữ model weights cố định. Đơn vị phân tích là nguồn âm thanh, không phải chunk, cửa sổ metric hoặc dòng registry. Một can thiệp được so với baseline tương ứng trên cùng nguồn; các K không được gộp thành một effect chung. Các đối chứng xác định phạm vi điều có thể suy ra:

| Mục | Contrast đã khóa | Nội dung can thiệp và giới hạn đối chứng |
|---|---|---|
| K1+ | S_on − S_off | Dừng khi chunk đã phủ đủ input so với vòng lặp chính thức còn chạy chunk dư; primary là tail trên common support. Clock geometry upstream và bỏ chunk dư là hai thay đổi riêng. |
| K2 | peak − hard | Chính sách peak rescale so với clamp cứng sau decode; arm đã chọn bằng selection pilot, primary whole. Không chọn lại limiter từ confirmation. |
| K3 | Z646 − B645 | Pad zero 8 samples trước encode và decode 646 frames so với baseline 645 frames; trim export về chiều dài input. Primary full/last3, không suy phục hồi true tail chỉ từ output dài hơn. |
| K5 | R10 − U10 | Phân bổ lại lưới Euler với cùng 10 NFE; không đổi weights hoặc chọn grid từ confirmation. Primary whole. |
| K7a | N10 − L10 | Bỏ việc dùng carry latent trong flow, giữ geometry linear overlap và chi phí encode carry. Đây là kiểm vai trò conditioning; không đo một fast path đã loại việc encode không dùng. |
| K7b | L_grid − W_grid | Bật fusion latent sau mỗi Euler update so với paths độc lập trên cùng lưới. Cùng canonical initialization, prompt, reference policy và luật waveform stitch; không dùng L10 làm đối chứng quy riêng effect cho fusion. |

Các lựa chọn và giới hạn được khóa trong [K2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K2.md), [K3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K3.md), [K5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K5.md), [K7](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K7.md), [waveform implementation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md) và [latent implementation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md). K1+ có cohort/protocol và bảng support trong [report scale](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md). Identity checks xác nhận adapter baseline trong runtime đã thử, không là bằng chứng hiệu quả của arm can thiệp.

## Chính sách dừng, input coverage và output support

Gọi L là chiều dài input, W là cửa sổ input và H là stride, với 0 < H ≤ W. `chunk_starts` giữ các vị trí iH < L và, khi bật SkipChunk, dừng tại vị trí đầu tiên thỏa iH + W ≥ L. Vì các cửa sổ liên tiếp chồng lấn hoặc tiếp giáp, các vị trí sau đó không bổ sung miền input chưa phủ. Đây là mô tả logic coverage; không chứng minh output của các chunk sau giống output trước hoặc không ảnh hưởng chất lượng. Model phi tuyến, carry conditioning và phép trộn vẫn có thể làm thay đổi vùng đã phủ, nên cần so sánh ghép cặp thực nghiệm. [Mã engine](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/src/v25/engine/core.py).

Input coverage không đồng nghĩa decoder trả đủ mẫu. Engine lưu chiều dài decode/stitch trước `fit_length`, còn export được pad phải hoặc trim về chiều dài input. K1+ so trên common valid support; vì vậy gain của SkipChunk không chứng minh đã khôi phục phần đuôi thiếu sau decode. S_fix restitch chính các chunks đã có của S_off trên input starts, không thêm model calls; nó giúp phân biệt clock/stitch placement với chính sách bỏ chunk. S_on−S_off đo toàn bộ hệ quả của việc bật chính sách dừng trong engine đã ghim, không riêng một thành phần số học của blend. K3 kiểm decode support bằng contrast riêng. [Worker K1+](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/scripts/v26/k1plus_inference_worker.py), [scale verdict](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md). [Đối chiếu source tại submission](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k1_methods_source_reading.json) xác nhận core và hàm inference worker giữ nguyên; metadata main được mở rộng cho scale.

## Cohort, selection và proxy

[Sơ đồ coverage và support](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/CHUNK_COVERAGE_FIGURE.md) trình bày geometry từ metadata của đủ cohort K1+. Khi số chunk thay đổi, cả số phần tử encode trong batch, số model calls, carry, stitch và số chunk exports có thể đổi theo chính sách. Vì vậy S_on−S_off là can thiệp lên toàn đường chạy đã định nghĩa; không dùng nó để gán gain riêng cho zero padding hoặc một thành phần trung gian chưa được cô lập. Runtime giữ thứ tự arm và first-call effects của protocol, không được diễn giải như benchmark phần cứng qua nhiều lần chạy độc lập.

Phạm vi runtime K7a cần đọc cùng implementation: L10 đặt `save_chunks=True`, ghi decoded chunks bên trong `wall_s`; N10 không ghi các chunk này nhưng vẫn encode carry trước khi bỏ conditioning trong flow. Đã đối chiếu source của bốn package inference và flags của đủ cohort trong [receipt runtime scope](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7a_runtime_scope_reading.json). Vì vậy delta runtime báo đường chạy đầy đủ đã khóa, bao gồm chênh I/O, không phải ước lượng riêng chi phí carry conditioning hoặc một fast path bỏ encode. Không trừ I/O, dựng CI điều chỉnh hay chạy lại inference sau outcome. Model load/common assembly được báo riêng; final export thuộc runtime của cả hai arm.

Các thí nghiệm K sử dụng official TRAIN được khóa bằng ID/hash trước metric phục hồi. “Fresh” chỉ nghĩa chưa thuộc các lượt SC203 bị loại trừ theo protocol; không chứng minh model chưa từng thấy dữ liệu khi huấn luyện. Nhãn vocal/no-vocal tự động và cân bằng tuyển chọn không phải human ground truth.

K1+ phân tích đủ 64 theo prereg, gồm pilot 16. K2/K3/K5/K7 báo confirmation 56 loại selection 8; 56 vẫn gồm confirmation 8 đã quyết định mở scale. Bảng all64 và các arm không được chọn giữ tính mô tả. Không gọi toàn bộ confirmation cohort độc lập với pilot continuation; không đổi cohort hoặc loại thêm pilot sau outcome.

K7 ghép ba degraded variants của cùng excerpt với clean reference lặp tương ứng. Đây là proxy để kiểm overlap/carry, không phải nhạc liên tục tự nhiên. Chín cửa sổ blend đã khóa được giảm thành mean trong từng nguồn trước bootstrap. Artificial splices được loại khỏi target theo geometry trước outcome nhưng vẫn ở whole. Việc các cửa sổ phụ thuộc nhau không làm tăng cỡ mẫu nguồn. [Scale protocol](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K7_SCALE_ANALYSIS.md), [implementation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md).

## Scoring và suy luận thống kê

Raw quyết định; aligned là sensitivity trên support thực tế. Không thêm local alignment, gain-fit, pad hoặc thay NA để cứu endpoint. K3 giữ riêng full primary và common diagnostic chưa aggregate; aligned last3 ViSQOL dưới độ dài thực thi vẫn NA. Các metric dự đoán không thay đánh giá cảm nhận hoặc validated robotic detector.

Decision profile giữ vùng đi vào gate và whole raw/aligned, bỏ microscope khám phá đã tách khỏi quyết định. K7 dùng cùng profile cho pilot/scale, giữ chín targets và whole; không chấm lại pilot. Whole K7 dùng các crops và phép gộp CLAP đã khóa; không gọi evaluator chỉ đọc phần đầu clip rồi gán nhãn whole. Với K có cả profile cũ và decision, registry ghi profile từng source/run; estimator dùng các field chung, không trung bình shard means hoặc reweight theo profile. [Profile K7](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7_DECISION_PROFILE.md), [numerical reproducibility](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/NUMERICAL_REPRODUCIBILITY.md).

K dùng percentile paired source-bootstrap 10.000 draws, seed 20261117. FAD là khoảng cách cohort của whole embeddings, dùng cùng chỉ số resampling cho reference/candidate/baseline; không lấy mean FAD từng nguồn hoặc từng shard. Estimator đã pin không loại finite-sample bias. WIN cần ít nhất một primary raw CI hoàn toàn dương, tất cả whole CI-bound non-inferiority gates và đủ evidence/runtime. NULL là đủ evidence nhưng không đạt WIN; INCONCLUSIVE giữ thiếu evidence. NI và NULL không là equivalence. CI là pointwise, chưa hiệu chuẩn conditional/family-wise coverage cho selection/continuation hoặc nhiều K/OR endpoints. [Contract K7](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/scripts/v28/k7_scale_contract.py), [giới hạn đo lường và CI](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md).

## Localisation và provenance

Localisation v29 là thiết kế riêng, yêu cầu ít nhất hai separator qua TRAIN trước khi mở subset test 60 đã khóa. Điều kiện đó không đạt; không có phép đo localisation test hoặc attribution VAE/transformer. Sep(C) chỉ là pseudo-reference; resum identity và agreement giữa separators không chứng minh true-stem accuracy. F8 vẫn trống, phần test còn lại chưa được đánh giá. [Ruling](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/TEST_SUBSET_RULING.md), [kết quả TRAIN và phạm vi kết luận](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md).

Audio/model/metric/bootstrap thực hiện trên Kaggle; máy điều phối chỉ đóng gói, kiểm metadata/hash/identity và render số đã có. Package và cohort được commit trước admission. K7 giữ score outputs trên cùng owner, bundle sao chép nguyên bytes và aggregate kiểm lại payload trước worker thống kê ghim; không vận chuyển embeddings qua tài khoản khác. Các lỗi hạ tầng và receipt exact FAIL vẫn được giữ cạnh remedy/ruling. Một fixture numerical không là bound đã chứng minh cho mọi nguồn hoặc backend. [Route](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7_OWNER_SCALE_AGGREGATE.md), [remedy](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7_MOUNT_REMEDY.md), [K7b receipt](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7b_scale_verdict_verified.json).


## Thời điểm khóa và giới hạn chứng cứ

Đã đối chiếu hashes cohort/protocol tại đúng submission commits của sáu package đầu: inference pilot hai nhánh, scorer pilot p00 hai nhánh và inference scale p0 hai nhánh. Các commit có trước start được manifest ghi nhận; receipt kiểm pilot cũng có trước lúc tạo package scale tương ứng. Profile decision được ghim trong scorer, không suy từ file hiện tại rằng byte cũ giống nhau. [Receipt chronology](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7_protocol_chronology_verified.json) lưu commit đầy đủ, thời điểm và hashes từng input. Đây là lịch sử Git/manifest/receipt của repo, không phải chứng nhận đăng ký trước bởi một registry độc lập. Các thay đổi hạ tầng về owner/bundle được giữ trong decision/remedy riêng; không trình bày toàn bộ hạ tầng hiện nay như đã có từ ngày thiết kế ban đầu.


# Kết quả

## Đơn vị bằng chứng và miền áp dụng

Nguồn được gọi là fresh khi chưa thuộc các lượt SC203 đã loại trừ trước lúc khóa cohort; đó vẫn là official TRAIN. Không diễn giải fresh là dữ liệu SonicMaster chắc chắn chưa gặp khi huấn luyện. K4 dùng archived TRAIN và được ghi riêng là khám phá. K7 dùng proxy ghép degraded variants của cùng excerpt; nhiều cửa sổ của một nguồn không phải các nguồn độc lập. Các phép xác nhận báo theo nguồn và can thiệp đã pin, không là đánh giá official test hoặc bài nhạc liên tục tự nhiên.

[Hình mean/CI và bảng provenance](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K_SCALE_FIGURE.md) trình bày các aggregate scale đã kiểm, giữ riêng vùng primary, cohort và chiều delta; không gộp các K thành một effect.

## Bỏ chunk dư: replication đã xác nhận tại64

Trên16 nguồn TRAIN mới của K1+, single-pass S_on so với official-loop S_off tăng PQ ở tail20s–hết common support: Δ+0.2662, CI95[+0.1816;+0.3529]; ViSQOL Δ+0.2252,[+0.1628;+0.2918]. Whole-clip tương ứng là PQ+0.0885,[+0.0604;+0.1173] và ViSQOL+0.0750,[+0.0552;+0.0957]. Các khoảng này là pilot theo nguồn, chưa là xác nhận ở scale. [PQ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-pq.jsonl), [ViSQOL](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/contrasts-visqol.jsonl).

Runtime pipeline trung bình S_on6.1485s/source so S_off11.3953s/source; paired delta−5.2469s, CI95[−6.0185;−4.1707], relative delta−45.58%,[−51.95%;−36.26%]. Trace gồm policy/export và first-call warmup, tách model setup. Đây là runtime inference, không phải thời gian scorer. [Runtime](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v25/jobs/v26-k1plus-aggregate-pilot-r1/collected/pilot-aggregate/inference-runtime.json).

K1+ **WIN** trên đủ 64 nguồn TRAIN đã khóa: raw tail S_on−S_off ΔPQ +0,307054 [+0,229557; +0,395787], ΔViSQOL +0,220620 [+0,184964; +0,257675]. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN. FAD -0,005218 [-0,013908; +0,002060]: NI theo margin +0,02; CI cắt 0 nên chưa có superiority. Runtime giảm -5,233744 [-5,668052; -4,732741] s/source theo chiều fix−baseline. [Verdict và bảng đầy đủ](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md).

Scale giữ toàn bộ64 theo prereg fixed S_on; không có arm selection như K2/K5. Pilot16 phía trên là lịch sử nhất quán, không thêm nguồn hoặc phép kiểm độc lập. Scorer trộn position/decision nhưng estimator/source weighting và vùng quyết định chung giữ nguyên. Không missing source ở primary/whole; không inference/embedding transport mới ở aggregate. Long proxy vẫn chỉ chẩn đoán hình học, không natural-song quality.

## K6: cấu hình oracle được thử không đủ headroom

First8 chọn oracle_g1; trên confirmation8, oracle_g1−zero_g1 whole raw có ΔViSQOL+0.004671, CI95[−0.001977;+0.012879] và ΔPQ−0.003978,[−0.012743;+0.002190]. Cả hai oracle-guidance arms không đạt headroom point gate đã khóa, nên KILL và không chạy input/self-reference. [Decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v25/jobs/v26-k6-aggregate-oracle-pilot-r1/collected/pilot-aggregate/pilot-decision.json).

Oracle là clean-first10s encode riêng trong cấu hình cụ thể; không phải upper bound được chứng minh cho mọi cách conditioning. Kết quả âm loại tuyến đã thử, không chứng minh mọi clean-reference strategy vô ích hoặc implementation sai. Selection/confirmation giữ riêng; không đổi guidance sau KILL.

## V0: gain ở mix không đủ vượt gate vocal

Diagnostic8 nguồn TRAIN vocal thuộc scope nominal EQ/Reverb so split_residual với codec_only, giữ separation-only và các native/resum controls. Ở mix raw whole, ΔPQ dương trên C:+0.134354, CI95[+0.048964;+0.255641], và X:+0.122399,[−0.041765;+0.303759]. Đây là mô tả, không mở lại route hay là claim giảm robotic. [Decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/decision.json), [source contrasts](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v25/jobs/v28-v0-aggregate-diagnostic-r1/collected/v0-aggregate/source-contrasts.jsonl).

Trên degraded pseudo-vocal, ΔPQ−0.231125, CI95[−0.514142;+0.055907], trong khi ΔViSQOL+0.170118,[+0.082056;+0.301883]. PQ point vượt loss margin−0.05 nên KILL_V0_TESTED_ROUTE theo prereg; CI PQ cắt0, không diễn giải thành CI xác nhận harm. Không thay candidate sau outcome và không mở V1. Pseudo-reference Sep(C).vocals chứa lỗi separator; bootstrap nguồn không loại bias này. Không có human listening hoặc detector robotic đã validated. [Prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/prereg/V0_DIAGNOSTIC.md), [controls raw/aligned](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/V_TRACK.md).

## K4: microscope khám phá không xác nhận cơ chế biên

K4 trên archived TRAIN16 giữ verdict INCONCLUSIVE. Whole S−Cv ViSQOL raw−0.14258, CI95[−0.23660;−0.05948]; đây là khác biệt của cấu hình archived, không là effect của fix K1+. Contrast MSE boundary64−middle64 modulo2048 có CI cắt0. Các cửa sổ và candidate rows phụ thuộc nhau; không gọi chúng là phát hiện độc lập hoặc chứng minh không có mọi lỗi biên. [Báo cáo và nguồn K4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/K4_POSITION_REPORT.md).

## Related work: credit clock fix upstream

[SonicMaster PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), mở24/08/2026, đã nêu shortfall2040 samples và cách căn clock theo VAE. Đối chiếu head`cdf43061f2474e54ec91bd0b4903eb3e5d15a229` cho thấy helper còn lặp theo start<total; clock geometry và bỏ chunk dư là hai can thiệp khác nhau. Phần đóng góp dự kiến SC203 là cô lập chunk dư và bằng chứng ghép cặp quality/runtime, không nhận clock fix là phát hiện đầu tiên. Không coi validation do tác giả PR báo cáo là phép đo SC203. [Đối chiếu đã lưu](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/UPSTREAM_PRIOR_ART.md).

## Numerical reproducibility và giới hạn hồ sơ

Trên fixture một nguồn pilot, decision profile tái lập profile cũ tới1 ULP float32 đối với các PQ sai khác quan sát được; max tuyệt đối4.76837158203125e−07. CLAP có max component difference4.044255435750599e−08, báo theo atol riêng. Reviewer đặt scalar atol1e−5, CLAP atol1e−6, rtol0 sau r4 và trước decision-scale outcomes; IDs/counts/support/flags/order vẫn exact. Giữ nguyên exact FAIL lịch sử và ruling PASS_NUMERICAL, không chạy parity/comparator thêm. [Receipt](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v28/provenance/decision_parity_v28b_ruling.json).

Các scorer đã gửi giữ nguyên. Aggregate chỉ dùng vùng chung, source weights và paired source bootstrap không đổi; registry ghi profile từng source/run. Một nguồn parity không chứng minh bound toàn cohort hoặc bound cho FAD phi tuyến; CI không bao gồm systematic scorer-version error. [Ghi chú phương pháp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/NUMERICAL_REPRODUCIBILITY.md).

K1+ WIN đã xác nhận; K3 Z646 NULL confirmation 56, K5 WIN nhỏ, K2 WIN nhỏ với peak. Hồ sơ chưa đủ cho A*/A hoặc Q1/Q2: còn thiếu contribution vượt một implementation, generality và diễn giải effect có ý nghĩa. V0 được giữ như diagnostic âm; không ghép thành phương pháp có lợi hoặc suy robotic quality.

## K5: gain xác nhận nhỏ với đánh đổi FAD

K5 R10−U10, xác nhận 56 nguồn ngoài selection8: raw whole ΔViSQOL +0,003278766 [+0,001168030; +0,005522116], ΔPQ +0,000511323 [−0,001978128; +0,003138721]. **WIN theo prereg**, cả năm CI-bound NI gates PASS. FAD tăng +0,003457225 [+0,000042735; +0,006936562], xấu đi nhưng vẫn trong margin +0,02; gain ViSQOL rất nhỏ, không có claim cảm nhận/robotic. Runtime tăng +0,039770706 s/source [+0,028565042; +0,050153054], cùng 10 NFE; aligned cũng WIN. [Verdict và evidence](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K5_SCALE_VERDICT.md).

R10 đã chọn trước scale; không chọn lại từ confirmation56. Source-bootstrap 10.000 draws, seed 20261117; raw quyết định và aligned sensitivity dùng cùng nguyên tắc cohort. FAD là cohort distance, không trung bình từng clip. OR giữa hai endpoint superiority và CI pointwise giữ nguyên prereg; không tự nhận multiplicity control. WIN không có nghĩa mọi metric đều tốt lên.

## K2: gain nhỏ xác nhận với peak scaling

K2 **WIN trên confirmation56**, peak−hard: raw whole ΔPQ +0.008421821 [+0.004246652; +0.012658242], ΔViSQOL +0.003301656 [+0.001601818; +0.005266608]. Cả năm whole CI-bound NI gates PASS; aligned sensitivity cũng WIN. FAD +0.000005069 [-0.004776638; +0.005459695] chỉ NI, không superiority. Runtime tăng +0.025690855 [+0.012568213; +0.039273866] s/source. Selection8 đã loại khỏi xác nhận; gain nhỏ, không claim cảm nhận/robotic hoặc generality. [Verdict và hashes](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K2_SCALE_VERDICT.md).

Không dùng confirmation8 để thay peak bằng limiter có số đẹp hơn. Carry factorial vẫn diagnostic; E3/E5 chưa là validated crackle labels. Tập xác nhận scale cố định, không dùng partial scores làm verdict.

## Localisation v29: không đủ điều kiện định vị

Selection r2 đã COMPLETE, kiểm một output selection và 93 screen metadata hashes/settings/cohort. Chỉ Mel-Band RoFormer PASS; HTDemucs và SCNet-small chỉ FAIL native-resum max > 0,30. Verdict **SEPARATOR_FLOOR_TOO_HIGH / TRAIN_SELECTION_INSUFFICIENT** theo ngưỡng tối thiểu hai. Test60 giữ đóng: chưa có contrasts/CI, không quy lỗi VAE hay transformer và không search thêm separator/ngưỡng. Mel platform vẫn CANCEL_ACKNOWLEDGED, worker COMPLETE đủ 24 nguồn; không rerun. [Báo cáo localisation và hashes](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md).

Những native-resum maxima vượt gate là kết quả TRAIN dưới screen đã khóa, không chứng minh separator sai hơn VAE hoặc transformer trên test. Resum residual không bound true-stem error, empirical calibration không loại shared model bias. Không có số ViSQOL/PQ/SI-SDR/features, raw/aligned hoặc subgroup trên test để diễn giải; bootstrap localisation chưa chạy. Đề xuất xử lý vocal riêng qua codec hay stem-aware restoration chỉ là phương án cho nghiên cứu TRAIN/fresh sau này, chưa được chọn từ bằng chứng hiện tại. V0 vẫn KILL.

## K3: primary NULL, common diagnostics chưa đủ

K3 **NULL trên confirmation 56**, Z646−B645, primary raw full/last3: ΔPQ +0.015462543 [-0.013532146; +0.045534429], ΔViSQOL -0.003309075 [-0.006048500; -0.000541434]. PQ chưa có superiority, ViSQOL giảm nhẹ; cả năm whole NI gates PASS. Aligned sensitivity INCONCLUSIVE vì last3 ViSQOL chỉ có 37/56 nguồn; 19 cửa sổ dưới 3 s giữ NA. NULL nghĩa là không đạt WIN theo gate, không chứng minh effect bằng 0. Pooled common vẫn INCOMPLETE_COMMON_AGGREGATION; p0 bất biến, không recompute hoặc transport. [Verdict, runtime và hashes](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K3_SCALE_VERDICT.md).

Whole raw FAD Δ-0.011747278 [-0.017495391; -0.005008712]; đây là endpoint phụ, không thay hai primary endpoints để mở WIN. Runtime Z646−B645 +0.002047516 [-0.014488471; +0.016800656] s/source, CI cắt 0. Selection 8 đã chọn Z646 trước scale và loại khỏi confirmation 56; không chọn lại reflect. Confirmation 8 pilot từng mở scale bằng ViSQOL point dương; kết quả scale không xác nhận hướng đó. Giữ pilot như lịch sử, không gộp thành phép kiểm độc lập.

Primary dùng full 1323000/last3; common 1320960 chỉ diagnostic chưa aggregate được. Aligned last3 ViSQOL dưới 3 s giữ NA, không pad/chấm lại; raw đủ 56 nguồn. NULL không là equivalence và không xác nhận padding khôi phục true tail hoặc cải thiện cảm nhận.

## K7a: carry OFF có gain PQ nhỏ theo prereg

K7a **WIN trên confirmation 56**, N10−L10 (carry OFF−ON), primary raw blend_mean: ΔPQ +0.010451608 [+0.001462799; +0.021424768], ΔViSQOL +0.001846464 [-0.002020856; +0.006082729]. Chỉ PQ đạt superiority; CI ViSQOL cắt 0. Cả năm whole NI gates PASS; aligned sensitivity cũng WIN, không required missingness. Whole raw FAD +0.000547174 [-0.002094088; +0.002226215] chỉ NI. Runtime -0.046233640 [-0.132388239; +0.051280342] s/source, CI cắt 0, chưa xác nhận speedup. Gain PQ nhỏ trên proxy ghép variants, không là cải thiện cảm nhận/robotic hoặc natural-song generality. [Verdict và evidence](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7A_SCALE_VERDICT.md).

L10 ghi decoded chunks trong wall_s, N10 không ghi; cả hai giữ carry encoding. Runtime gồm chênh I/O, không tách riêng chi phí conditioning; không trừ I/O, tính CI điều chỉnh hoặc chạy lại inference. [Source và flags](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7a_runtime_scope_reading.json). Confirmation 56 loại selection 8, giữ confirmation 8 của pilot; chín cửa sổ được giảm trong từng nguồn trước bootstrap. Pilot từng mở scale bằng point gate, không là phép xác nhận độc lập. [Lịch sử pilot](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7A_PILOT_VERDICT.md).

## K7b: latent consensus không đạt WIN trên proxy

K7b **NULL trên confirmation 56**, L_grid−W_grid, primary raw blend_mean: ΔPQ -0.019908603 [-0.038256978; -0.001890174], ΔViSQOL -0.021316428 [-0.039906314; -0.005152602]. Cả hai primary CIs dưới 0, không có superiority; cả năm whole NI gates PASS. Aligned sensitivity cũng NULL, required missingness rỗng. Whole raw FAD -0.002543418 [-0.005481187; +0.000668698] chỉ NI, chưa superiority. Runtime tăng +0.120248493 [+0.041072072; +0.200472280] s/source. NULL không là equivalence hoặc effect bằng 0. [Verdict và evidence](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7B_SCALE_VERDICT.md).

Chín cửa sổ blend được giảm thành mean trong từng nguồn trước source-bootstrap 10.000 draws, seed 20261117; chúng không là chín nguồn độc lập. Confirmation 56 loại selection 8, giữ confirmation 8 của pilot. Whole FAD là khoảng cách cohort với các source draws ghép cặp, không mean FAD từng nguồn; estimator không loại finite-sample bias. Target 3 s chỉ đạt điều kiện thực thi, chưa có validation cảm nhận riêng. Proxy ghép degraded variants của cùng excerpt, không phải bài nhạc liên tục tự nhiên.

Pilot INCONCLUSIVE_PILOT / SCALE_TO_64 đã mở scale bằng point gate; giữ nó như lịch sử, không như gain xác nhận. [Pilot](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7B_PILOT_VERDICT.md). Aggregate-r2 COMPLETE được kiểm độc lập 27 output hashes, 25 result pins, đủ 64 score receipts và 10.000 FAD draw IDs. Không tính lại metric/bootstrap trên Mac hoặc đổi contracts. Matched canonical initialization vẫn tính một lần mỗi arm; A²SB đã có stepwise audio consensus nên không nhận ý tưởng này là mới. [Receipt](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7b_scale_verdict_verified.json).

## Generality: AudioSR không qua gate bộ nhớ

AudioSR cost-r2 COMPLETE, **NOT_CHEAP_AT_LOCKED_SETTINGS**: chunk đầu mất 71,010 s, qua ngưỡng 180 s; peak reserved 14,264 GiB vượt ngưỡng 14 GiB. Output đủ mẫu, checkpoint đầy đủ, không OOM; chưa gọi metric hoặc chấm chất lượng. Đã kiểm sáu output hashes và một registry row. Park quality theo prereg, không hạ precision/steps hoặc nới gate; chưa có generality outcome. [Verdict và evidence](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AUDIOSR_COST_VERDICT.md). [Remedy đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AUDIOSR_DEPENDENCY_REMEDY.md).


## Phạm vi CI sau gate pilot

Tập confirmation56 loại tám nguồn chọn arm, nhưng vẫn gồm tám nguồn xác nhận pilot đã quyết định có scale hay không; vì vậy không gọi toàn bộ56 là độc lập với quyết định tiếp tục. K1+ dùng toàn64 theo prereg với pilot16 nằm trong đó. Các CI là paired source-bootstrap pointwise của cohort cuối; chưa hiệu chuẩn coverage có điều kiện trên việc qua gate pilot hoặc đồng thời trên nhiều K và OR endpoints. WIN giữ đúng nghĩa quy tắc đã khóa.

[Koopmeiners và cộng sự](https://pmc.ncbi.nlm.nih.gov/articles/PMC3641588/) phân biệt conditional estimation sau futility với tính chất trung bình qua stopping times. Đây là căn cứ để giới hạn diễn giải, không cho biết độ lớn bias của SC203. [Chang và cộng sự](https://pmc.ncbi.nlm.nih.gov/articles/PMC7954786/) cũng phân biệt futility với early efficacy; không tự suy false-positive tăng chỉ vì có pilot gate. Không chạy lại/bootstrap lại, đổi estimand hoặc loại thêm pilot sau outcome. [Learning và phần mã đã đọc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md).


## Ý nghĩa của metric và độ lớn effect

PQ ở đây là điểm **Production Quality** do Audiobox dự đoán, không phải tỷ lệ preference hoặc Content Enjoyment; [nguồn định nghĩa](https://arxiv.org/html/2502.05139v1). ViSQOL là MOS-LQO dự đoán với support/mode đã pin, không phải MOS đo bằng người. Các delta nhỏ chỉ được báo theo đơn vị và CI; chưa có calibration đúng miền để gọi chúng là mức cải thiện cảm nhận tối thiểu. Cùng cỡ cohort và bootstrap ghép cặp không chứng minh bias FAD triệt tiêu; [nguồn FAD](https://arxiv.org/html/2311.01616v2). Vì vậy kết luận chính giới hạn ở metric và runtime của pipeline đã kiểm. [Đọc nguồn và phạm vi áp dụng](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md).


NI là non-inferiority: loại trừ mức suy giảm vượt biên đã khóa theo CI, không có nghĩa No Improvement hoặc tương đương tuyệt đối. Một CI cắt 0 chưa đủ xác lập NI; phải đối chiếu đúng cận CI với margin của metric. WIN còn cần ít nhất một primary endpoint có CI hoàn toàn dương và đủ evidence/runtime. [Contract đã khóa](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/scripts/v26/scale_contract.py), [receipt K1+](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v28/provenance/k1plus_scale_verdict_verified.json).


## Miền độ dài của các target ngắn

K3 last3 và K7 blend windows dùng 3 s theo contract đã khóa. Ngưỡng này là điều kiện thực thi, chưa là validation cảm nhận: [ViSQOL](https://github.com/google/visqol/blob/master/README.md#guidelines) khuyến nghị khoảng 8–10 s, còn [Audiobox v1](https://arxiv.org/html/2502.05139v1) §2.3/4.3 chủ yếu mô tả clip 10–30 s. Giữ verdict theo prereg và n/NA thực tế; không suy lợi ích cảm nhận từ một CI hoặc nới gate sau outcome. [Đối chiếu code và nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md).


## Diễn giải kết quả âm và phạm vi cơ chế

K1+ cô lập một quyết định của vòng lặp trên implementation ghim: xử lý thêm chunk khi đã phủ đủ tín hiệu có thể đổi phần đuôi và chi phí. Đây là bằng chứng can thiệp trong setup đã thử; không tự chứng minh cùng chính sách dừng sẽ đem lại gain cho mọi model hoặc bài nhạc dài. Clock geometry đã có upstream PR5, nên đóng góp dự kiến là phép cô lập và đo ghép cặp, không nhận phát hiện shortfall là mới. [Đối chiếu mã upstream](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/UPSTREAM_PRIOR_ART.md).

K3 phân biệt hoàn thiện chiều dài decode với cải thiện endpoint đã chọn. Việc whole FAD giảm không thay được primary full/last3 chưa đạt WIN; aligned thiếu support cũng không thành bằng chứng không có effect. K7b giữ cùng lưới và initialization nhưng không xác nhận gain của fusion latent trong proxy này. Kết quả đó không kiểm trực tiếp A²SB, vốn khác representation và thuật toán; cũng không cho phép gán cơ chế gây giảm metric nếu chưa có thí nghiệm nhận dạng cơ chế. [K3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K3_SCALE_VERDICT.md), [K7b](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7B_SCALE_VERDICT.md), [prior art audio consensus](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/learn/K7_PRIOR_ART_UPDATE.md). K7a xác nhận gain PQ nhỏ của carry OFF dưới gate và proxy riêng, không xác nhận gain ViSQOL hoặc speedup; kết quả này không quy lỗi cho transformer nói chung.

K6 KILL loại tuyến clean-first10s reference dưới headroom gate đã khóa; đây không phải upper bound đã chứng minh cho mọi reference conditioning. V0 KILL loại split-residual trong separator/codec/scope đã thử; sự tăng metric ở mix không thay gate degraded pseudo-vocal. Localisation v29 thiếu hai separator qua TRAIN nên chưa có phép đo để quy lỗi cho VAE hoặc transformer. Ba kết quả trả lời ba câu hỏi khác nhau, không gộp thành kết luận rằng vocal separation nói chung không có ích. [K6](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K6_PILOT_VERDICT.md), [V0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/V_TRACK.md), [localisation](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md).

AudioSR chạy được ở cấu hình đã khóa nhưng không qua headroom bộ nhớ; quality chưa đo. Vì vậy việc đọc thấy pattern chunk dư ở code model thứ hai chỉ hỗ trợ câu hỏi về khả năng tổng quát, chưa là replication thực nghiệm. Bài hiện có thể mô tả audit có controls và các giới hạn này; claim về cải thiện cảm nhận, robotic, natural-song generality hoặc định vị nguyên nhân vẫn chưa được hỗ trợ. Không đổi model, metric hoặc gate để lấp các khoảng trống sau outcome. [Cost verdict](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AUDIOSR_COST_VERDICT.md), [paper decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/PAPER_DECISION.md).


# Thảo luận

## Chính sách dừng là đối tượng can thiệp

K1+ cho bằng chứng ghép cặp rằng xử lý thêm chunk sau khi input đã được phủ có thể làm xấu các endpoint đuôi và tăng chi phí trong cấu hình SonicMaster được thử. Việc một chunk không bổ sung coverage chưa đủ để kết luận output của nó không có tác dụng: model phi tuyến, carry conditioning và phép trộn vẫn có thể thay đổi vùng đã phủ. So sánh S_on−S_off cung cấp phép đo cho chính quyết định dừng đó. Kết quả hữu ích ở mức implementation vì nó nối một điều kiện vòng lặp cụ thể với metric và runtime của cùng nguồn. [K1+ scale](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md), [coverage và support](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/CHUNK_COVERAGE_FIGURE.md).

Contrast này bao gồm các hệ quả đi kèm chính sách: số chunk được encode, model calls, carry, stitch và export. Nó chưa tách riêng ảnh hưởng của zero padding khỏi các thành phần ấy. Runtime cũng giữ thứ tự arm và first-call effects của protocol, không là benchmark phần cứng với nhiều lần chạy độc lập. Do đó không diễn giải gain thành một định luật rằng bỏ chunk cuối luôn cải thiện mọi pipeline. Sửa clock geometry và dừng chunk dư là hai can thiệp khác nhau; upstream PR5 đã có phần geometry trước SC203. [Phương pháp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_METHODS_DRAFT.md), [prior art](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/UPSTREAM_PRIOR_ART.md).

K3 bổ sung một phân biệt quan trọng: tăng support giải mã không tự bảo đảm chất lượng ở đuôi. Raw full/last3 không đạt WIN, dù whole FAD ở bảng phụ giảm. Aligned last3 ViSQOL chỉ có 37/56 nguồn vì 19 cửa sổ không còn đủ độ dài sau alignment; INCONCLUSIVE ở đây giữ nguyên thiếu evidence, không phải xác nhận không có effect. Pooled common vẫn INCOMPLETE và không được thay bằng một kết luận trên subset. [K3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K3_SCALE_VERDICT.md).

## Gain nhỏ cần giữ trade-off và miền đo

K2, K5 và K7a đạt quy tắc WIN nhưng không cho cùng một loại lợi ích. K2 tăng hai primary whole metrics với runtime tăng. K5 tăng ViSQOL rất nhỏ trong khi FAD xấu đi, dù vẫn nằm trong biên không kém hơn, và runtime tăng. K7a chỉ đạt superiority ở PQ trên các cửa sổ blend của proxy; CI ViSQOL và runtime cắt 0. Những khác biệt này cần đi cùng nhãn WIN, vì nhãn đó không có nghĩa mọi metric đều tốt lên hoặc người nghe sẽ thích đầu ra hơn. [K2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K2_SCALE_VERDICT.md), [K5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K5_SCALE_VERDICT.md), [K7a](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7A_SCALE_VERDICT.md).

Ở K7a, L10 ghi decoded chunks trong vùng wall_s còn N10 không ghi; cả hai vẫn encode carry. Delta runtime đo đường chạy đã khóa và chứa chênh I/O, không đo riêng chi phí conditioning hoặc một fast path đã bỏ encode. Không có cơ sở báo speedup, trừ I/O khỏi số đã đo hoặc dựng CI điều chỉnh sau outcome. Gain PQ cũng không định vị lỗi ở transformer nói chung. [Đối chiếu source và flags](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7a_runtime_scope_reading.json).

PQ dự đoán production quality; ViSQOL là metric dự đoán theo recipe và support cụ thể. Các target ngắn được dùng theo contract thực thi, nhưng chưa có validation cảm nhận riêng cho miền đó. FAD đo khoảng cách ở mức cohort; ghép cặp và giữ cùng cỡ mẫu không tự loại finite-sample bias. Nghiên cứu không có human listening hoặc detector robotic đã validate, nên hiệu ứng metric được giữ đúng đơn vị và phạm vi, không đổi thành preference hay bằng chứng giảm robotic. [Phạm vi metric đã đọc](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md), [numerical reproducibility](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/NUMERICAL_REPRODUCIBILITY.md).

## Localisation chưa nhận dạng được tầng gây lỗi

Câu hỏi ưu tiên về vocal được kiểm tới điều kiện dùng separator như một công cụ đo. Chỉ Mel-Band RoFormer qua TRAIN screen; HTDemucs và SCNet-small không qua native-resum maximum đã khóa. Vì chưa đủ hai separator đạt, các contrasts Sep(Cv)−Sep(C) và Sep(S)−Sep(Cv) trên test chưa được thực thi. Verdict SEPARATOR_FLOOR_TOO_HIGH phải đọc cùng subreason TRAIN_SELECTION_INSUFFICIENT: nó không phải phép đo cho thấy sàn lỗi trên test cao, cũng không xác nhận VAE hoặc transformer là nguyên nhân. [Localisation report](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md), [ruling test](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/TEST_SUBSET_RULING.md).

Với accompaniment được định nghĩa bằng residual, tổng hai stems đúng mixture theo phép dựng ngay cả khi vocal ước lượng sai. Với native stems, sai số tổng vẫn chỉ phản ánh mixture fidelity. Đồng thuận giữa các separator là điều kiện kiểm độ bền hữu ích nhưng không loại shared bias hoặc biến pseudo-reference thành true stem. Vì vậy thay threshold, ép mixture consistency hoặc chọn thêm separator sau outcome sẽ trả lời một thiết kế khác. Vòng hiện tại giữ nguyên kết quả TRAIN và không mở test. [Learning về pseudo-reference](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md), [prereg](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PREREG_LOCALISATION.md).

V0 và v29 trả lời hai câu hỏi riêng. V0 loại tuyến split-before-codec đã thử theo degraded pseudo-vocal point gate; gain ở mix không thay điều kiện đó, còn CI PQ cắt 0 không xác nhận harm. v29 kiểm khả năng dùng separation để định vị và chưa qua điều kiện đo. Hai kết quả không chứng minh vocal separation nói chung vô ích. Đề xuất xử lý vocal riêng qua codec hoặc thêm điều kiện stem-aware vẫn chỉ là hướng cho một nghiên cứu TRAIN/fresh độc lập nếu có bằng chứng phân biệt được hai tầng; chưa có cơ sở chọn một hướng từ vòng này. [V0](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/V_TRACK.md), [bước tiếp chưa chạy](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LOCALISATION_REPORT.md).

## Kết quả âm giới hạn từng giả thuyết đã thử

K6 KILL chỉ loại cấu hình oracle clean-first reference dưới headroom gate đã khóa, không là upper bound cho mọi cách conditioning. K7b NULL giữ bằng chứng primary PQ và ViSQOL giảm trên proxy; nó không phải equivalence và không bác bỏ A²SB, vốn khác representation và thuật toán. K4 exploratory INCONCLUSIVE không được dùng để kết luận mọi lỗi biên đều vắng mặt. Mỗi verdict gắn với contrast, cohort và endpoint riêng; không gộp chúng thành một kết luận chung về codec, transformer hoặc latent fusion. [K6](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K6_PILOT_VERDICT.md), [K7b](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7B_SCALE_VERDICT.md), [A²SB](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/learn/K7_PRIOR_ART_UPDATE.md), [K4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/K4_POSITION_REPORT.md).

Giữ các kết quả âm cạnh gain giúp phân biệt việc đạt quy tắc quyết định với câu hỏi cơ chế còn chưa giải đáp. NULL không thay cho phép chứng minh tương đương; INCONCLUSIVE không thay cho kết quả âm đủ evidence; KILL theo pilot không chứng minh một họ phương pháp không thể hữu ích. Các nhãn này cần đọc cùng effect, CI, missingness và lý do gate. [Chỉ mục verdict](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_EVIDENCE_INDEX.md).

## Phạm vi thống kê, dữ liệu và khả năng tổng quát

Đơn vị resampling là nguồn. K1+ dùng đủ 64 nguồn gồm pilot 16; các scale có selection dùng confirmation 56 loại selection 8 nhưng giữ confirmation 8 đã quyết định mở scale. CI source-bootstrap pointwise mô tả cohort cuối theo estimator đã khóa; chưa được hiệu chuẩn conditional hoặc family-wise cho chuỗi lựa chọn, continuation và OR endpoints. Không dùng số cửa sổ hoặc số hàng registry làm tăng n, và không gọi toàn bộ confirmation 56 độc lập với quyết định pilot. [Phương pháp](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_METHODS_DRAFT.md).

Các nguồn K thuộc official TRAIN; fresh chỉ mô tả lịch sử tuyển chọn SC203, không chứng minh model chưa gặp chúng khi huấn luyện. Proxy K7 ghép degraded variants của cùng excerpt, không phải nhạc liên tục tự nhiên. AudioSR chỉ hoàn tất cost probe: reserved-memory vượt gate đã khóa, không OOM, chất lượng chưa đo. Pattern chunk dư trong code của model thứ hai tạo một câu hỏi có cơ sở về generality, chưa tạo replication chất lượng. [AudioSR](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AUDIOSR_COST_VERDICT.md), [K7a](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7A_SCALE_VERDICT.md).

Provenance ghi package, cohort, evaluator, source hashes và kết quả cùng exact ref; những liên kết đó giúp kiểm claim và phát hiện lệch snapshot. Chúng không khắc phục bias của pseudo-reference, xác nhận validity cảm nhận hoặc biến lịch sử Git thành đăng ký trước qua registry độc lập. Tương tự, numerical parity trên một fixture không bound sai số toàn cohort hoặc mọi backend. [Chronology](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k7_protocol_chronology_verified.json), [ruling numerical](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/NUMERICAL_REPRODUCIBILITY.md).

## Đóng góp hiện tại và khoảng trống của bài

Bằng chứng mạnh nhất hiện tại là can thiệp chính sách dừng có đối chứng trong một implementation và báo cáo các trade-off cùng kết quả âm. Clock geometry của upstream PR5, stepwise audio consensus của A²SB và thảo luận latent artifacts/segment consistency trong SonicMaster được credit như prior art. Phần thảo luận này không nhận các ý tưởng đó là mới và không suy tính mới chỉ từ việc hoàn tất các job. [Mở đầu và prior art](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_INTRO_DRAFT.md).

Framing phù hợp là audit pipeline trong miền đã kiểm. Attribution vocal, generality ngoài setup và ý nghĩa cảm nhận vẫn chưa được hỗ trợ; do đó đánh giá NOT_READY_FOR_TARGET_SUBMISSION giữ nguyên. Các khoảng trống là giới hạn khoa học của evidence hiện có, không phải lý do mở arm/model/cohort mới hoặc nới gate sau outcome. Một bản thảo đầy đủ hơn về diễn giải giúp người đọc đánh giá đúng kết quả, nhưng không tự nâng mức đóng góp lên A*/A hoặc Q1/Q2. [Paper decision](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/PAPER_DECISION.md), [readiness](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_READINESS.md).


# Hình và phạm vi diễn giải


## Sơ đồ coverage và support

Sơ đồ trình bày geometry đã ghi trong K1+, không phải waveform hoặc một thí nghiệm mới. Input dài 30 s, cửa sổ 30 s, stride 20 s. Vòng lặp S_off dùng starts 0 và 20 s; chunk thứ hai chứa 10 s dữ liệu thật rồi 20 s zero padding. S_on dừng sau chunk đầu đã phủ input. Hình chỉ vẽ vị trí input; vị trí decoded/stitch không được vẽ theo tỷ lệ này. [Protocol K1+](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/prereg/K1plus.md), [engine](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/src/v25/engine/core.py), [đối chiếu source tại submission](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k1_methods_source_reading.json).

Input 1.323.000 mẫu khác với 1.320.960 mẫu mỗi chunk decode. Phép đo K1+ giữ common valid support; export pad/trim về chiều dài input không là khôi phục nội dung thật ở 2.040 mẫu còn thiếu. K3 kiểm support bằng contrast riêng. S_fix chỉ restitch các decoded chunks của S_off theo true input starts, không gọi model thêm. Clock geometry có [upstream PR5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/UPSTREAM_PRIOR_ART.md); phần có evidence SC203 là chính sách bỏ chunk dư và phép đo ghép cặp. [K1+ scale](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md).

Caption đề xuất: Chính sách dừng sau coverage và vòng lặp tiếp tục theo starts. Chunk dư không thêm miền input chưa phủ, nhưng model phi tuyến và phép trộn có thể thay đổi output trên miền đã phủ. Vì vậy tính dư về coverage không tự chứng minh tính dư về output hoặc lợi ích chất lượng. K1+ kiểm toàn bộ hệ quả S_on−S_off trong implementation đã ghim; không cô lập riêng padding, thay đổi batch shape, conditioning hoặc phép trộn thành một nguyên nhân duy nhất.

Các số geometry được đọc từ metadata/source đã có; không load audio hoặc tính metric/bootstrap. [Receipt render](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/chunk_coverage_figure_rendered.json) ghim inputs và outputs. Tái tạo bằng `Rscript scripts/v29/render_chunk_coverage.R docs/v29/figures/chunk_coverage`.

![Sơ đồ coverage và support](figures/chunk_coverage.png)


## Sáu primary scale

Hình chỉ chép mean và CI95 từ các aggregate Kaggle đã có receipt độc lập. Không tính lại metric, estimator hoặc bootstrap trên Mac. Hình đủ sáu primary scale: K7a WIN qua PQ và K7b NULL đều có receipt độc lập. Không thay bằng số pilot hoặc partial cohort. [Receipt render](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/outputs/v29/provenance/k_scale_figure_rendered.json) ghi đúng danh sách item và hash nguồn của bản hình hiện hành.

| Item | Chiều delta | Vùng primary | Cohort quyết định |
|---|---|---|---|
| K1+ | S_on − S_off | tail, từ 20 s tới hết common support | TRAIN 64, gồm pilot 16 |
| K2 | peak − hard | whole, common support | confirmation 56, loại selection 8 |
| K3 | Z646 − B645 | last3, full support | confirmation 56, loại selection 8 |
| K5 | R10 − U10 | whole, common support | confirmation 56, loại selection 8 |
| K7a | N10 − L10 | mean của chín cửa sổ blend trong từng nguồn | confirmation 56, loại selection 8 |
| K7b | L_grid − W_grid | mean của chín cửa sổ blend trong từng nguồn | confirmation 56, loại selection 8 |

Caption đề xuất: Hiệu ứng ghép cặp raw theo nguồn của các can thiệp đã khóa trong SonicMaster. Điểm biểu diễn mean; thanh biểu diễn CI95 percentile source-bootstrap 10.000 draws, seed 20261117. Hai panel trên dùng vùng primary riêng của từng K; runtime dưới trái gồm pipeline/export, FAD dưới phải dùng toàn clip và là khoảng cách cohort. Các K có cohort và estimand riêng; hình không là một ước lượng gộp hoặc phép kiểm giữa các K. Các hiệu ứng nhỏ được in số để tránh phụ thuộc độ phân giải của trục chung.

WIN/NULL bên mỗi dòng là verdict toàn bộ prereg, không phải verdict riêng của metric trong panel. FAD chỉ là một trong năm whole non-inferiority gates; bảng đầy đủ ở các verdict report. K5 FAD tăng dù WIN theo gate, K3 FAD giảm dù primary NULL. K7a có PQ primary CI dương nhưng ViSQOL/runtime CI cắt 0; K7b có cả hai primary CIs dưới 0. FAD của cả hai chỉ NI, không superiority. K7 dùng proxy ghép degraded variants, không phải bài nhạc 90 s tự nhiên. L10 ghi decoded chunks trong wall_s, N10 không ghi; cả hai giữ carry encoding. Runtime gồm chênh I/O, không tách riêng chi phí conditioning; không trừ I/O, tính CI điều chỉnh hoặc chạy lại inference. Không diễn giải CI cắt 0 thành equivalence hoặc tự suy non-inferiority. CI pointwise chưa hiệu chuẩn có điều kiện theo pilot continuation hoặc đồng thời nhiều K/OR endpoints. Confirmation 56 vẫn gồm confirmation 8 dùng mở scale; K1+ giữ pilot 16. Các metric dự đoán không thay human listening hoặc validation cảm nhận đúng miền; target 3 s của K3/K7 có giới hạn đã nêu trong learning.

[K1+](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K1PLUS_SCALE_VERDICT.md), [K2](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K2_SCALE_VERDICT.md), [K3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K3_SCALE_VERDICT.md), [K5](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v28/K5_SCALE_VERDICT.md), [K7a](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7A_SCALE_VERDICT.md), [K7b](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/K7B_SCALE_VERDICT.md), [giới hạn đo lường](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md).

Lệnh tái tạo từ evidence hiện có: `.qa/v15-remote/bin/python scripts/v29/render_k_scale_evidence.py`. Python chỉ đọc/hash/định dạng metadata; R base graphics chỉ render các trường có sẵn. Không tải audio, weights hoặc chạy model/metric/bootstrap.

![Sáu primary scale](figures/k_scale_effects.png)


# Trích dẫn cốt lõi và phạm vi đọc

Danh mục dưới giữ metadata và giới hạn đọc của từng entry đã kiểm; chưa là bibliography đầy đủ. [Nguồn và ghi chú biên tập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/PAPER_REFERENCES.md).

## melechovsky2025sonicmaster

[SonicMaster, arXiv2508.03448v5](https://arxiv.org/abs/2508.03448v5), Melechovsky, Mehrish, Roy và Herremans; v5 ngày11/09/2026

Định danh mô hình và mục tiêu restoration/mastering. Metadata/abstract đã mở lại; các claim về vòng lặp SC203 dựa vào code ghim, không suy từ abstract. Record có journal reference ICML2026, nhưng entry ở đây trích đúng bản arXiv đã đọc, không tự điền volume/pages.

## sonicmaster2026pr5

[PR5 upstream](https://github.com/AMAAI-Lab/SonicMaster/pull/5), `zonnart17-collab`; head cdf43061f2474e54ec91bd0b4903eb3e5d15a229

Credit clock geometry/shortfall theo [audit lưu ngày17/11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v27/UPSTREAM_PRIOR_ART.md). Không gọi đây là paper hoặc kết quả SC203; trạng thái open trong audit là snapshot lịch sử.

## kong2025a2sb

[A²SB, arXiv2501.11311v2](https://arxiv.org/abs/2501.11311v2), Kong và cộng sự; v2 ngày13/08/2025

§3.6 và code mỗi bước sampling đã kiểm trong [prior-art note](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v26/learn/K7_PRIOR_ART_UPDATE.md). Không nhận audio consensus là ý tưởng mới của K7b; không suy NULL adaptation latent là phủ định paper. Không gán venue từ trang metadata không có venue.

## tjandra2025audiobox

[Meta Audiobox Aesthetics, arXiv2502.05139v1](https://arxiv.org/abs/2502.05139v1), Tjandra và cộng sự

§2.1–2.2/5.5 đã mở lại khi kiểm AGR45; tách điểm dự đoán PQ, CE và human pairwise evaluation. Không là calibration gain SC203. [Review](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/AGR45_REVIEW.md).

## chinen2020visqol

[ViSQOL v3, arXiv2004.09584v1](https://arxiv.org/abs/2004.09584v1), Chinen và cộng sự; QoMEX2020

Tên, thứ tự tác giả và năm từ arXiv; venue/DOI từ [IEEE](https://ieeexplore.ieee.org/abstract/document/9123150/). Giới hạn độ dài/mode trong bản thảo dựa vào Guidelines riêng phía dưới, không nói paper đã validate restoration3s.

## visqolguidelines

[ViSQOL README Guidelines](https://github.com/google/visqol/blob/master/README.md#guidelines), đọc18/11/2026

Tài liệu live được ghi ngày truy cập, không giả làm immutable commit. Sample rate/mode, downmix, độ dài khuyến nghị và gộp treatments đã đọc.

## gui2023fad

[Adapting Frechet Audio Distance for Generative Music Evaluation, arXiv2311.01616v2](https://arxiv.org/abs/2311.01616v2), Gui, Gamper, Braun và Emmanouilidou; v2 ngày05/03/2024

Các mục §3.1–3.3/4.1–4.4 đã ghi trong [Learning L9/L11](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md). Entry giữ bản arXiv; dòng “Submitted to IEEE ICASSP2024” không tự chứng minh acceptance. Không áp estimator mới cho SC203.

## evans2024stable

[Stable Audio Open, arXiv2407.14358v2](https://arxiv.org/abs/2407.14358v2), Evans và cộng sự

§2.1/4.1/5.2 đã đọc trong [Learning L4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/LEARNING_v29.md). Reconstruction VAE là bối cảnh; không chứng minh nguyên nhân giọng robot của SC203.

## liu2023audiosr

[AudioSR, arXiv2309.07314v1](https://arxiv.org/abs/2309.07314v1), Liu, Chen, Tian, Wang và Plumbley

Metadata/abstract nhận diện model; nhận định chunking dựa vào [code revision ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/905d5028caf499c48e0c2dbfad4654524d13b8fd/docs/v29/GENERALITY_CODE_READING.md), không suy từ abstract. Quality SC203 chưa đo; cost gate giữ nguyên.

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
