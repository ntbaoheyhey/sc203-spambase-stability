# Khi giữ nguyên đầu vào đạt điểm tốt hơn
## Kiểm toán đánh giá phục hồi nhạc trên validation tái sử dụng

**BẢN THẢO NỘI BỘ V2 - CHƯA CÓ KIỂM ĐỊNH ĐỘC LẬP HOẶC KẾT QUẢ NGHE**

### Tóm tắt

Chúng tôi kiểm tra cách các thước đo phản ánh việc thay đổi một bản nhạc suy giảm so với giữ nguyên đầu vào. Trên cùng 64 nguồn validation đã được sử dụng trong các vòng thăm dò trước, Copy đạt trung bình tốt hơn SonicMaster và Apollo ở các thước đo tham chiếu được khảo sát; PQ, điểm chất lượng do mô hình dự đoán, cho thứ tự khác. Với Apollo, Copy đạt mel-SSIM cao hơn trên 64 nguồn, còn PQ của Apollo cao hơn Copy về trung bình. Cả Apollo và chuẩn hóa loudness đều không đạt tiêu chí cải thiện Pareto đã khóa.

Một phiên bản FAD-CLAP tính trên CPU được kiểm bằng implementation độc lập cùng checkpoint: sai khác embedding tối đa 8.344e-06, sai khác FAD tối đa 2.618e-06, dưới ngưỡng đã đăng ký. Thứ hạng các hệ thống cũ giữ nguyên; kết quả kiểm thất bại của phiên bản T4 vẫn được lưu. Đây là kiểm tra độ vững số học, chưa phải xác nhận tính hợp lệ theo cảm nhận. Bản thảo chưa có dữ liệu người nghe và chưa hoàn tất tái lập trên cohort khóa.

### Câu hỏi và đóng góp giới hạn

Trong phục hồi hoặc mastering nhạc, giống một target cụ thể, thực hiện ý định chỉnh sửa và được người nghe ưa thích là các mục tiêu có liên hệ nhưng khác nhau. Một mô hình có thể thay đổi phổ hoặc độ lớn âm thanh đúng ý định trong khi giảm độ giống target. Ngược lại, giữ đầu vào có thể đạt điểm cao khi suy giảm ban đầu nhẹ. Điểm số tự nó không phân biệt được hai cách giải thích này.

Bản thảo trình bày một kiểm toán trường hợp gồm baseline identity, baseline gain, một mô hình neural chuyển miền và kiểm tra implementation của metric. Chúng tôi không nhận baseline identity là đóng góp mới. Cadenza đã có điều kiện “do nothing” trong một tác vụ và quần thể người nghe khác [R3]. Giá trị dự kiến ở đây là bằng chứng có truy vết, công bố cả kết quả âm và ranh giới giữa các loại kết luận.

### Verified và Assumed

**Verified:** các bảng trong bản thảo được sinh từ các CSV/receipt bất biến và có danh mục hash; không chạy lại inference hoặc lựa chọn mô hình để viết bài. **Assumed/chưa xác minh:** nguyên nhân vật lý của bất đồng metric, khả năng khái quát ra nguồn mới và sở thích người nghe. Các phần này được giữ ở trạng thái câu hỏi nghiên cứu.

<!-- PAGEBREAK -->
## Thiết kế, dữ liệu và đơn vị phân tích

### Mẫu hiện có và phạm vi tái lập

Tập phân tích hiện tại là cùng 64 nguồn validation tái sử dụng, không phải một tập test mới. Các vòng chọn cấu hình, blend và M3 trước đó đã xem dữ liệu này. Bootstrap theo nguồn mô tả sự biến thiên trong mẫu, không loại bỏ thiên lệch lựa chọn hoặc sự phụ thuộc chưa biết giữa các đoạn cùng bài. Chúng tôi không tăng cỡ mẫu bằng số seed, số cấu hình hoặc số crop.

Cohort R2 đã khóa có 474 nguồn, được tách 247 train, 82 validation, 83 test và 62 nguồn cách ly do đã tiêu thụ. Phạm vi dự kiến là “partial reproduction on the locked 474-source cohort”. Kaggle R2 vẫn unavailable: s1 đã được phép và đã tạo private dataset nhưng chưa kiểm được hash từ xa; s2 bị từ chối truy cập khi xác minh. R2-alt trên Mac đã được phép, đạt kiểm tương đương 8/8 và đang suy luận tuần tự hai shard, với nhãn DEVICE DEVIATION. Snapshot này chưa có metric toàn cohort hoặc P1-full hoàn tất. Baseline Copy/SonicMaster cố định được phép chấm trên 474 trước freeze; test83 vẫn không được dùng chọn/tune hoặc chấm phương pháp mới trước FROZEN_SELECTION.

### Hệ thống và thiết bị

Copy trả nguyên waveform suy giảm. SonicMaster dùng output và cấu hình đã khóa từ vòng trước. Apollo là mô hình phục hồi nhạc nén codec [R1], dùng checkpoint và cấu hình công bố, không tune trên validation; việc áp dụng sang EQ/dynamics là chuyển miền. Apollo được suy luận trên T4 và chấm metric trên CPU. Mẫu Apollo CPU ban đầu được giữ làm chẩn đoán thời gian, không trộn vào hàng kết quả T4. Baseline Loudness_DSP chỉ áp dụng gain toàn clip theo BS.1770, mục tiêu -14 LUFS và giới hạn peak -1 dBFS, không dùng target để đặt gain.

### Metric và suy luận thống kê

mel-SSIM và SI-SDR có chiều tốt lên; MR-STFT và LSD có chiều tốt xuống. PQ là nhánh chất lượng cảm nhận dự đoán của Audiobox Aesthetics, không phải điểm người nghe. FAD-CLAP so phân phối embedding cấp tập, không được diễn giải như metric từng clip. Các metric cũ được kế thừa có kiểm hash; FAD-CLAP v2 và điểm của các baseline mới được tính theo protocol CPU riêng đã khóa.

Các khoảng tin cậy dùng 10000 lần paired source bootstrap. Tiêu chí Pareto yêu cầu mức cải thiện thực tiễn, khoảng tin cậy có hướng và kiểm định đã hiệu chỉnh trên cả tham chiếu lẫn PQ, đồng thời không suy giảm quá ngưỡng ở trục khác và phải so với cả Copy/SonicMaster. Frontier theo trung bình không đồng nghĩa đạt tiêu chí này. Các kiểm Wilcoxon/Holm hiện tại chỉ mô tả vì dùng validation; chưa có kiểm định xác nhận ngoài mẫu. Không đổi ngưỡng hoặc metric sau khi xem số.

**Nguồn protocol:** PREREG_v11, PREREG_v12 và PREREG_v15; thứ tự commit và hash nằm trong danh mục bằng chứng đi kèm. Không dùng bảng này để chọn lại hệ thống.

<!-- PAGEBREAK -->
## Kết quả mô tả: baseline và chuyển miền

### Trung bình trên cùng tập nguồn

| Hệ thống | mel-SSIM ↑ | MR-STFT ↓ | LSD ↓ | SI-SDR ↑ | PQ ↑ | FAD v2 ↓ |
| --- | --- | --- | --- | --- | --- | --- |
| Copy | 0.9242 | 0.6759 | 8.7155 | 7.4354 | 7.6885 | 0.0970 |
| SonicMaster | 0.6314 | 0.8861 | 14.5544 | 2.3346 | 7.7808 | 0.3624 |
| DSP | 0.9242 | 0.8162 | 9.4089 | 7.4354 | 7.6633 | 0.1217 |
| Apollo (T4) | 0.8615 | 1.2277 | 21.7160 | 5.0969 | 7.7316 | 0.4665 |

**Bảng 1.** Các cột có đơn vị và thang khác nhau, không cộng hoặc xếp hạng bằng một tổng điểm. FAD được tính cấp tập; các cột còn lại là trung bình theo nguồn. Dấu ↑/↓ ghi chiều tốt hơn. Đây là mô tả trong mẫu, không phải kết luận hiệu quả ngoài mẫu.

### Copy so với mô hình neural thứ hai

| Metric | Copy thắng | Chênh thuận Copy | CI 95% |
| --- | --- | --- | --- |
| mel-SSIM ↑ | 64/64 | +0.0627 | [+0.0563, +0.0689] |
| MR-STFT ↓ | 64/64 | +0.5518 | [+0.4975, +0.6039] |
| LSD ↓ | 63/64 | +13.0005 | [+11.5542, +14.3905] |
| SI-SDR ↑ | 60/64 | +2.3385 | [+0.9702, +4.6612] |
| PQ ↑ | 11/64 | -0.0431 | [-0.0569, -0.0311] |

**Bảng 2.** Chênh có hướng thuận Copy; số dương là Copy có điểm tốt hơn. CI là khoảng bootstrap nguồn 95%. “Copy thắng” chỉ đếm dấu chênh từng nguồn, không có nghĩa mỗi nguồn đạt ngưỡng thực tiễn. PQ âm cho thấy hướng ngược lại với các metric tham chiếu.

Apollo và Loudness_DSP đều không đạt gate cải thiện đã khóa. Không thể quy kết Apollo kém trong tác vụ gốc vì thí nghiệm hiện tại dùng loại suy giảm khác. Kết quả cho thấy thêm một neural model không làm biến mất sự khác biệt giữa các trục đánh giá trong mẫu này; nó chưa chứng minh mọi mô hình phục hồi đều thua identity.

Với DSP, mel-SSIM và SI-SDR gần bất biến theo gain; chênh rất nhỏ và số lần thắng theo dấu floating point không có ý nghĩa thực tiễn. Sau cân loudness trong bộ nghe, DSP còn gần trùng Copy. Baseline này giúp kiểm tra sự nhạy của phép đo với gain, không đại diện cho một thuật toán sửa phổ hoặc tái tạo nội dung.

**Bằng chứng:** statistics-second-t4-complete/summary.csv, noop.csv và result.json. CI và so sánh đủ mọi baseline được giữ trong comparisons.csv; bản thảo không chọn mô hình dựa trên các bảng mới.

<!-- PAGEBREAK -->
## Kiểm toán FAD-CLAP và giới hạn của thước đo

| Hệ thống | CPU v2 ↓ | CI 95% | T4 v1 (FAIL) |
| --- | --- | --- | --- |
| Copy | 0.097017 | [0.085481, 0.146392] | 0.097028 |
| alpha_0.25 | 0.202368 | [0.185729, 0.260134] | 0.202362 |
| alpha_0.5 | 0.258185 | [0.244651, 0.315721] | 0.258230 |
| alpha_0.75 | 0.320374 | [0.309327, 0.376692] | 0.320476 |
| SonicMaster | 0.362357 | [0.351358, 0.419099] | 0.362304 |
| alpha_1.25 | 0.359467 | [0.348848, 0.418202] | 0.359496 |
| M3_selected_OOF | 0.132419 | [0.119875, 0.191530] | 0.132423 |

**Bảng 3.** Phiên bản CPU dùng cùng checkpoint và nguồn, với tiền xử lý, thứ tự batch và precision khóa trước. Cột T4 là phiên bản lịch sử có P13 FAIL; không sửa hoặc thay thế bằng số CPU. Thứ hạng các hàng giữ nguyên qua hai phiên bản.

### Implementation độc lập

LAION-CLAP được đối chiếu với Transformers dùng cùng audio checkpoint, mapping tensor strict và frontend riêng. Mẫu kiểm tra gồm 7 nguồn được chọn trước bằng hash. Sai khác tối đa đã nêu trong tóm tắt đạt dung sai prospective 1e-4. Phép tính Fréchet còn được kiểm riêng bằng hai cách số học; việc chạy lại cùng implementation không được tính là kiểm độc lập.

F1 đã tính đủ 48 cấu hình và giữ thứ hạng CPU/T4. Đây không phải các nguồn kiểm định bổ sung; tất cả vẫn dựa trên cùng validation. Không dùng v2 để chọn lại cấu hình F1, blend hoặc M3. Khác biệt floating point giữa thiết bị là giả thuyết phù hợp tài liệu PyTorch [R7], nhưng nguyên nhân cụ thể của sai khác T4 trong dự án chưa được chứng minh.

### Đúng số học chưa đồng nghĩa đúng cảm nhận

FAD phụ thuộc encoder và cỡ mẫu [R2, R4]. Các CI v2 không hiệu chỉnh bias do mẫu nhỏ; một số CI bootstrap không bao quanh ước lượng gốc, nên không xem chúng là bảo đảm coverage cho quần thể. Nghiên cứu Bake-Off cho thấy quan hệ giữa metric và người nghe còn phụ thuộc stem/encoder [R5]; DCASE lại ghi nhận metric có ích trong một tác vụ khác [R6]. Hai hướng bằng chứng này ngăn kết luận cực đoan rằng metric luôn đúng hoặc luôn vô dụng.

PQ cho hướng khác tham chiếu là lý do cần nghe thực, chưa đủ để kết luận metric nào sai. Cần tách các giả thuyết: target có phù hợp ý định chỉnh sửa không, phép đo có nhạy với thay đổi mong muốn không, và người nghe đánh giá thuộc tính nào. Phân tích tương quan với rating phải có thiết kế prospective ở vòng tiếp theo; không thêm mục tiêu sau khi xem điểm nghe.

<!-- PAGEBREAK -->
## Oracle thăm dò và bằng chứng nghe còn thiếu

### Headroom có dùng target

| Oracle | mel-SSIM | MR-STFT | PQ |
| --- | --- | --- | --- |
| K4 | -0.0920 [-0.1236, -0.0633] | +0.0481 [+0.0152, +0.0804] | -0.2029 [-0.2994, -0.1192] |
| K8 | -0.0700 [-0.0980, -0.0447] | +0.0365 [-0.0012, +0.0708] | -0.2214 [-0.3244, -0.1305] |
| K16 | -0.0644 [-0.0923, -0.0395] | +0.0390 [+0.0024, +0.0730] | -0.2400 [-0.3479, -0.1448] |

**Bảng 4.** Headroom có hướng thuận oracle so với hệ thống tốt nhất riêng từng nguồn giữa Copy/SonicMaster; mỗi ô là trung bình [CI 95%]. Đây là các trục cần đọc cùng nhau, không chọn K theo một cột tốt nhất. Bảng đầy đủ mọi metric và hai định nghĩa baseline ở statistics-band/summary.csv.

Oracle tối thiểu hóa STFT-MSE theo band/frame trên lưới alpha đã khóa, rồi làm trơn và tổng hợp waveform. Nó dùng target và không phải predictor triển khai được. Headroom MR-STFT đi kèm giảm mel-SSIM/PQ, nên không thể chuyển thành tuyên bố phương pháp M3 đã cải thiện Pareto. Oracle scalar tối ưu riêng từng metric cũng không phải một waveform chung tối ưu mọi mục tiêu. Không thay P1-full bằng thăm dò này.

### Bộ nghe nội bộ đã chuẩn bị

Bộ nghe có 24 nguồn chính mới và 2 nguồn luyện tập, 6 điều kiện, tổng 156 WAV. Nguồn được chọn theo metadata và hash từ train chính thức, ngoài các tập đã dùng; không chọn bằng chất lượng output. Điều kiện gồm reference ẩn, anchor, Copy, SonicMaster, FixedBlend và DSP. FixedBlend khóa ở alpha bằng không nên trùng Copy; DSP gần trùng sau cân loudness. Hai điều kiện này phải được trình bày như control, không phóng đại thành số phương pháp khác biệt. Không có M3 hoặc Apollo trong bộ nghe hiện tại.

Từng điều kiện được cân về -23 LUFS, sau đó áp dụng cùng attenuation bổ sung trong clip nếu cần giới hạn true peak. Chỉ dùng đoạn cố định theo protocol. Việc cân loudness làm câu hỏi nghe khác câu hỏi của metric trên waveform gốc; chưa thể gắn trực tiếp điểm nghe tương lai với các giá trị trong Bảng 1.

### Chưa có kết quả người nghe

QA audio, cấu hình, trình duyệt và phân tích synthetic đã hoàn tất. Số người nghe thực là 0; N nghiên cứu chính chưa khóa. Pilot nội bộ 3–5 người dùng để kiểm quy trình và ước lượng phương sai trước tính power. Bộ nghe sẵn để tổ chức sớm nhất khi nhóm có người phụ trách và đồng ý tham gia; chưa có lịch hoặc người tổ chức được xác nhận. Không dùng dữ liệu giả làm kết quả nghe, không tự tuyển người. Nguồn train mới với dự án chưa đồng nghĩa mô hình chưa thấy chúng lúc huấn luyện.

<!-- PAGEBREAK -->
## Giới hạn, trạng thái tuyên bố và tài liệu tham khảo

### Những gì có thể và chưa thể viết

| Tuyên bố | Trạng thái hiện tại |
|---|---|
| Copy đạt trung bình tốt hơn trên các metric tham chiếu trong mẫu hiện có | Verified, mô tả validation tái sử dụng |
| Hai implementation CPU cùng checkpoint nhất quán trong dung sai đã khóa | Verified trong mẫu kiểm; không xóa P13 FAIL lịch sử |
| Người nghe thích Copy hơn các mô hình phục hồi | Chưa có dữ liệu; không được kết luận |
| M3 là phương pháp cải thiện Pareto đã xác nhận | Chưa được hỗ trợ; chờ R2, P1-full và test sau freeze |
| Tái lập bài gốc trên cohort khóa đã hoàn tất | Chưa hoàn tất; thiếu output cả cohort |

Các giới hạn chính là selection bias, cỡ mẫu nhỏ cho metric phân phối, chuyển miền của Apollo, target duy nhất chưa bao quát mọi ý định mastering, metric học được chưa có phán đoán người nghe tại dự án, và khả năng chồng lặp dữ liệu huấn luyện chưa loại trừ. Bộ nghe hiện tại không kiểm Apollo. Chưa có test độc lập, nghiên cứu nghe chính hoặc bằng chứng để nộp một bài xác nhận hiệu quả.

### Khả năng tái lập và bước tiếp theo

Manuscript, bảng số và manifest được sinh trực tiếp từ snapshot có hash; phép sinh không truy cập test hoặc gửi job. Registry giữ lịch sử append-only. Gói thứ Hai cũ được bảo toàn. Bản thảo có thể dùng để phản biện nội bộ ngay, nhưng kết luận chỉ mở rộng khi có dữ liệu được protocol cho phép. R2-alt cần đủ đầu ra và kiểm tra theo protocol; pilot cần người thật; cỡ mẫu nghe và phân tích liên hệ metric–rating phải khóa trước main. Không có FROZEN_SELECTION giả để vượt bước còn thiếu.

### Tài liệu tham khảo đã mở

[R1] Apollo: Band-sequence Modeling for High-Quality Audio Restoration (2024). https://arxiv.org/html/2409.08514

[R2] An Empirical Analysis of Task-Induced Encoder Bias in Fréchet Audio Distance (2026). https://arxiv.org/html/2602.23958

[R3] The First Cadenza Challenge: Perceptual Evaluation of Machine Learning Systems to Improve Audio Quality of Popular Music for Those with Hearing Loss (2026). https://pmc.ncbi.nlm.nih.gov/articles/PMC12858752/

[R4] Adapting Fréchet Audio Distance for Generative Music Evaluation. https://arxiv.org/html/2311.01616v2

[R5] Musical Source Separation Bake-Off: Comparing Objective Metrics with Human Perception (2025). https://arxiv.org/html/2507.06917

[R6] Challenge on Sound Scene Synthesis: Evaluating Text-to-Audio Generation (2024). https://arxiv.org/html/2410.17589

[R7] PyTorch 2.8 documentation: Numerical accuracy. https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html

Danh mục toàn văn, hash và phần đã đọc được lưu trong literature/reviewed.json và các receipt fulltext. Không nhận đã đọc mọi trang hoặc tái lập các công trình được dẫn. Bản thảo này là tài liệu làm việc; không thay báo cáo nghiệm thu cuối phiên.
