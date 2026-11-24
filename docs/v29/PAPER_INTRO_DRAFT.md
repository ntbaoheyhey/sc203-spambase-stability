# Bản nháp mở đầu — audit pipeline phục hồi âm nhạc

Bản làm việc nội bộ, nối với [phương pháp](PAPER_METHODS_DRAFT.md) và [kết quả](../v28/PAPER_RESULTS_DRAFT.md). Bộ [trích dẫn cốt lõi và phạm vi đọc](PAPER_REFERENCES.md) đi kèm bản BibTeX. Sáu primary scale đã có verdict độc lập; K7a bổ sung gain PQ nhỏ trên proxy, không xác nhận gain ViSQOL hoặc speedup. Không dùng bản này để thay protocol hoặc mở thêm thực nghiệm.

## Vấn đề và câu hỏi nghiên cứu

Trong pipeline SonicMaster được khảo sát, chất lượng đầu ra phụ thuộc cả vào mô hình đã huấn luyện và cách triển khai suy luận. Vòng lặp chia chunk có thể tiếp tục xử lý khi chunk trước đã phủ hết input; encode/decode có thể tạo support khác chiều dài đầu vào; chính sách biên độ, lưới tích phân và cách truyền thông tin giữa các chunk cũng xác định tín hiệu được xuất. Vì những thao tác này nằm ở các tầng khác nhau, một chênh lệch metric đầu ra chưa đủ để quy lỗi cho một tầng hoặc nhận nó là tiến bộ của mô hình. SC203 đặt câu hỏi cụ thể: trong implementation đã ghim, can thiệp nào có bằng chứng ghép cặp về metric và runtime, và bằng chứng đó cho phép kết luận tới đâu?

Nghiên cứu giữ weights cố định và thay từng cơ chế theo các đối chứng đã khóa. Thay đổi hình học clock được phân biệt với chính sách dừng sau khi đã phủ tín hiệu. Độ dài export đầy đủ được phân biệt với chất lượng ở đuôi. Hiệu ứng conditioning bằng carry latent được phân biệt với fusion trên cùng lưới và initialization. Những phân biệt này xác định contrast cần đo; chúng không tự bảo đảm rằng một can thiệp sẽ có lợi. [Đối chứng và miền áp dụng](PAPER_METHODS_DRAFT.md).

## Phần đóng góp có bằng chứng

Kết quả chính là phép cô lập chunk dư cùng so sánh quality/runtime theo nguồn trên cohort TRAIN đã khóa. K1+ cho thấy chính sách dừng trong cấu hình này cải thiện các endpoint đuôi đã chọn và giảm chi phí suy luận. K2 và K5 cho gain metric nhỏ với chi phí/trade-off riêng; K7a đạt WIN qua PQ nhỏ khi bỏ carry trên proxy, với ViSQOL và runtime CI cắt 0. K3 và K7b không đạt quy tắc WIN trên endpoint chính; các kết quả âm được giữ cạnh kết quả dương. [Các verdict và CI](../v28/PAPER_RESULTS_DRAFT.md).

Phần phương pháp báo tường minh đơn vị nguồn, support của metric, lựa chọn pilot, continuation, missingness và phạm vi bootstrap. Đây là cách làm cho bằng chứng có thể kiểm lại, chưa phải một estimator mới hoặc chứng minh coverage sau mọi bước chọn. Các receipt nối package đã commit với source/cohort hashes và kết quả Kaggle; lịch sử này không được gọi là đăng ký trước qua một registry độc lập. [Phương pháp và chronology](PAPER_METHODS_DRAFT.md).

Theo câu hỏi của mentor về vocal, nghiên cứu kiểm điều kiện dùng separator làm công cụ định vị lỗi. Native TRAIN screen không đủ hai model; v29b khóa deviation trước test, giữ native vocal và dựng accompaniment residual cho cả ba model. Full test60 đã verified/committed với SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE: primary đủ48 vocal, cả hai path vượt envelope nhưng paired A−B CI chứa0 ở cả ba separator/raw-aligned. Native FAIL được giữ; residual identity không là accuracy evidence. Chưa quy lỗi VAE/restoration path hoặc giọng robot. [Báo cáo localisation](LOCALISATION_REPORT.md), [ruling](TEST_SUBSET_RULING.md).

## Ranh giới với prior art và kết luận rộng

Upstream SonicMaster PR5 đã nêu shortfall và đề xuất clock geometry trước SC203. Đóng góp dự kiến của SC203 là cô lập chính sách chunk dư và đo tác động ghép cặp trong implementation đã thử; không nhận phát hiện hình học đó là mới. [Đối chiếu revision đã ghim](../v27/UPSTREAM_PRIOR_ART.md).

Paper SonicMaster cũng đã đặt vấn đề latent artifacts và độ nhất quán khi nối đoạn. SC203 không nhận phát hiện vấn đề này là mới hoặc dùng nhận định của tác giả thay bằng chứng attribution; [đối chiếu phạm vi với v5](LEARNING_v29.md).

[A²SB v2, §3.6](https://arxiv.org/html/2501.11311v2) đã dùng các cửa sổ chồng lấn và gộp output trong từng bước sampling. K7b là một adaptation với matched controls trên latent SonicMaster, không là phát minh consensus cho audio. NULL của K7b cũng không phải replication phủ định A²SB: representation và thuật toán khác nhau. [Đối chiếu mã và phạm vi](../v26/learn/K7_PRIOR_ART_UPDATE.md).

Trong MIR, [mir_eval](https://colinraffel.com/publications/ismir2014mir_eval.pdf) đối chiếu các implementation metric; [mir_ref](https://arxiv.org/html/2312.05994v1) làm minh bạch các thành phần đánh giá representation. Đây là các tiền lệ phần mềm có phạm vi riêng, không chứng minh contribution hoặc mức sẵn sàng của SC203. [Kiểm nguồn độc lập](AGR46_C1_REVIEW.md).

Các kết luận hiện tại giới hạn ở metric dự đoán và runtime của setup đã kiểm. H1 đã xác nhận PR5 thắng baseline theo metrics, còn PR5+strict stopping có cùng plan với PR5 ở input30s; H2-G là census geometry riêng. H3 mới đã hoàn tất trên16 nguồn: AudioSR và Resemble đều NULL raw/aligned, Apollo structural alias NULL. Hai ứng viên giảm runtime nhưng không có replicated quality benefit; Resemble còn không đạt whole ViSQOL NI. AudioSR study cũ giữ park. K7 là proxy ghép variants; không có listening hoặc detector robotic đã validate. Framing thích hợp là audit pipeline có controls và kết quả âm, chưa đủ hồ sơ target venue. [Kế hoạch claim/evidence](../v30/PAPER_PLAN_v30.md), [H3](../v30/H3_REPORT.md), [readiness](PAPER_READINESS.md).
