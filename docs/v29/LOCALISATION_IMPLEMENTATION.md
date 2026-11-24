# Hợp đồng thực thi localisation test60 — v29b

Khóa trước mọi scorer test60. Thời điểm: 2026-11-19T06:29:10.322508+00:00. Prereg và residual ruling giữ nguyên; đây là đối chiếu triển khai, không thay cohort, estimator, seed hoặc ngưỡng khoa học. Native TRAIN FAIL giữ phụ lục; không fixture/comparator mới.

## Dữ liệu và evaluator

Đúng60 ID đã khóa (48 vocal +12 no_vocal), sáu nhóm; X/C/Cv/V/S cùng prefix1320960 ở44.1kHz stereo. Ba separator đã chọn trên TRAIN; native vocal giữ nguyên, accompaniment=mixture−vocal. Index inference chỉ niêm phong sau ba job COMPLETE/verified; ghi exact attempt và SHA kết quả. Scorer rehash waveform trên Kaggle trước đọc. Mọi metric, đặc trưng và bootstrap chỉ Kaggle; Mac chỉ AST/metadata/hash.

Tái dùng source evaluator và wheels từ package decision K1+ `v26-k1plus-score-scale-p0-p2-r1`, gồm upstream logmel/SSIM/KL, ViSQOL binary/model, Audiobox PQ và alignment. Không sửa công thức/weights. KL lưu đơn vị gốc (không nhân1000), chiều candidate/reference như evaluator. Whole ViSQOL là trung bình ba crop rời bằng nhau theo contract hiện hành; head/tail là một crop. Self-reference được chấm thực tế, loss=Q(ref,ref)−Q(candidate,ref), không mặc định self=1/5. PQ lưu score từng phiên bản và candidate−reference, không gọi distance. SI-SDR có mã identity/NA; cap100 chỉ biểu diễn, không đưa identity vào trung bình hoặc gate.

Raw primary. Aligned dùng stereo-summed xcorr±4410 trên C clock riêng mỗi source/separator/stem; lags cùng cho tất cả contrast, common intersection năm phiên bản; không gain fit. Whole/head/tail cố định0–support/0–10s/20s–support. Floor F=max(f_s TRAIN đã khóa, cross-separator C distances) trên raw whole, giữ cùng F khi báo aligned; không tái hiệu chuẩn từ Cv/S. Native resum không trộn vào residual floor. Floor accompaniment là control dùng cùng f_s vocal, không calibration độc lập cho accompaniment.

## Gates được dịch đúng từ prereg §5

Đủ48 vocal cho raw whole A/B/F và loss Mel-SSIM/ViSQOL trên cả ba model. Thiếu một primary thì không LOCALISED. Với mỗi hướng A hoặc B: lower CI95 của raw(stage−F)>0 và raw(stage−other)>0; ít nhất2/3 separator cùng đạt. Trong chính các model đó, lower CI95 của raw loss Mel-SSIM và loss ViSQOL cho stage−other cũng phải>0.

Cụm prereg “cùng hướng sau alignment” được thực thi là **mean aligned(stage−F)>0 và mean aligned(stage−other)>0**, với đủ48 giá trị aligned. Không thêm yêu cầu lower CI aligned>0: bản nháp code chưa commit từng thêm yêu cầu đó và đã sửa trước scorer/outcome. CI aligned vẫn báo đầy đủ. Model còn lại có hướng đối lập với CI loại0 ở raw hoặc aligned sẽ veto. Không làm gate dựa head/tail, nhóm, no-vocal, PQ, KL, SI-SDR hoặc pitch.

Thứ tự subreason cố định: MISSING_PRIMARY; SEPARATOR_DISAGREEMENT khi≥2 raw geometry nhưng có opposite CI; ALIGNMENT_SENSITIVE khi≥2 raw geometry nhưng không đủ2 cùng hướng aligned; METRIC_DISAGREEMENT khi≥2 aligned geometry nhưng thiếu concordance primary metrics; BELOW_ENVELOPE khi không hướng nào có≥2 model vượt floor; còn lại NO_DOMINANT_STAGE. Umbrella giữ SEPARATOR_FLOOR_TOO_HIGH, không gọi tất cả các subreason là separator kém. Đây là operational dominance, không causal attribution.

## Bootstrap và missingness

10000 paired source draws, numpy default_rng seed20261118. Thứ tự RNG: vocal trước no_vocal, sáu tên nhóm theo lexical; members theo danh sách cohort đã khóa. Mỗi nhóm lấy8 hoặc2 có hoàn lại; nối các nhóm cho ALL. Cùng draws dùng cho mọi model/metric/contrast; group tables dùng chính block đó. Primary complete: trung bình48 nguồn, tương đương equal group weighting; percentile95. Không thay seed hoặc draws của K.

Primary thiếu không được lấy available-case CI để mở gate. Secondary thiếu: báo n/expected_n, missing IDs và finite bootstrap draws; available-value mean/CI là mô tả conditional on availability, không ước lượng thay thế cho full cohort hoặc equal-group target khi missingness mất cân bằng. Không điền NA=0, không loại ID khỏi cohort. Identity SI-SDR cap không là giá trị hữu hạn để average. Pitch chỉ có khi≥100 jointly voiced frames; flatness cần≥1; luôn báo count và voiced disagreement. Feature subprocess ghim librosa0.10.2 riêng, không đổi runtime0.11.0 của evaluator chính.

Leakage báo riêng raw whole 10log10((energy vocal+1e−12)/(energy mixture+1e−12)) cho từng source/model/version và bootstrap cùng draws theo class/nhóm. No-vocal vẫn là nhãn tự động; bảng này không đánh giá ground-truth separation. RMS/cross-model C và NA cũng được giữ. CLAP/FAD là optional trong prereg, không chạy ở vòng này.

## Đóng gói và độ phủ

30 core shards×2 nguồn và60 supplement shards×1 nguồn, theo thứ tự cohort (không nhìn score). Mỗi nguồn chấm ba model×vocal/acc cộng mixture, raw/aligned, whole/head/tail, A/B/I/J. Sáu bundle cùng owner, mỗi bundle15 scalar result JSON, chỉ copy bytes/hash để tránh giới hạn số mounts; không transport sang account khác. Aggregate chỉ admit đủ90 shards, đủ60 mỗi kind, không partial-cohort verdict. Một dispatcher submit/collect private packages đã commit; giữ≤5CPU/2GPU gồm QUEUED. Không rerun COMPLETE ref.

Báo cáo phải có bảng A/B/F, raw/aligned, class/stem/group, missingness/leakage và native appendix. Giới hạn bắt buộc: không true stems; HTDemucs-derived labels; pseudo-reference/shared separator bias; C/Cv không causal intervention tách riêng transformer; CI pointwise không FWER; test60 chỉ định vị, không chọn/tune/WIN, F8 vẫn trống.


## Routing pool trước score — 2026-11-19T07:01:04.681321+00:00

Theo authority mở rộng tài khoản trong docs/KAGGLE_POOL.md,90 scorer mới phân sáu owner READY,15 jobs/owner; mapping đã khóa tại outputs/v29/provenance/scoring_account_plan.json. Sáu bundle giữ cùng owner với scorers tương ứng; aggregate nthkhanh chỉ mount scalar bundles qua private grants đã có, không transport hoặc waveform cục bộ. Các inference đã submit giữ aajayagh; H1 không đổi. Đây là thay orchestration trước outcome, không sửa các worker/hash metric hoặc contract thống kê. Chỉ prepare sau ba inference COMPLETE/verified và sealed index đã commit.


## 2026-11-19T07:24:37.263946+00:00 — localisation core remedy1: thư mục tạm, không đổi metric

Hai exact refs nthkhanh/sc203-v29-test-core-p00-r1 và maitvng/sc203-v29-test-core-p15-r1 ERROR ở Extras.__init__: /kaggle/temp/v20-visqol thiếu parent, sau bootstrap PASS và trước vòng nguồn/metric. Đây là lỗi wrapper của Codex. Bounded preparer cũ đã kết thúc; dispatcher/remote jobs không hủy. R1 PREPARED được giữ và đánh dấu SUPERSEDED_PRE_SUBMIT; các ref đã submit tiếp tục tới terminal và được dispatcher thu trước tạo replacement. Một remedy: tạo /kaggle/temp bằng mkdir(parents=True,exist_ok=True) trước Extras; không thay evaluator, source/cohort, floor, thresholds, bootstrap hoặc dữ liệu. Không fixture/parity.

Mapping attempt cố định tại outputs/v29/provenance/core_scoring_attempts.json:20packages core cũ chuyểnr2 sau ERROR/thu hoặc superseded;10core chưa tạo dùngr1 sửa wrapper. Supplementr1 và six-owner routing giữ nguyên. Aggregate lấy exact attempts từ mapping, không subset/quality selection. Trường previous_failed_ref cũng trỏ package superseded trước submit; không tuyên bố chúng đã chạy/lỗi. Dùng nguồn sửa giống nhau cho cả30 core, không thay metric theo outcomes.


## 2026-11-19T16:59:17.934351+00:00 — export và renderer trước aggregate

Canonical tables.json giữ nguyên. Worker xuất thêm các JSON parts cố định1000rows, giữ mean/CI/missingness đã tính và hashes; tránh giới hạn5MB/file của collector mà không thay statistic/draw/gate. Toàn bộ code trước export bất biến. Renderer `scripts/v29/report_localisation.py` chỉ chạy sau full aggregate90proof/sáu bundle đã verified; ghép parts phải khớp canonical SHA, chép verdict và CI, giữ all-scope tables và ghi CHAT_OUTBOX. Không waveform/metric/bootstrap, không fixture; chưa chạy renderer vì chưa đủ dependency. [Source review](../../outputs/v31/provenance/localisation_reporting_static_review.json).
