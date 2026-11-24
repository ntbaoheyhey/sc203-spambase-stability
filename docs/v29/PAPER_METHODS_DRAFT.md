# Bản nháp phương pháp — audit các can thiệp đã khóa

Bản nội bộ dựa trên các prereg và receipt hiện có; không mở thí nghiệm, thay estimator hoặc sửa gate. Bối cảnh và contribution ở [bản nháp mở đầu](PAPER_INTRO_DRAFT.md). Kết quả nằm ở [bản nháp results](../v28/PAPER_RESULTS_DRAFT.md); trạng thái thực thi có thời điểm ở [STATE](../v26/STATE.md). K1+/K2/K3/K5/K7a/K7b primary scale đều đã kiểm đủ cohort; [receipt K7a](../../outputs/v29/provenance/k7_scale_verdict_verified.json) bổ sung vào provenance cùng các verdict riêng.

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

Các lựa chọn và giới hạn được khóa trong [K2](../v26/prereg/K2.md), [K3](../v26/prereg/K3.md), [K5](../v26/prereg/K5.md), [K7](../v26/prereg/K7.md), [waveform implementation](../v26/prereg/K7_WAVEFORM_IMPLEMENTATION.md) và [latent implementation](../v26/prereg/K7_LATENT_IMPLEMENTATION.md). K1+ có cohort/protocol và bảng support trong [report scale](../v28/K1PLUS_SCALE_VERDICT.md). Identity checks xác nhận adapter baseline trong runtime đã thử, không là bằng chứng hiệu quả của arm can thiệp.

## Chính sách dừng, input coverage và output support

Gọi L là chiều dài input, W là cửa sổ input và H là stride, với 0 < H ≤ W. `chunk_starts` giữ các vị trí iH < L và, khi bật SkipChunk, dừng tại vị trí đầu tiên thỏa iH + W ≥ L. Vì các cửa sổ liên tiếp chồng lấn hoặc tiếp giáp, các vị trí sau đó không bổ sung miền input chưa phủ. Đây là mô tả logic coverage; không chứng minh output của các chunk sau giống output trước hoặc không ảnh hưởng chất lượng. Model phi tuyến, carry conditioning và phép trộn vẫn có thể làm thay đổi vùng đã phủ, nên cần so sánh ghép cặp thực nghiệm. [Mã engine](../../src/v25/engine/core.py).

Input coverage không đồng nghĩa decoder trả đủ mẫu. Engine lưu chiều dài decode/stitch trước `fit_length`, còn export được pad phải hoặc trim về chiều dài input. K1+ so trên common valid support; vì vậy gain của SkipChunk không chứng minh đã khôi phục phần đuôi thiếu sau decode. S_fix restitch chính các chunks đã có của S_off trên input starts, không thêm model calls; nó giúp phân biệt clock/stitch placement với chính sách bỏ chunk. S_on−S_off đo toàn bộ hệ quả của việc bật chính sách dừng trong engine đã ghim, không riêng một thành phần số học của blend. K3 kiểm decode support bằng contrast riêng. [Worker K1+](../../scripts/v26/k1plus_inference_worker.py), [scale verdict](../v28/K1PLUS_SCALE_VERDICT.md). [Đối chiếu source tại submission](../../outputs/v29/provenance/k1_methods_source_reading.json) xác nhận core và hàm inference worker giữ nguyên; metadata main được mở rộng cho scale.

## Cohort, selection và proxy

[Sơ đồ coverage và support](CHUNK_COVERAGE_FIGURE.md) trình bày geometry từ metadata của đủ cohort K1+. Khi số chunk thay đổi, cả số phần tử encode trong batch, số model calls, carry, stitch và số chunk exports có thể đổi theo chính sách. Vì vậy S_on−S_off là can thiệp lên toàn đường chạy đã định nghĩa; không dùng nó để gán gain riêng cho zero padding hoặc một thành phần trung gian chưa được cô lập. Runtime giữ thứ tự arm và first-call effects của protocol, không được diễn giải như benchmark phần cứng qua nhiều lần chạy độc lập.

Phạm vi runtime K7a cần đọc cùng implementation: L10 đặt `save_chunks=True`, ghi decoded chunks bên trong `wall_s`; N10 không ghi các chunk này nhưng vẫn encode carry trước khi bỏ conditioning trong flow. Đã đối chiếu source của bốn package inference và flags của đủ cohort trong [receipt runtime scope](../../outputs/v29/provenance/k7a_runtime_scope_reading.json). Vì vậy delta runtime báo đường chạy đầy đủ đã khóa, bao gồm chênh I/O, không phải ước lượng riêng chi phí carry conditioning hoặc một fast path bỏ encode. Không trừ I/O, dựng CI điều chỉnh hay chạy lại inference sau outcome. Model load/common assembly được báo riêng; final export thuộc runtime của cả hai arm.

Các thí nghiệm K sử dụng official TRAIN được khóa bằng ID/hash trước metric phục hồi. “Fresh” chỉ nghĩa chưa thuộc các lượt SC203 bị loại trừ theo protocol; không chứng minh model chưa từng thấy dữ liệu khi huấn luyện. Nhãn vocal/no-vocal tự động và cân bằng tuyển chọn không phải human ground truth.

K1+ phân tích đủ 64 theo prereg, gồm pilot 16. K2/K3/K5/K7 báo confirmation 56 loại selection 8; 56 vẫn gồm confirmation 8 đã quyết định mở scale. Bảng all64 và các arm không được chọn giữ tính mô tả. Không gọi toàn bộ confirmation cohort độc lập với pilot continuation; không đổi cohort hoặc loại thêm pilot sau outcome.

K7 ghép ba degraded variants của cùng excerpt với clean reference lặp tương ứng. Đây là proxy để kiểm overlap/carry, không phải nhạc liên tục tự nhiên. Chín cửa sổ blend đã khóa được giảm thành mean trong từng nguồn trước bootstrap. Artificial splices được loại khỏi target theo geometry trước outcome nhưng vẫn ở whole. Việc các cửa sổ phụ thuộc nhau không làm tăng cỡ mẫu nguồn. [Scale protocol](../v26/prereg/K7_SCALE_ANALYSIS.md), [implementation](../v26/prereg/K7_SCALE_IMPLEMENTATION.md).

## Scoring và suy luận thống kê

Raw quyết định; aligned là sensitivity trên support thực tế. Không thêm local alignment, gain-fit, pad hoặc thay NA để cứu endpoint. K3 giữ riêng full primary và common diagnostic chưa aggregate; aligned last3 ViSQOL dưới độ dài thực thi vẫn NA. Các metric dự đoán không thay đánh giá cảm nhận hoặc validated robotic detector.

Decision profile giữ vùng đi vào gate và whole raw/aligned, bỏ microscope khám phá đã tách khỏi quyết định. K7 dùng cùng profile cho pilot/scale, giữ chín targets và whole; không chấm lại pilot. Whole K7 dùng các crops và phép gộp CLAP đã khóa; không gọi evaluator chỉ đọc phần đầu clip rồi gán nhãn whole. Với K có cả profile cũ và decision, registry ghi profile từng source/run; estimator dùng các field chung, không trung bình shard means hoặc reweight theo profile. [Profile K7](K7_DECISION_PROFILE.md), [numerical reproducibility](../v28/NUMERICAL_REPRODUCIBILITY.md).

K dùng percentile paired source-bootstrap 10.000 draws, seed 20261117. FAD là khoảng cách cohort của whole embeddings, dùng cùng chỉ số resampling cho reference/candidate/baseline; không lấy mean FAD từng nguồn hoặc từng shard. Estimator đã pin không loại finite-sample bias. WIN cần ít nhất một primary raw CI hoàn toàn dương, tất cả whole CI-bound non-inferiority gates và đủ evidence/runtime. NULL là đủ evidence nhưng không đạt WIN; INCONCLUSIVE giữ thiếu evidence. NI và NULL không là equivalence. CI là pointwise, chưa hiệu chuẩn conditional/family-wise coverage cho selection/continuation hoặc nhiều K/OR endpoints. [Contract K7](../../scripts/v28/k7_scale_contract.py), [giới hạn đo lường và CI](LEARNING_v29.md).

## Localisation và provenance

Localisation v29 là thiết kế riêng trên test60 khóa trước outcome, gồm48 vocal+12 no-vocal. Native TRAIN screen thiếu hai separator PASS; ruling v29b trước test giữ native vocal/residual accompaniment ở cả ba model và giữ nguyên calibration, cohort, contrast, estimator/gates. Resum NOT_APPLICABLE_IDENTITY không là true-stem accuracy. Full90proof/sáu bundle mới mở aggregate với stratified source-bootstrap10000/seed20261118; raw primary, aligned sensitivity,≥2/3 cùng hướng vượt floor và veto đã prereg. Sep(C) là pseudo-reference, không causal identification. F8 trống, ngoài60 không mở waveform để đánh giá official. [Ruling](TEST_SUBSET_RULING.md), [prereg/deviation](PREREG_LOCALISATION.md).

Audio/model/metric/bootstrap thực hiện trên Kaggle; máy điều phối chỉ đóng gói, kiểm metadata/hash/identity và render số đã có. Package và cohort được commit trước admission. K7 giữ score outputs trên cùng owner, bundle sao chép nguyên bytes và aggregate kiểm lại payload trước worker thống kê ghim; không vận chuyển embeddings qua tài khoản khác. Các lỗi hạ tầng và receipt exact FAIL vẫn được giữ cạnh remedy/ruling. Một fixture numerical không là bound đã chứng minh cho mọi nguồn hoặc backend. [Route](K7_OWNER_SCALE_AGGREGATE.md), [remedy](K7_MOUNT_REMEDY.md), [K7b receipt](../../outputs/v29/provenance/k7b_scale_verdict_verified.json).


## Thời điểm khóa và giới hạn chứng cứ

Đã đối chiếu hashes cohort/protocol tại đúng submission commits của sáu package đầu: inference pilot hai nhánh, scorer pilot p00 hai nhánh và inference scale p0 hai nhánh. Các commit có trước start được manifest ghi nhận; receipt kiểm pilot cũng có trước lúc tạo package scale tương ứng. Profile decision được ghim trong scorer, không suy từ file hiện tại rằng byte cũ giống nhau. [Receipt chronology](../../outputs/v29/provenance/k7_protocol_chronology_verified.json) lưu commit đầy đủ, thời điểm và hashes từng input. Đây là lịch sử Git/manifest/receipt của repo, không phải chứng nhận đăng ký trước bởi một registry độc lập. Các thay đổi hạ tầng về owner/bundle được giữ trong decision/remedy riêng; không trình bày toàn bộ hạ tầng hiện nay như đã có từ ngày thiết kế ban đầu.


Các nghiên cứu H dùng prereg riêng. H1/H2/H3/H4/H7 bootstrap10000/seed20261119, không đổi seed K. H5 hồi cứu dùng seed20261117, Bonferroni hai target endpoints rồi Holm sáu claims; chưa kiểm FWER cho composite WIN gồm NI/FAD hoặc lịch sử selection. [Phương pháp v30](../v30/PAPER_METHODS_v30.md), [H5](../v30/H5_REPORT.md).
