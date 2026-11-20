# Kế hoạch thống kê v33 — bản trước E0

Kế hoạch phân biệt mô tả khám phá trên DEV_FIT với suy luận ở gate/xác nhận. Chưa có số IAD DEV_GATE khi viết. Cỡ mẫu và biên riêng loại lỗi chỉ được khóa sau E0; không được chỉnh theo outcome gate. C3 là người chạy thống kê trên Kaggle; C1 đọc kết quả và áp luật.

## Đơn vị và estimand

Đơn vị độc lập là **nguồn nhạc**, không phải variant, crop, stem hay frame. Tính trung bình các variant đủ điều kiện trong từng nguồn trước khi lấy trung bình giữa nguồn; báo số nguồn và số variant riêng cho toàn bộ, 5 nhóm và 19 loại. C3 khóa trọng số nhóm ở manifest; panel vocal được báo riêng, không gộp đếm trùng. So sánh luôn dùng cùng nguồn, crop, reference và scorer commit. Nguồn thiếu endpoint không biến thành 0; báo missingness/coverage theo arm và lý do.

## Bootstrap và kiểm định

Mặc định 10.000 lần bootstrap cặp theo nguồn, seed cố định 20261120. Mỗi draw lấy cùng chỉ số nguồn cho mọi arm, lưới w/alpha và metric; nếu stratify, giữ strata/trọng số đã khóa. Các CI95 là percentile mô tả. Với contrast tuyến tính tại điểm cố định, kiểm một phía dùng bootstrap dưới null bằng cách center paired source differences; p có hiệu chỉnh cộng một, không suy p=0. Với FAD và matched-PQ có alpha ước lượng, không center một per-source contrast giả: C3 phải hiệu chuẩn bootstrap null có ràng buộc hoặc phép đảo CI cho toàn functional trên E0 trước LOCKED. Chưa chọn estimator hợp lệ thì chưa áp Holm để gọi WIN. C3 kiểm khả năng bao phủ bằng E0/simulation, đặc biệt với n nhỏ hoặc skew; không tự đổi estimator sau gate.

FAD là thống kê cấp phân phối: bootstrap cụm nguồn và tính lại FAD từ embedding, giữ covariance/cutoff/precision đã pin, báo bias mẫu hữu hạn. Không có per-source FAD. KL phải ghi rõ raw hay nhân 1000; không áp margin raw vào cột nhân 1000. ViSQOL/loudness/alignment dùng chính sách khóa; raw là primary, aligned là sensitivity nếu harness hợp lệ.

## Họ claim và các lần nhìn dữ liệu

G1 có bốn claim superiority: Mel-SSIM và Multi-Mel-SNR so với S; hai metric đó so với blend tại PQ khớp. Holm cho bốn p một phía, đồng thời phải đạt ngưỡng effect trong G1_RULE. Giữ cả p raw, p điều chỉnh và CI95; không gọi CI95 pointwise là CI simultaneous. PQ/quality/type-specific NI là điều kiện giao nhau bắt buộc, kiểm cận CI một phía ở alpha đã cấp; không lấy việc một metric tốt bù metric lỗi xấu.

DEV_GATE được mở tối đa bốn sự kiện cả dự án, mỗi sự kiện tối đa alpha 0,0125 theo phân bổ Bonferroni trước; G1 dùng tối đa hai vòng thiết kế, phần còn lại dành G2. Phân bổ này chỉ hợp lệ khi p của từng event còn được hiệu chỉnh đúng dưới null. Dùng lại cùng nguồn sau khi sửa thiết kế theo verdict có thể phá điều kiện đó; Bonferroni đơn thuần không sửa adaptive reuse. Đề xuất trước LOCKED: mỗi event dùng một panel nguồn mới, tách nhau; E0 xác định n mỗi panel rồi C3 đề xuất thêm nguồn chưa huấn luyện/chấm nếu 300 nguồn hiện có không đủ. Chưa tự chia 300 thành bốn panel thiếu power, chưa mở POWER_RESERVE hoặc chuyển nguồn. Nếu dùng lại panel, phải khóa một họ thiết kế hữu hạn trước mọi outcome và điều chỉnh theo toàn họ, hoặc có phương pháp suy luận thích ứng được kiểm riêng. Không mặc định đã bảo đảm FWER. CONFIRM là tập độc lập, một lần, Holm alpha 0,05 cho họ claim xác nhận đã liệt kê khi freeze. Ablation prompt/vocal và tương tác theo nhóm là họ riêng khóa trước G2; 19-type breakdown còn lại mô tả với CI, không quảng bá từng p đẹp.

## So đường biên tại PQ khớp

Khóa lưới w và alpha, nhánh/đoạn nội suy, phạm vi PQ và cách xử lý không đơn điệu từ DEV_FIT. C2 freeze đúng một w vận hành cho G1; đường toàn bộ được báo mô tả. Với PQ của IAD tại w đó, tìm alpha trên các đoạn kề nhau trong **thứ tự alpha**, không sắp xếp điểm theo fidelity. C4/C3 khóa đoạn chính từ DEV_FIT; nội suy tuyến tính quality/fidelity trong đoạn, dựng lại phép ghép PQ trong từng bootstrap.

Lưới blend chính gồm đúng 11 alpha từ 0 đến 1 bước 0,1. Diagnostic actual matched-point theo ACK C1/C4-021 được phép tối đa một điểm mỗi vòng thiết kế, hai điểm tổng, chỉ DEV_FIT và budget riêng. C1/C3 pin w/target/đoạn trước run; endpoint thì reuse, đoạn phẳng hoặc ngoài support thì NOT_IDENTIFIABLE, không chạy đuổi target. Đây không phải mở rộng lưới chính. CI conditional ở alpha đã freeze chỉ mô tả sai số nội suy; không thay bootstrap whole-functional của matched-PQ claim.

Không ngoại suy. Nếu PQ không nằm trong support baseline đã khóa, matched-PQ superiority chưa chứng minh; dùng nhánh ITERATE/KILL theo luật, không chọn w khác từ DEV_GATE. Báo đường blend đầy đủ để thấy nhánh không đơn điệu. Nếu nhiều đoạn giao cùng PQ, baseline chính phải là nhánh mạnh nhất được xác định trên DEV_FIT; kiểm nhạy cảm với mọi nhánh trên gate, điều chỉnh họ comparisons trước khi claim vượt toàn bộ frontier. Nội suy là xấp xỉ giữa điểm đã chấm, không là kết quả waveform mới; cần actual matched-point trên DEV_FIT để lượng hóa sai số nội suy so với ngưỡng khoa học.

## E0 và cỡ mẫu

C3 cung cấp SD của paired source contrasts, covariance giữa endpoints, độ ổn định scorer/embedding, phân bố theo nhóm và missingness trên DEV_FIT. Ước tính ban đầu n = ceil(((z_(1-alpha)+z_(1-beta))*SD/delta)^2), beta=0,2; xác nhận bằng mô phỏng cluster trên E0 cho toàn quy tắc AND, NI và multiplicity. Với alpha-spending/Holm dùng mức bảo thủ tương ứng, không dùng n của kiểm một metric không điều chỉnh. Nếu n cần vượt panel dự kiến, chỉnh panel trước lần gate đầu tiên bằng nguồn chưa mở outcome; không tăng n sau khi thấy gate để cứu p.

[E0_INTAKE](E0_INTAKE.md) cụ thể hóa bảng C3 cần trả; nhận partial theo endpoint để không chặn review. Variance baseline dùng thay IAD phải ghi là assumption. Bootstrap draw ngoài matched-PQ support hoặc functional không xác định phải được đếm và xử lý bằng rule khóa trước, không lặng lẽ loại khỏi CI. FAD dùng recipe/reference/trọng số đã pin và báo sensitivity theo n; cùng n không tự chứng minh bias đã triệt tiêu.

Power cho MUSHRA phải dùng người nghe và đoạn làm hai nguồn biến thiên; không nhân ratings thành n độc lập. Kế hoạch P3 sẽ được khóa riêng trước tuyển người. Đủ power không bảo đảm gain cảm nhận; không dùng metric có training loss làm bằng chứng duy nhất.

**Phân biệt detect power với power toàn GO (ACK C3-040, trước outcome):** công thức n ở trên ước tính khả năng bác bỏ delta=0 khi true effect bằng delta mục tiêu; nó không cho power 80% của quy tắc còn yêu cầu sample mean >= chính ngưỡng +0,03/+0,5. Nếu true mean nằm đúng biên đó và phân bố lấy mẫu xấp xỉ đối xứng, xác suất qua riêng điều kiện sample mean chỉ xấp xỉ 50%, dù n tăng. E0 phải báo riêng (i) detect>0 ở effect mục tiêu và (ii) joint-GO sensitivity trên lưới true effects được định trước, gồm các mức cao hơn ngưỡng, cùng PQ/type NI và covariance assumptions. Không hứa đạt 80% toàn AND tại biên, không hạ ngưỡng sau khi nhìn outcome.

## Đóng băng và báo cáo

Trước event, pin dataset manifest, exclusions, C2/C4 FREEZE, scorer, rule, stats, configs, phiên bản metric và expected coverage. Ghi mọi lần release DEV_GATE vào GATE_LOG. Khi lỗi hạ tầng xảy ra trước outcome, sửa cùng cấu hình và lưu sự cố; nếu đã lộ một phần outcome thì tính một lần mở gate và không dùng nó để chỉnh ngưỡng. C1 không rerun test60/official cũ hoặc chọn D1 từ các số đó.

## Chi tiết listening P3

Thiết kế cụ thể ở [MUSHRA_ANALYSIS_PLAN](MUSHRA_ANALYSIS_PLAN.md), vẫn DRAFT: ba paired contrasts, eligible/screened panels định trước, mixed model trên difference theo người và nguồn, Holm và sensitivity bootstrap hai chiều. C1 chưa nhận power, rating hoặc numerical calibration; 24 người/12 nguồn là dự toán. Không lấy các ratings phụ thuộc làm số mẫu hoặc chỉnh mô hình theo p.
