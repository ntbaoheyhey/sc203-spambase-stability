# Tổng quan tài liệu v15

## Verified — đã xác minh

Đã mở toàn văn và đọc có chọn lọc 21 nguồn mới so với các danh mục v12/v14; cả 21 nguồn thuộc 2024–2026. Kiểm ID với danh mục v11 để tránh đếm lại. Không tuyên bố đọc mọi trang hoặc tái lập các bài. Bản toàn văn giữ local-only; receipt URL, hash và phần đã đọc ở literature/reviewed.json. KAD, FAD adaptation, MSRBench, challenge summary và tài liệu PyTorch là nguồn nền, không cộng vào số mới.

### V15-01 — An Empirical Analysis of Task-Induced Encoder Biasin Fréchet Audio Distance (2026)

[Toàn văn](https://arxiv.org/html/2602.23958). Đã đọc: Abstract, §4.5 và Conclusion.

FAD giữ các bất biến do nhiệm vụ huấn luyện encoder; các trục fidelity, nội dung và cấu trúc có điểm mù khác nhau. Áp dụng báo rõ encoder và phạm vi; không ghép trọng số sau khi nhìn kết quả.

### V15-02 — SAM Audio Judge: A Unified Multimodal Framework for Perceptual Evaluation of Audio Separation (2026)

[Toàn văn](https://arxiv.org/html/2601.19702). Đã đọc: Abstract và §V Conclusions.

SAJ học đánh giá separation theo prompt và phán đoán người nghe. Đây là hướng meta-evaluation có giám sát; chưa chứng minh tính hợp lệ cho stereo mastering hoặc thay PQ trong khóa hiện tại.

### V15-03 — Musical Source Separation Bake-Off: Comparing Objective Metrics with Human Perception (2025)

[Toàn văn](https://arxiv.org/html/2507.06917). Đã đọc: Abstract, §4.4 và Conclusion.

Bake-Off đối chiếu metric với nghe trên MUSDB18. Độ tương quan của FAD phụ thuộc stem và encoder, riêng vocal không có tương quan dương trong các embedding khảo sát. Cần tách kết quả theo domain, không đồng nhất điểm fidelity với sở thích.

### V15-04 — Apollo: Band-sequence Modeling for High-Quality Audio Restoration (2024)

[Toàn văn](https://arxiv.org/html/2409.08514). Đã đọc: Abstract, §III-C, §IV và §V.

Apollo dùng band split, giao tiếp giữa dải và tái dựng cho nhạc nén codec. Có benchmark CPU, nhưng đoạn ngắn trong bài không chứng minh tốc độ full-file trên Mac; tác vụ EQ/dynamics của ta là chuyển miền. Chọn bằng license/checkpoint trước metric, không tune.

### V15-05 — End-to-End Historical Music Restoration in Latent Space (2026)

[Toàn văn](https://arxiv.org/html/2610.00607). Đã đọc: Abstract, §2.3, §3.2, §4 và Conclusion.

SAMECFM dùng latent flow và suy giảm lịch sử tổng hợp, giới hạn nhạc cổ điển không vocal. Bài báo tách chất lượng với bảo toàn đầu vào; điều này ủng hộ hai trục đánh giá, không chứng minh frontier của riêng metric ta.

### V15-06 — Inference-time Scaling for Diffusion-based Audio Super-resolution (2025)

[Toàn văn](https://arxiv.org/html/2508.02391). Đã đọc: Abstract, §4.3 (Verifier Hacking) và Conclusion.

Tìm kiếm lúc inference có thể tăng điểm verifier nhưng làm xấu thuộc tính khác; có baseline đầu vào độ phân giải thấp. M3/M2 cần kiểm fidelity và cảm nhận riêng. Không tăng budget hoặc đổi verifier trong vòng đã khóa.

### V15-07 — Challenge on Sound Scene Synthesis: Evaluating Text-to-Audio Generation (2024)

[Toàn văn](https://arxiv.org/html/2410.17589). Đã đọc: Abstract và §6 Conclusion.

DCASE sound-scene synthesis dùng FAD-P cùng phán đoán người nghe và thấy tương quan thuận trong tác vụ đó. Là bằng chứng đối trọng: metric không luôn vô dụng; validity gắn tác vụ, encoder và thuộc tính được hỏi.

### V15-08 — The First Cadenza Challenge: Perceptual Evaluation of Machine Learning Systems to Improve Audio Quality of Popular Music for Those with Hearing Loss - PMC (2026)

[Toàn văn](https://pmc.ncbi.nlm.nih.gov/articles/PMC12858752/). Đã đọc: Abstract và Discussion.

Cadenza đánh giá nhạc cho người nghe suy giảm thính lực; có hệ thống E021 “do nothing”, không có entrant vượt baseline về chất lượng tổng thể. Đây là tiền lệ identity baseline cần dẫn, không phải phát hiện mới của SC203 hay phép ngoại suy sang người nghe bình thường.

### V15-09 — Mistuning perception in music is asymmetric and relies on both beats and inharmonicity | Communications Psychology (2024)

[Toàn văn](https://www.nature.com/articles/s44271-024-00141-1). Đã đọc: Abstract và Discussion.

Thao tác beats và inharmonicity cho thấy nhiều tín hiệu ảnh hưởng nhận biết sai cao độ, khác nhau giữa người nghe. Áp dụng cảnh báo một scalar không bao quát cảm nhận; nghiên cứu không kiểm restoration hoặc mel-SSIM của ta.

### V15-10 — A Revisit of Audio Evaluation Through Human Impressions: Defining and Modeling a Multidimensional Perceptual Task (2025)

[Toàn văn](https://dcase.community/documents/workshop2025/proceedings/DCASE2025Workshop_Nishijima_49.pdf). Đã đọc: Abstract, §6 và §7.

Nishijima, Saito và Minematsu mô hình hóa năm chiều ấn tượng của âm thanh môi trường. Điểm cực trị ít dữ liệu và domain đơn sự kiện là giới hạn; không coi một predictor pleasantness là chất lượng nhạc tổng quát.

### V15-11 — Evaluating the Performance of Objective Audio Quality Metrics in Response to Common Audio Degradations (2025)

[Toàn văn](https://dafx25.dii.univpm.it/wp-content/uploads/2025/09/DAFx25_paper_5.pdf). Đã đọc: Abstract, §3 Discussion và §4 Conclusion.

He, Williams và Fazenda kiểm độ nhạy cùng độ ổn định của PEAQ, PEMO-Q, ViSQOL và HAAQI trước suy giảm. Hai tính chất khác nhau; ít thay đổi có thể là ổn định hoặc không nhạy. Không dùng nghiên cứu này để đổi metric sau kết quả.

### V15-12 — VERSA: A Versatile Evaluation Toolkit for Speech, Audio, and Music (2025)

[Toàn văn](https://aclanthology.org/2025.naacl-demo.19.pdf). Đã đọc: Abstract, §4 Demonstration, §5 và §6.

Shi và cộng sự cung cấp VERSA để thống nhất cấu hình metric trên speech/audio/music. Hữu ích cho tái lập và ghi phiên bản; có nhiều metric không tự tạo validity, và dùng toolkit khác không mặc nhiên là kiểm implementation độc lập.

### V15-13 — The Relation Between Sustained Listening Under Difficult Conditions and Behavioral, Subjective, and Physiological Indicators of Fatigue (2026)

[Toàn văn](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/3315cdc4-d6e9-4a95-8e5c-d59a8c247f22/content). Đã đọc: Abstract, Methods (Statistical Analysis và power).

Strasser, Brand và Rennies nghiên cứu listening effort/fatigue, báo power ban đầu bằng G*Power rồi mô phỏng mixedpower bổ sung sau phản biện. Phân biệt planning trước với sensitivity sau; không chuyển N hoặc effect của speech sang bộ nghe nhạc.

### V15-14 — Probing Low-Level Acoustic Attribute Encoding in CLAP Audio Embeddings (2026)

[Toàn văn](https://arxiv.org/html/2607.03806). Đã đọc: §3.1, §4.2 và Conclusion.

Probe CLAP cho thấy loudness, reverberation và spectral content có mức tuyến tính khác nhau và phụ thuộc domain. SonicMaster được dùng làm dataset với split theo bài. Là căn cứ kiểm gain/no-op, không chứng minh CLAP là thước đo cảm nhận hoàn chỉnh.

### V15-15 — RIME: Enabling Large-Scale Agentic Music Post-Production (2026)

[Toàn văn](https://arxiv.org/html/2607.19605). Đã đọc: Abstract, §2 và §6 Conclusion.

RIME/POEMS tạo instruction-edit data theo operator và chuỗi xử lý có ràng buộc. Tác giả nêu metric chỉ là proxy cho tính hữu ích sáng tạo. Phân biệt thực hiện ý định chỉnh sửa với khôi phục một target duy nhất.

### V15-16 — Single-Step Controllable Music Bandwidth extension with Flow Matching (2026)

[Toàn văn](https://arxiv.org/html/2601.14356). Đã đọc: Abstract, §1 và §4 Conclusion.

Flow matching một bước được điều khiển bằng Dynamic Spectral Contour cho bandwidth extension. Trích SonicMaster ở phần nền; không là tái lập trên cohort ta và không mở rộng thành mô hình sửa mọi suy giảm.

### V15-17 — Multi-Stage Music Source Restoration with BandSplit-RoFormer Separation and HiFi++ GAN (2026)

[Toàn văn](https://arxiv.org/html/2603.04032). Đã đọc: Abstract, phần huấn luyện và §3 Results and Limitations.

CP-JKU ghép BandSplit-RoFormer với HiFi++ generalist rồi expert theo nhạc cụ; SonicMasterDataset dùng cho huấn luyện restorer. Đây là separation cộng restoration và có huấn luyện mới, không là baseline drop-in không tune của WS4.

### V15-18 — ALARM: Audio–Language Alignment for Reasoning Models (2026)

[Toàn văn](https://arxiv.org/html/2603.09556). Đã đọc: Abstract, danh mục dữ liệu, §4.3 và §5.

ALARM ghép audio encoder vào reasoning LLM, sử dụng SonicMaster trong dữ liệu nhạc. Bài trích dẫn dataset, không kiểm chất lượng restoration; tránh đếm citation này như xác nhận hiệu quả mô hình.

### V15-19 — Music Source Restoration with Ensemble Separationand Targeted Reconstruction (2026)

[Toàn văn](https://arxiv.org/html/2603.16926). Đã đọc: Abstract và §1 Introduction.

Ensemble separation rồi BSRNN reconstruction hướng tới stem sạch trong MSR. Bài phân biệt restoration mixture với phục hồi stem. Không dùng số benchmark khác để so trực tiếp SonicMaster trên validation64.

### V15-20 — HAIM: Human-AI Music Datasets for AI Music Production Tracking Benchmark (2026)

[Toàn văn](https://arxiv.org/html/2606.01686). Đã đọc: Abstract và §3.2.

HAIM theo dõi can thiệp AI qua các giai đoạn production; dùng SonicMaster để mastering nhạc người tạo. Là ứng dụng downstream, không là nghe mù xác nhận chất lượng khôi phục.

### V15-21 — Diptych: Scoped, AI-Interpreted Comparison for Reference Listening in Music Production (2026)

[Toàn văn](https://arxiv.org/html/2609.39963). Đã đọc: Abstract và §2.1/citation context.

DipTych cho người dùng chọn phạm vi so sánh và xem bằng chứng âm thanh; tránh nhận xét AI vượt quá chứng cứ. Liên quan cách trình bày dashboard và claim, không phải mô hình phục hồi thứ hai.

## Quyết định cho paper

Story A tập trung audit metric và baseline identity trong đúng tác vụ; không nhận novelty cho việc phát hiện identity baseline nói chung. Báo cả nghiên cứu có tương quan metric–người nghe thuận và nghiên cứu có điểm mù. Kết quả trên validation tái sử dụng chỉ thăm dò. Kết quả nghe thật, mở rộng cohort và chuyển miền giữa mô hình là bằng chứng còn thiếu.

## Assumed — chưa xác minh

Bằng chứng xuất bản cho từng preprint chưa được rà venue độc lập; năm ở đây là năm bản preprint hoặc toàn văn hội nghị/tạp chí đã mở. Citation search là tập tìm được có giới hạn, không bảo đảm bao phủ mọi bài trên Internet. Chưa có kết quả người nghe cho SC203. Nghiên cứu mới chỉ ảnh hưởng kế hoạch vòng sau; giữ nguyên PREREG, metric và lựa chọn v15.
