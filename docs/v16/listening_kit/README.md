# Bộ nghe v16 — đã qua QA kỹ thuật, sẵn cho pilot

Trạng thái hiện hành, 2026-11-09 01:05Z: bản local `listening-kit-v3` có B1-0 thật đã đạt QA audio, trình duyệt và kiểm giao diện. Xem [cách mở bộ nghe](OPERATOR.md) và [receipt bàn giao](delivery-qa.json). Có 24 mục chính, 2 mục tập nghe và 7 mục thăm dò riêng; tổng cộng 217 WAV và 8 cấu hình Việt/Anh. Chưa có phiên người nghe thật hay kết luận chủ quan về B1. Người dùng tự tuyển và tổ chức nghe; agent không liên hệ ai. Bản v15 đã giao giữ nguyên.

Các đoạn “chưa hoàn tất” bên dưới là lịch sử chuẩn bị, được thay thế về trạng thái bàn giao bởi receipt trên. Protocol, roster và giới hạn nghiên cứu vẫn giữ nguyên.

## Phạm vi đã khóa

Giữ 24 nguồn chính và 2 nguồn huấn luyện của v15, thuộc official train, không dùng các nguồn này để huấn luyện/chọn phương pháp trong v16. Thêm một block thăm dò riêng gồm bảy mẫu official test đã nghe có chủ đích: `1283374_deg2`, `792131_deg2`, `1577531_deg1`, `1909745_deg6`, `1640646_deg6`, `1811880_deg5`, `1115233_deg5`. Bảy mẫu này đã được một người nghe nhận xét trước, nên không gộp thành tập nghe xác nhận ngẫu nhiên mới.

Thêm B1-0 theo lựa chọn mặc định đã ghi trước khi có metric trong `PREREG_v16_B1.md`. Không chọn B1-0 hay B1-C dựa vào điểm test. Nếu bổ sung B1-C để nghe thăm dò, phải ghi thành phiên bản/protocol riêng trước khi có điểm người nghe và giữ đủ các điều kiện, không chọn lại mẫu theo kết quả.

Với 26 mục cũ, giữ hidden reference, anchor, X, S, FixedBlend và Loudness_DSP rồi thêm B1-0. Hai control cũ trùng X sau cân loudness vẫn được giữ và giải thích trong tài liệu quản trị. PRE-COMP không tồn tại, nên không thêm điều kiện giả. Tên hệ thống được thay bằng mã mù, mapping lưu ngoài thư mục phục vụ web.

## Audio và khác biệt thiết bị

V của 26 mục cũ được chuẩn bị bằng đúng VAE posterior mode trên CPU float32, cùng checkpoint/input với S của bộ v15. S cũ dùng transformer CPU autocast float16; đây không phải output T4 float32 của run1400. Bảy mẫu run1400 dùng đúng X/V/S GPU đã kiểm hash. Phân tích phải giữ hai block và thông tin thiết bị riêng, không quy khác biệt giữa block cho riêng phương pháp.

Trong bản v16, nguồn X/V/S dùng cho công thức B1 phải được quy về cùng support 1,320,960 frames và cùng clamp→PCM16 trước phép chuyển phổ; không trộn S đã cân loudness với V thô. V float chưa clamp được giữ riêng để audit. B1 được render theo các chốt kỹ thuật đã sửa đổi và kiểm canonical-runtime. Việc chuẩn bị V trước đó không mở chốt và không tạo kết quả phương pháp.

Lấy giây 10–20 cho mọi điều kiện, fade 10 ms, sau đó cân từng điều kiện về -23 LUFS. Nếu bất kỳ điều kiện nào vượt true peak xấp xỉ -1 dBFS (oversampling 4), áp cùng attenuation bổ sung cho mọi điều kiện của mục đó. Không limiter hoặc nén mới. Xuất PCM24 nghe như v15; reference hiện và hidden reference phải cùng bytes. Phép cân loudness chỉ dùng cho nghe, không dùng tính metric của phương pháp; nó không đánh giá khả năng sửa level tuyệt đối.

## Hai câu bổ sung cho mỗi mục

Giữ điểm chất lượng/độ giống reference 0–100 như bộ cũ. Thêm hai câu với mã điều kiện mù, cho phép không áp dụng hoặc không đánh giá được:

1. **Giọng hát có bị gãy, vỡ hoặc xuất hiện âm lạ không?** Chấm mức lỗi từng điều kiện từ 0 (không nhận thấy) đến 100 (rất rõ). Nếu không có giọng hát, chọn “Không có giọng hát”. Không coi thiếu giọng hát là lỗi bằng 0.
2. **Tiếng gõ/trống có rõ nét so với Reference không?** Chấm từng điều kiện từ 0 (rất nhòe) đến 100 (rõ nét như Reference). Nếu không có tiếng gõ/trống, chọn “Không có tiếng gõ/trống”. Không bắt buộc xếp hạng khác nhau khi không nghe ra khác biệt.

Hai câu là kết quả bổ sung, không tự cộng thành chỉ số chất lượng mới và không thay bảy tiêu chí metric đã khóa. Thời lượng và mức mệt của phiên cần pilot thật; không coi QA synthetic là xác minh tính dễ sử dụng.

## Điều kiện để gọi là sẵn sàng

- Đủ manifest X/V/S và B1, hash/nguồn/split rõ; mọi output cùng thời lượng, stereo và sample rate, không NaN.
- Kiểm loudness/true peak sau export, hidden reference bằng reference, không sai mapping mù; không đưa mapping vào web public.
- Chạy cả cấu hình Việt/Anh, nghe phát mọi loại điều kiện, thử xuất/đọc điểm cho cả hai câu mới và lựa chọn không áp dụng.
- QA phân tích synthetic tách dữ liệu người nghe thật; số nguồn/người nghe không bị thay bằng số rating độc lập.
- Có `delivery-qa.json` PASS cho chính phiên bản v16. Bản dựng hiện tại vẫn phải qua QA độc lập trước khi có receipt này; A15 chưa hoàn tất.

Nguồn: báo cáo `OBSERVATIONS_REPRODUCE_SONICMASTER.md` của teammate, mục 8; `docs/v15/listening_kit/README.md`; selection và inference receipts trong `outputs/v15_20261107T234821Z/listening/`; các receipt mới trong `outputs/v16_20261108T162135Z/listening-vae-roundtrip/`.

## Kiểm tra chuẩn bị đã hoàn tất

26 VAE roundtrip CPU và bản xuất clamp→PCM16 đã được kiểm lại, giữ bản float gốc. Giao diện supplementary Việt/Anh đạt25/25kiểm tra trình duyệt và2/2kiểm tra đọc dữ liệu xuất; hai ảnh toàn trang đã xem, không mất chữ hoặc chồng điều khiển. Trả lời không áp dụng được giữ `null`, không đổi thành0. Đây là **synthetic QA**, không có B1 thật và không có phiên người nghe. A15vẫn chưa hoàn tất; không phát hành fixture này để thu điểm. Evidence: `outputs/v16_20261108T162135Z/listening-ui-test-typed-scores-layout/`, `listening-roundtrip-verification-v2/`, `checkpoint-listening-ui/listening-visual-review.json`.

## Tiếp tục theo protocol đã được chấp thuận

Bản dựng giữ nguyên 26 ID/block của v15 và bảy ID thăm dò đã khóa. Công thức B1 dùng cùng prefix và X/V/S clamp→PCM16; Copy/S trong bộ v16 cũng dùng đúng các waveform đó. V15 cũ được giữ nguyên. B1 float trước clamp được giữ riêng; clip nghe lấy từ B1 PCM16 rồi mới cân loudness. HiddenReference/anchor dùng clean gốc trên cùng support. Không có metric, chọn phương pháp, inference mới hoặc dữ liệu người nghe trong bước dựng. Backend v16 kiểm đúng roster/mã mù, hai câu bổ sung và lưu null cho câu không áp dụng; preview từ chối lưu. Bốn kiểm tra HTTP synthetic đã PASS, gồm lưu/đọc, gửi lặp, sai roster và bảo vệ mapping riêng. Các kiểm tra này chưa thay thế QA audio và browser của bản dựng thật.

## Bàn giao đã xác minh

QA audio độc lập kiểm đủ 33 mục/217 WAV stereo 44,1 kHz, 10 giây, PCM24; hash, nguồn và B1 render hợp lệ. Một Copy ở block thăm dò trong bản đầu thấp hơn các điều kiện khác 2,494 LU do ngưỡng lọc R128 thay đổi sau tăng gain. Bản sửa lặp phép đo sau gain và sau xuất PCM24 cho tới khi khớp mục tiêu, giữ nguyên metric audio/B1 thô. Độ lệch LUFS lớn nhất trong bản giao là 0,000000398 LU, dưới ngưỡng QA 0,005; peak đo bằng oversampling 4 không vượt −1 dBFS ngoài dung sai số. Các bản cũ và FAIL ban đầu vẫn được giữ.

Trình duyệt đạt 228 kiểm tra trên 8 cấu hình và đọc được mọi WAV; 8 phiên **synthetic** tạo 1.302 dòng supplementary, không đổi N/A thành 0. Bốn ảnh toàn trang Việt/Anh đã được xem, không chồng/mất điều khiển. Đây là kiểm kỹ thuật trên desktop, chưa xác minh bằng người nghe hoặc trên điện thoại. Pilot nhỏ do người dùng tổ chức sẽ giúp đo thời lượng, mức mệt và hiểu câu hỏi; không có người tham gia nào được liên hệ trong công việc này.

Evidence: `outputs/v16_20261108T162135Z/listening-delivery/`, `listening-real-audio-qa-v2/`, `listening-real-browser-qa-v4/`. Hai control cũ trùng Copy vẫn giữ theo protocol; không coi chúng là phương pháp độc lập mới. Bảy mẫu thăm dò và 24 mục chính phải được báo cáo riêng.
