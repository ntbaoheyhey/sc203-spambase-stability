# Hướng scale-up SC203 v8 — khảo sát độc lập trong lúc chuẩn bị R2

Khảo sát ngày 07/11/2026. Đây là chấm điểm sơ bộ dựa trên F1 đã khóa và nguồn công khai đã mở; chưa có số mới R2. Chỉ quyết định thực thi E sau khi R2 qua kiểm độc lập và áp gate F. Nguồn đầy đủ và receipt tải tại `outputs/v8_20261107T051659Z/sources/r3/`; chỉ đọc tài liệu, không tải model/dataset mới hoặc chạy thêm baseline.

## Đối chiếu tài liệu 2024–2026

| Nguồn đã mở | Kết quả/phạm vi liên quan | Hệ quả cho đề tài |
| --- | --- | --- |
| Gui et al., ICASSP 2024, [Adapting Frechet Audio Distance](https://www.microsoft.com/en-us/research/publication/adapting-frechet-audio-distance-for-generative-music-evaluation/) | FAD phụ thuộc cỡ mẫu, embedding và reference set; đề xuất hiệu chỉnh thiên lệch cỡ mẫu | Không gọi việc phát hiện FAD phụ thuộc embedding là đóng góp mới. Hai recipe CLAP và n khác nhau không được so trực tiếp như cùng phép đo |
| Huang et al., ISMIR 2025, [Aligning Text-to-Music Evaluation with Human Preferences](https://gclef-cmu.org/research/2025huangaligning/) và [bản bài](https://arxiv.org/html/2503.16669v1) | Meta-evaluation và MusicPrefs kiểm metric TTM; MAD tương quan với người tốt hơn FAD trong thí nghiệm của họ | Không nhận novelty cho “metric lệch cảm nhận” nói chung. Phần còn có thể đóng góp phải là phục hồi có reference, no-op, oracle và cấu trúc suy giảm; chưa được chứng minh mới tuyệt đối |
| Tjandra et al., 2025, [Audiobox Aesthetics](https://ai.meta.com/research/publications/meta-audiobox-aesthetics-unified-automatic-quality-assessment-for-speech-music-and-sound/) | Dự đoán không tham chiếu theo bốn trục thẩm mỹ, có đối chiếu MOS | PQ là một trục dự đoán, không thay thế đánh giá bảo toàn nội dung hoặc người nghe. Giữ PQ riêng với metric tham chiếu |
| Jaffe và Burgoyne, 2025, [Musical Source Separation Bake-Off](https://arxiv.org/abs/2507.06917v3) | Quan hệ metric/cảm nhận thay đổi theo stem; embedding không thống nhất cho vocals, drums, bass | Phân tầng theo thuộc tính có lý do khoa học, nhưng bài này về separation; không chuyển kết luận sang restoration nếu chưa đo |
| He, Williams và Fazenda, DAFx 2025, [Objective Audio Quality Metrics and Common Degradations](https://dafx.de/paper-archive/details/zPYxwsZQRNgBM4XY2Azt4A) | Đánh giá năm metric chất lượng trong bối cảnh sản xuất nhạc | Đánh giá metric theo degradation đã có tiền lệ; S1 cần kiểm generative intervention và bảo toàn nội dung để tạo khác biệt |
| Chu et al., ICASSP 2025, [Text2FX](https://interactiveaudiolab.github.io/project/text2fx.html) | CLAP và DSP khả vi điều khiển hiệu ứng bằng văn bản, không retrain, tối ưu theo từng input | Baseline không train có tiền lệ mạnh. R2 chỉ chạy upstream SonicMaster và copy-input theo B; đề xuất so thêm Text2FX là future work, không tự mở thí nghiệm |
| Novack et al., ICML 2024, [DITTO](https://proceedings.mlr.press/v235/novack24a.html) | Tối ưu latent noise ở inference để điều khiển music diffusion | Không gọi “điều khiển không train” là mới. Không chạy latent optimization ngoài E |
| Kim et al., 2025, [AudioLDM với LoRA](https://pure.dongguk.edu/en/publications/enhancing-diffusion-based-music-generation-performance-with-lora/) | LoRA trên attention/projection cho thích nghi thể loại AudioLDM | Chứng minh tiền lệ PEFT cho nhạc, không chứng minh SonicMaster 863M train vừa T4 hoặc có ích cho restoration |
| Novack et al., 2026, [Live Music Diffusion Models](https://arxiv.org/abs/2605.22717v1) | Caching và post-training cho sinh nhạc tương tác trên phần cứng tiêu dùng | Hướng hiệu quả tính toán đang được nghiên cứu; không suy từ khả năng inference laptop ra khả năng train SonicMaster |
| Cho et al., 2026, [Historical Music Restoration in Latent Space](https://arxiv.org/html/2610.00607v1) | Preprint nộp ICASSP 2027; mô phỏng degradation, latent restoration, metric và nghe thử; chưa phải bài được chấp nhận | Đề tài restoration có baseline mới và đánh giá nghe; claim cần so đúng task. Chi phí huấn luyện bốn A100 trong bài không chuyển thành dự toán T4 của ta |

## Bốn ứng viên và rubric D

Thứ tự điểm: mới đã xác minh / bằng chứng F1-R2 / khả thi / tiêu chí TA / rủi ro thấp. Điểm 0–3 theo PREREG_v8. Thiếu kiểm chứng được chấm thấp, không dùng kỳ vọng làm số liệu.

| Mã | Câu hỏi nghiên cứu | Đóng góp có thể kiểm | Thí nghiệm cần thiết | Chi phí và rủi ro | Điểm |
| --- | --- | --- | --- | --- | --- |
| S1 | Metric có phân biệt phục hồi hữu ích với can thiệp làm mất nội dung, trên từng thuộc tính và mức suy giảm hay không? | Protocol kiểm tính hợp lệ cho restoration có no-op, cận trên oracle và nghe thử; registry tái lập đầy đủ | E: toàn cohort R2, blend alpha khóa, tương quan/mâu thuẫn, nhóm metadata, 24 clip ẩn nhãn; nghe thực do nhóm làm sau | Paired analysis CPU; learned blend cần dự toán riêng từ throughput thật. Không train. Rủi ro: novelty hẹp, chưa có người nghe, oracle dùng target | **1/2/3/2/2 = 10** |
| S2 | Chỉ can thiệp khi cần có giữ nội dung tốt hơn baseline can thiệp luôn không? | Gate quyết định phục hồi theo dấu hiệu input, có nhánh no-op | Phần oracle/no-op thuộc E có thể định lượng headroom; learned gate cần split/train/pilot riêng | F1: alpha chung tốt nhất 0; 60/64 nguồn oracle SSIM chọn 0. Headroom hiện nhỏ, chưa có dữ liệu ủng hộ train gate; không có dự toán đầy đủ | **1/1/1/2/1 = 6** |
| S3 | Adapter/LoRA cho mô hình 863M có cải thiện phục hồi mà vẫn giữ nội dung trên ngân sách T4 không? | PEFT riêng task nếu có gain và hiệu quả tài nguyên so baseline mạnh | Cần train/validation/held-out disjoint khóa trước, pilot ≤1 T4-giờ có loss giảm, dự toán toàn bộ; chưa có ba điều kiện | LoRA không loại bỏ activation memory; inference vừa T4 không đủ chứng minh train vừa. Chưa có evidence GPU/loss hoặc estimate đầy đủ | **1/0/0/2/0 = 3** |
| S4 | Các hyperparameter inference ảnh hưởng metric ra sao khi không có gain thực tiễn? | Phân tích âm có uncertainty và giới hạn tương tác, hỗ trợ phần method/audit | Tái dùng 48 điểm/64 validation, importance đã có; không thêm sweep | CPU, dữ liệu đã có. F1 top-1 fANOVA/PED-ANOVA chỉ trùng 1/6; biên độ cao chủ yếu do làm xấu. Dễ bị hiểu nhầm importance thành gain | **1/1/3/1/3 = 9** |

Bằng chứng F1: `outputs/v7b_20261107T042646Z/f1-lock.json` (SHA256 `54a6920d0bc34a29d6e7a9631bfe874046a2ddf382f7a6114cd710c6666fdb9e`), `blends.json`, `importance-consistency.json`, `comparisons.json`. 0/48 điểm đủ điều kiện trên validation không phải kết luận R2/test.

S1 dẫn đầu rubric sơ bộ. Độ mới chỉ 1/3 vì nguồn gần đã có; chưa có systematic review đủ để khẳng định khoảng trống độc quyền. S1 khả thi 3/3 cho phần không train đã được E cho phép; learned-blend chỉ được chạy sau gate H1 riêng. Chưa khởi chạy E; nếu F kích hoạt thì không thực hiện S1, chuyển điều tra bằng dữ liệu đã có. S2/S3 là future work vì thiếu pilot, split và dự toán toàn bộ; không lấy quota 60 giờ làm bằng chứng khả thi.

## Venue và bốn tiêu chí TA

[ICORE2026 chính thức](https://portal.core.edu.au/conf-ranks/?by=all&page=1&sort=arank&source=all) đã mở: ICML, ICLR, ACM Multimedia và NeurIPS ở A*. Đây là mức xếp hạng venue, không phải cam kết chất lượng hoặc khả năng nhận bài của công việc hiện tại. S1 có thể nhắm ACM Multimedia hoặc venue ML nếu có kết quả nhiều model, nhiều dataset và nghe thử đủ mạnh; hiện chưa đạt mức đó. ISMIR/ICASSP phù hợp chuyên môn nhưng xếp hạng của chúng trong phiên tra này **chưa xác minh**, không gán A/A*.

Bốn tiêu chí TA: (1) từng run và tham số trung gian có thể đạt bằng registry/hash, (2) importance có bằng chứng âm và uncertainty, (3) venue A/A* đã xác minh nhưng độ chín paper còn thiếu, (4) baseline mạnh hiện có là SonicMaster; khoảng cách có ích phải được chứng minh trên R2 và nghe thử, không được suy từ metric mâu thuẫn hoặc oracle.
