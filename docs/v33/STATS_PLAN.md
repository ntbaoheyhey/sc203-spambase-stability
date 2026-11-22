# Kế hoạch thống kê v34 trước DEV_GATE

C1 đã xét năm cỡ mẫu cho E3 và H-C1 và giữ DEV_GATE đóng cho cả hai. Với H-C1 w=0,50, ngay cả cận trên từ mười điều kiện đã thấp hơn mục tiêu 80% trên phân bố FIT. Phần dưới ghi kế hoạch trước outcome, gồm bốn phép so chính và các biên không kém hơn. [Quyết định và giả định E0](G1_RULE.md#cận-trên-power-của-h-c1-trước-cổng)

## Đơn vị và estimand

Đơn vị độc lập là **nguồn nhạc**. Quần thể chính là hợp các biến thể đơn lỗi dark, xband, comp hoặc volume đủ điều kiện với mọi biến thể của nguồn vocal. Mỗi hàng xuất hiện một lần. Lấy trung bình các biến thể đủ điều kiện trong nguồn rồi cân đều các nguồn. Dùng cùng crop, reference, support và scorer cho hai arm của mỗi phép so. Báo độ phủ theo nguồn và biến thể, lý do thiếu, panel vocal và bảng mô tả đủ 19 loại. [Mask FOCUS đã khóa](../v34/FOCUS_v34.md)

## Bootstrap và kiểm định

Mặc định 10.000 lần bootstrap cặp theo nguồn, seed cố định 20261120. Mỗi draw lấy cùng chỉ số nguồn cho mọi arm, lưới w/alpha và metric; nếu stratify, giữ strata/trọng số đã khóa. Các CI95 là percentile mô tả. Với contrast tuyến tính tại điểm cố định, kiểm một phía dùng bootstrap dưới null bằng cách center paired source differences; p có hiệu chỉnh cộng một, không suy p=0. Với FAD và matched-PQ có alpha ước lượng, không center một per-source contrast giả: C3 phải hiệu chuẩn bootstrap null có ràng buộc hoặc phép đảo CI cho toàn functional trên E0 trước LOCKED. Chưa chọn estimator hợp lệ thì chưa áp Holm để gọi WIN. C3 kiểm khả năng bao phủ bằng E0/simulation, đặc biệt với n nhỏ hoặc skew; không tự đổi estimator sau gate.

FAD là thống kê cấp phân phối: bootstrap cụm nguồn và tính lại FAD từ embedding, giữ covariance/cutoff/precision đã pin, báo bias mẫu hữu hạn. Không có per-source FAD. KL phải ghi rõ raw hay nhân 1000; không áp margin raw vào cột nhân 1000. ViSQOL/loudness/alignment dùng chính sách khóa; raw là primary, aligned là sensitivity nếu harness hợp lệ.

## Họ claim và các lần nhìn dữ liệu

G1 dùng bốn phép kiểm superiority một phía. Với mỗi endpoint Mel-SSIM và Multi-Mel-SNR, kiểm hiệu E3 trừ blend ở PQ khớp và hiệu E3 trừ DFT0 thực dụng. Áp Holm cho bốn p trong cùng sự kiện. Báo hiệu, p gốc, p sau Holm và CI95 mô tả. GO còn cần PQ không kém hơn DFT0, cùng các điều kiện ViSQOL, FAD-CLAP, raw KL và bốn thuộc tính FOCUS so với S theo chiều và biên trong G1_RULE. Fidelity so với S được báo mô tả. Điều kiện để quy lợi ích cho X là E3 hơn IAD-S ở cùng PQ trên cả hai endpoint. [Các phép so và biên G1](G1_RULE.md)

Dự án có tối đa bốn sự kiện DEV_GATE, với alpha tối đa 0,0125 mỗi sự kiện. G1 có tối đa hai vòng thiết kế. C1 và C3 xác định n và panel trước sự kiện đầu tiên. Trong 300 nguồn DEV_GATE hiện có 256 nguồn thuộc hợp FOCUS/vocal. Mỗi nguồn chỉ thuộc một panel sự kiện. C3 cân bằng các panel theo nhãn vocal và bốn loại lỗi trước khi mở outcome. Cỡ mẫu và cách chia tối đa 256 nguồn GATE phụ thuộc power toàn luật. POWER_RESERVE dành cho quyết định mở rộng CONFIRM trước khi mở outcome IAD trên DEV_GATE, theo SPLIT_RULE_v33. CONFIRM dùng một lần, với Holm ở alpha 0,05 cho họ claim đã khóa. Ablation prompt/vocal và tương tác theo nhóm thuộc họ G2. Bảng 19 loại dùng CI mô tả.

## So đường biên tại PQ khớp

C2 khóa một w vận hành cho G1. C4-v34-005 đã khóa lưới 16 mức α từ 0 tới 0,50 cách 0,05, sau đó từ 0,60 tới 1 cách 0,10. Các bảng thăm dò C3-v34-052 và 056 dùng 11 mức cách 0,10. Khi có điểm mới, ghi rõ lưới, số nguồn và số cặp của mỗi kết quả. Ở điểm ước lượng và trong từng lượt bootstrap nguồn, tính lại PQ của E3 và toàn bộ lưới. Xét mọi đoạn nối hai alpha kề nhau có giao với PQ đích. Nội suy tuyến tính tại mỗi giao điểm. Với từng endpoint, lấy fidelity cao nhất của blend trong tất cả các giao điểm, rồi lấy E3 trừ giá trị đó. Hai endpoint có thể đạt cực đại ở hai alpha khác nhau. Đoạn phẳng đúng PQ đích dùng đầu mút có fidelity cao hơn cho từng endpoint.

Khi so lưới 11 và 16 mức trên cùng nguồn, cùng lượt bootstrap, cùng PQ đích và cùng giá trị tại 11 nút cũ, khoảng từ PQ thấp nhất đến cao nhất của lưới 16 mức chứa toàn bộ khoảng của lưới 11 mức. Do nội suy liên tục theo α, mọi lượt có ít nhất một nghiệm trên lưới cũ vẫn có giao trên lưới mới. Vị trí nghiệm và hai hiệu fidelity phải tính lại. Quan hệ về số lượt này chỉ áp dụng khi giữ đúng cohort cùng các lượt lấy mẫu.

Phép kiểm sai số nội suy trên DEV_FIT dùng tối đa một điểm blend thực mỗi vòng thiết kế và hai điểm tổng theo thiết kế đã ghi. C2 chọn w, C4 xác định điểm blend để render, C3 chấm và báo chênh với giá trị nội suy. Dùng lại đầu mút đã đo khi phù hợp. Nếu không xác định được một alpha cho phép đo đó, ghi rõ lý do. CI tại alpha cố định mô tả sai số của phép đo này.

Khi PQ đích nằm ngoài miền của toàn bộ lưới, hiệu tại PQ khớp để trống. Báo số lượt không có giao trên tổng số lượt, cùng CI có điều kiện nếu có. Phép so thiếu support được xử lý theo nhánh hành động của G1_RULE. C3 hiệu chuẩn suy luận cho toàn phép ghép trước LOCKED. [Bảng hiệu và độ phủ](../v34/P1_PARETO.md)

## Hai phép so đã định cho H-C1 trên DEV_FIT

C2-130 chọn ba cấu hình vòng hai trước khi có kết quả đánh giá. Để đo tác dụng của nhãn lỗi, lấy prompt-vocal trừ no-prompt trên cùng stem HTDemucs. Để đo tác dụng của nhánh giọng, lấy prompt-vocal trừ no-vocal với cùng đầu vào nhãn. Ba arm có cùng số tham số, loss E3, ngân sách và cách lấy mẫu TRAIN. Mỗi hiệu mô tả tác dụng khi yếu tố còn lại đang bật. Tương tác nhãn × stem cần thêm cấu hình tắt cả hai, nên hai hiệu hiện có chỉ giải đáp hai câu hỏi trên. [Thiết kế của C2](../lanes/c2/IAD_DESIGN.md)

Báo các hiệu tại cùng w để thấy cả thay đổi PQ và fidelity, rồi ghép đường đối chứng tại PQ của cấu hình đầy đủ theo quy tắc mọi nghiệm ở trên. Giữ cặp theo nguồn, mask FOCUS 28/140 và các lượt lấy mẫu chung trên DEV_FIT32. Bảng xband tách đóng góp của 9 biến thể xband khỏi 131 biến thể còn lại với trọng số nguồn ban đầu. Kèm ΔPQ, ΔViSQOL và sai số cosin xband để người đọc thấy việc chép lại lỗi bên cạnh thay đổi fidelity. Các phép so này phục vụ thiết kế trên DEV_FIT. GATE_OPEN_COUNT vẫn bằng 0. [Phân rã hiệu của E3](../../outputs/lanes/c2/v34_xband_panel_contribution.csv)

Ở điểm đã khóa w=0,50, C1-149 đề nghị C3 kiểm lại bốn hiệu fidelity và hai hiệu PQ cho hai phép ablation trên FOCUS. Với mỗi lưới đối chứng, báo PQ đích của bản đầy đủ, số lượt có giao, số lượt thiếu giao và số lượt cả hai fidelity cùng tăng trên toàn bộ lượt lấy lại bài. Một CI95 có điều kiện vẫn có thể tính được khi đường trung bình thiếu giao. Trong trường hợp đó, hiệu điểm ở cùng PQ để trống. Các hiệu ở cùng w dùng tất cả bài có đủ điểm cho chính chỉ số đó. [Hai hệ bỏ đầu vào của C2](../lanes/c2/IAD_DESIGN.md)

### So giọng của ứng viên với blend tại PQ bản phối

C2-147 khóa prompt-vocal ở w=0,50. C3-v35-024 xác lập mức đối chứng cho 17 bài có giọng/119 cặp ở PQ bản phối 7,16587. Mỗi lượt lấy lại cùng các bài cho điểm bản phối và khoảng cách stem. Với từng bộ tách, C3 chọn khoảng cách nhỏ nhất đến stem sạch trong các nghiệm blend đạt PQ đích của lượt. Hiệu phục hồi ứng viên trừ blend, tính bằng điểm phần trăm, là 100 lần hiệu khoảng cách (blend trừ ứng viên) chia cho phần khoảng cách của S vượt sàn. Tử và mẫu được tính sau khi cân đều các bài.

Có 9.950/10.000 lượt giao khi dùng đủ 17 bài. CI95 của hiệu ghép dùng các lượt có giao, còn số lượt cùng thuận về bản phối và cả ba phép đo giọng dùng mẫu số 10.000. Một lượt thuận về bản phối khi cả Mel-SSIM và Multi-Mel-SNR cao hơn cả blend cùng PQ và DFT0 cố định. Một lượt thuận về giọng khi khoảng cách đến stem sạch nhỏ hơn blend theo cả ba bộ tách. H-C1 có 8.880 lượt thuận về bản phối. C3-v35-028 đã đếm trực tiếp 8.880 lượt cũng đạt điều kiện giọng. [Bốn nhóm kết quả ghép](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_mix_vocal_joint.csv). Nếu chỉ đủ một tập con, C3 tính lại PQ, nghiệm blend và mức phục hồi trên chính tập con đó. [Đối chứng giọng tại PQ của prompt-vocal](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv) · [Bản phối ở điểm đã khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv)

### Chọn điểm vòng cuối theo C2-141

Trước khi có điểm H-C1, C2 đăng ký một ứng viên mới là prompt-vocal tại C2-141/142, giao ở pin C2-143. [Quyết định của C2](../lanes/c2/DECISIONS.md) No-prompt và no-vocal là hai ablation để đo phần đóng góp của nhãn và của stem. E3 vòng một đã FREEZE tại w=0,25. C2 xét bốn w dương và báo w=0 làm mốc. Các điểm có giao trên đường trung bình của FOCUS được xét Pareto theo ba đại lượng gồm PQ ứng viên và hai hiệu trước blend khớp PQ. Một điểm bị trội khi một điểm khác ít nhất bằng ở cả ba đại lượng và cao hơn ở ít nhất một đại lượng.

C2 ưu tiên các điểm Pareto có hai hiệu dương trước cả blend và DFT0, đồng thời các ước lượng guard nằm phía cho phép của các biên G1. Các guard còn thiếu được chấm trên DEV_FIT trước khi xác lập đủ điều kiện. Trong nhóm ưu tiên, C2 chọn số lượt mà cả hai fidelity đều cao hơn cả hai đối chứng trên cùng lượt nguồn là lớn nhất. Nếu bằng nhau, lấy PQ gần S nhất trên FOCUS, rồi lấy w nhỏ hơn. Khi nhóm ưu tiên rỗng, xếp các điểm Pareto còn giao theo cùng thứ tự và ghi điều kiện thiếu hoặc bất lợi. Khi mọi điểm trung bình đều thiếu giao, ghi kết quả ngoài miền cho cả đường. [Các biên và luật cổng](G1_RULE.md#quyết-định-trước-outcome-theo-bàn-giao-v35)

Mỗi điểm báo tỷ lệ khớp trên 10.000 lượt, số lượt thuận trên cả 10.000 và CI95 có điều kiện. Đếm thắng bốn phép so cần bảng ghép của C3 trên cùng lượt. P1 ghi riêng số lượt vượt blend, số lượt vượt DFT0 và số lượt vượt cả hai. Bảng biên ghi từng chỉ số đã đo và độ phủ còn thiếu của chính cấu hình đó. Để đọc FAD-CLAP của E3, dùng hiệu ghép E3 trừ S trên cùng 28 nguồn/140 cặp, cùng w và cùng seed với bảng điểm phát triển. C3 dùng E0 riêng để đánh giá khả năng qua toàn luật của ứng viên được C2 chọn.

## E0 và cỡ mẫu

C3 cung cấp SD của paired source contrasts, covariance giữa endpoints, độ ổn định scorer/embedding, phân bố theo nhóm và missingness trên DEV_FIT. Ước tính ban đầu n = ceil(((z_(1-alpha)+z_(1-beta))*SD/delta)^2), beta=0,2; xác nhận bằng mô phỏng cluster trên E0 cho toàn quy tắc AND, NI và multiplicity. Với alpha-spending/Holm dùng mức bảo thủ tương ứng, không dùng n của kiểm một metric không điều chỉnh. Nếu n cần vượt panel dự kiến, chỉnh panel trước lần gate đầu tiên bằng nguồn chưa mở outcome; không tăng n sau khi thấy gate để cứu p.

[E0_INTAKE](E0_INTAKE.md) cụ thể hóa bảng C3 cần trả; nhận partial theo endpoint để không chặn review. Variance baseline dùng thay IAD phải ghi là assumption. Bootstrap draw ngoài matched-PQ support hoặc functional không xác định phải được đếm và xử lý bằng rule khóa trước, không lặng lẽ loại khỏi CI. FAD dùng recipe/reference/trọng số đã pin và báo sensitivity theo n; cùng n không tự chứng minh bias đã triệt tiêu.

P3 là nghiên cứu nghe nội bộ sau freeze. Số người và số đoạn là hai đại lượng riêng. Báo số người thực, hiệu ghép và CI95 theo đoạn có điều kiện trên panel nội bộ.

**Cỡ mẫu theo xác suất qua toàn luật.** Trong kịch bản làm việc, hiệu thật là +0,03 Mel-SSIM và +0,5 dB so với cả blend lẫn DFT0, PQ ngang DFT0 và các sai số thuộc tính/chất lượng ngang S. Hai mức fidelity là đầu vào của mô phỏng. GO dùng bốn kiểm superiority với mốc 0, Holm, support PQ và đầy đủ điều kiện NI. Mô phỏng thêm kịch bản giảm một nửa hiệu fidelity và kịch bản PQ −0,025 theo G1_RULE. Với mỗi n, báo power từng phần, power toàn luật, sai số Monte Carlo và độ nhạy với phương sai DEV_FIT. C1 chọn n nhỏ nhất khả thi đạt mục tiêu 80% cho toàn luật trong kịch bản làm việc. [Kịch bản và hành động GO, ITERATE, KILL](G1_RULE.md)

## Đóng băng và báo cáo

Trước event, pin dataset manifest, exclusions, C2/C4 FREEZE, scorer, rule, stats, configs, phiên bản metric và expected coverage. Ghi mọi lần release DEV_GATE vào GATE_LOG. Khi lỗi hạ tầng xảy ra trước outcome, sửa cùng cấu hình và lưu sự cố; nếu đã lộ một phần outcome thì tính một lần mở gate và không dùng nó để chỉnh ngưỡng. C1 không rerun test60/official cũ hoặc chọn D1 từ các số đó.

## Độ nhạy của các hiệu EXT theo tên nghệ sĩ ghi công

Với danh mục MedleyDB đã chuẩn bị, phân tích chính cân đều bài. Ở các điểm vận hành cố định, với mỗi đối chứng và metric scalar, lấy hiệu giữa hai hệ trên cùng biến thể, bình quân các biến thể đủ điểm trong từng bài, rồi bình quân các bài. CI95 chính lấy lại bài theo cặp. Giữ chung các biến thể, stem và đầu ra hệ thống của mỗi bài trong một lượt.

C1 ghi phép nhạy bổ sung trước khi có điểm EXT. Trên chính các bài đủ dữ liệu cho phép so, lấy trung bình hiệu theo bài trong từng `credited_artist`, sau đó cân đều các tên có mặt. CI95 mô tả của đại lượng này lấy lại các tên ghi công với xác suất bằng nhau, giữ toàn bộ bài của mỗi tên được lấy. Dùng 10.000 lượt và seed 20261120 như phân tích chính. Báo số bài, số biến thể ghép và số tên thực có cho từng phép so. Chênh giữa hai trung bình cho biết kết quả thay đổi bao nhiêu khi bớt trọng số của những tên có nhiều bài. Với FAD-CLAP, phân tích chính vẫn tính lại khoảng cách giữa các phân bố embedding trong từng lượt lấy lại bài. [Thành phần theo tên ghi công](EXT_SCOPE.md#thành-phần-theo-tên-nghệ-sĩ-ghi-công) · [Danh sách 40 đoạn và stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv)

Đối với EXT ở cùng PQ, C1-163 khóa việc tính lại PQ đích và tất cả các nghiệm blend trong từng lượt lấy lại bài hoặc tên nghệ sĩ. Bảng khoanh vùng và bảng H-C1 dùng cùng 160 biến thể đã phân công. [Đại lượng, quần thể và phép nhạy](../v35/C1_163_EXT.md)

## Chi tiết listening P3

P3 giữ ba hiệu ghép với S, blend và baseline mạnh, báo cả tập eligible và screened. C1 lấy trung bình theo người và mô tả độ nhạy theo đoạn trên panel nội bộ. Báo số người thực sự chấm sau freeze. [Kế hoạch nghe nội bộ](MUSHRA_ANALYSIS_PLAN.md)
