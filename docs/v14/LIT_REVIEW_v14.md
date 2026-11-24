# Tổng quan tài liệu v14

## Verified — Đã xác minh

Đã mở toàn văn và đọc có chọn lọc phần ghi cho **32 nguồn** ngoài N1–N10 của v12; **22 nguồn năm2024–2026** theo năm preprint. Không tuyên bố đọc mọi trang/chứng minh. Metadata/receipt có hash; bản toàn văn giữ local-only, không phát hành lại. Số bài không phải số kết quả thực nghiệm của dự án.

### V14-01 — SCORE: Scaling audio generation using Standardized COmposite REwards

Jung, Jaemin; Kim, Jaehun; Shin, Inkyu; Chung, Joon Son; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2509.19831). Chủ đề 6, 7.

§2/4/5: chuẩn hóa nhiều reward để giảm lệch về một predictor. Kết quả text-to-audio không chứng minh phục hồi giữ đúng waveform; M2 chỉ đáng thử khi có đa dạng output thật.

### V14-02 — Aligning Text-to-Music Evaluation with Human Preferences

Huang, Yichen; Novack, Zachary; Saito, Koichi; Shi, Jiatong; Watanabe, Shinji; Mitsufuji, Yuki; Thickstun, John; Donahue, Chris; 2025; ISMIR2025; official program đã mở. [Toàn văn](https://arxiv.org/html/2503.16669). Chủ đề 7, 10.

§3/5/7: kiểm độ nhạy metric bằng suy giảm tổng hợp và đối chiếu MusicPrefs; MAD/MERT có ích trong TTM. Áp dụng cách thiết kế meta-evaluation, chưa thay metric khóa.

### V14-03 — PASE: Leveraging the Phonological Prior of WavLM for Low-Hallucination Generative Speech Enhancement

Rong, Xiaobin; Hu, Qinwen; Yesilbursa, Mansur; Wojcicki, Kamil; Lu, Jing; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2511.13300). Chủ đề 2, 5.

§3/4/5: distillation biểu diễn WavLM và hai luồng giữ nội dung/âm sắc để giảm hallucination. Chỉ là căn cứ cơ chế cho nhạc; prior ngữ âm không chuyển miền trực tiếp.

### V14-04 — ITO-Master: Inference-Time Optimization for Audio Effects Modeling of Music Mastering Processors

Koo, Junghyun; Martínez-Ramírez, Marco A.; Liao, Wei-Hsiang; Fabbro, Giorgio; Mancusi, Michele; Mitsufuji, Yuki; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2506.16889). Chủ đề 3, 7.

§3/5/6: tối ưu embedding tham chiếu lúc inference điều khiển mastering; alignment cao chưa bảo đảm sở thích/chất lượng khi tham chiếu kém. Cần tách restoration và style transfer.

### V14-05 — Understanding Automatic Mixing: A Subtask-Oriented Analysis of Two-Stage Mixing System

Shi, Jinjie; Hua, Wei; Xie, Kunzhu; Li, Make; Liu, Yuchen; Reiss, Joshua; 2026; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2609.02835). Chủ đề 3, 10.

§4/5/6: thí nghiệm nghe phân tách lỗi grouping/loudness; khả năng chuyển mô hình full-mix sang subtask phụ thuộc mô hình, chỉ ba đoạn pop/rock. Mẫu tốt cho câu chuyện phân tích có giới hạn.

### V14-06 — Rethinking Automatic Music Mixing as Sequential Stem Blending

Yeh, Yen-Tung; Chan, Chung-Jui; Yun-Ning; Hung; Yang, Yi-Hsuan; 2026; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2608.05506). Chủ đề 3, 5.

§3/7: ghép stem tuần tự bằng latent flow; chưa bằng SOTA ở tonal balance/style trên full mixing. Không coi thứ tự/gating tự động cải thiện mọi chỉ số.

### V14-07 — Diff2Mix: Controllable Music Mixing via Diffusion Models and Differentiable Audio Effects

Zong, Yisu; Shi, Jinjie; Reiss, Joshua; 2026; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2608.05442). Chủ đề 3, 6.

§2/5/6: diffusion sinh effect embedding rồi giải mã thành tham số DSP; điều khiển reference và hiệu ứng tường minh. Cơ chế giảm sửa waveform ngoài ý muốn là giả thuyết cho hướng mới.

### V14-08 — Miipher-2: A Universal Speech Restoration Model for Million-Hour Scale Data Restoration

Karita, Shigeki; Koizumi, Yuma; Zen, Heiga; Ishikawa, Haruko; Scheibler, Robin; Bacchiani, Michiel; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2505.04457). Chủ đề 2, 6.

§2/3.6/4: frozen USM với adapter và vocoder cho speech đa ngữ; code/checkpoint không phát hành. Có căn cứ cho adapter tiết kiệm, chưa có đường tái lập tức thời cho SonicMaster.

### V14-09 — RESTORE: REal-time Steerable Music resTORation and bandwidth Extension via stem disentanglement

Chen, Meiying; Thompson, Benjamin R.; Heilemann, Michael C.; 2026; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2609.28683). Chủ đề 1, 2, 5.

§2/4: sáu stem tách hiss/click/residual và phần cao tần sinh riêng để người dùng điều khiển. Có trích SonicMaster trong toàn văn; không cùng dataset/protocol nên không so trực tiếp số.

### V14-10 — Diff-MST: Differentiable Mixing Style Transfer

Vanka, Soumya Sai; Steinmetz, Christian; Rolland, Jean-Baptiste; Reiss, Joshua; Fazekas, George; 2024; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2407.08889). Chủ đề 3, 5.

§2/5/6: differentiable mixing console, controller và loss phong cách; ràng buộc DSP tạo điều khiển diễn giải được. Đầu vào multitrack khác stereo restoration, không chuyển kết quả chất lượng.

### V14-11 — Benchmarking Music Generation Models and Metrics via Human Preference Studies

Grötschla, Florian; Solak, Ahmet; Lanzendörfer, Luca A.; Wattenhofer, Roger; 2025; ICASSP2025; ghi trong toàn văn. [Toàn văn](https://arxiv.org/html/2506.19085). Chủ đề 7, 10.

§IV/V/VI: khảo sát sở thích và benchmark metric cho nhạc sinh; encoder CLAP huấn luyện nhạc có ích trong phạm vi đó. Kết luận validity phải gắn corpus/nhiệm vụ và người nghe.

### V14-12 — Rethinking MUSHRA: Addressing Modern Challenges in Text-to-Speech Evaluation

Varadhan, Praveen Srinivasa; Gulati, Amogh; Sankar, Ashwin; Anand, Srija; Gupta, Anirudh; Mukherjee, Anirudh; Marepally, Shiva Kumar; Bhatia, Ankur; Jaju, Saloni; Bhooshan, Suvrat; Khapra, Mitesh M.; 2024; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2411.12719). Chủ đề 8, 10.

§6/7: reference-matching bias và hướng dẫn đánh giá mơ hồ ảnh hưởng MUSHRA TTS; các biến thể được kiểm trên Hindi/Tamil. Giữ hidden reference cho restoration, viết rõ trục đánh giá và kiểm bias riêng.

### V14-13 — Crowdsourcing MUSHRA Tests in the Age of Generative Speech Technologies: A Comparative Analysis of Subjective and Objective Testing Methods

Lechler, Laura; Moradi, Chamran; Balic, Ivana; 2025; Interspeech2025; ISCA archive. [Toàn văn](https://arxiv.org/html/2506.00950). Chủ đề 8, 7.

§4/5: sàng lọc người nghe và thiết kế thủ tục giúp crowdsourced MUSHRA lặp lại; ranking và mức điểm tuyệt đối khác nhau theo nền tảng. Không suy số người tối thiểu chung cho nhạc.

### V14-14 — Looks Too Good To Be True: An Information-Theoretic Analysis of Hallucinations in Generative Restoration Models

Cohen, Regev; Kligvasser, Idan; Rivlin, Ehud; Freedman, Daniel; 2024; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2405.16475). Chủ đề 4, 5.

§6/7 và kết quả: tradeoff uncertainty–perception liên quan hallucination trong inverse problem ảnh; phụ thuộc định nghĩa entropy/divergence. Không phải định lý áp nguyên dạng cho mel-SSIM/PQ.

### V14-15 — Perceptual-Distortion Balanced Image Super-Resolution is a Multi-Objective Optimization Problem

Zhu, Qiwen; Wang, Yanjie; Cai, Shilv; Chen, Liqun; Zhou, Jiahuan; Yan, Luxin; Zhong, Sheng; Zou, Xu; 2024; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2409.03179). Chủ đề 4, 6.

Discussion/Conclusion: tối ưu Bayesian đa mục tiêu thay trọng số loss cho super-resolution. Chỉ chuyển cách xem frontier hữu hạn; không chuyển ngưỡng ảnh sang audio.

### V14-16 — Hallucination in Perceptual Metric-Driven Speech Enhancement Networks

Close, George; Hain, Thomas; Goetze, Stefan; 2024; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2403.11732). Chủ đề 5, 7.

Conclusion và phần thí nghiệm: tối ưu predictor không tham chiếu có thể tạo artifact để tăng điểm, trong khi người nghe/metric intrusive phát hiện. Cần trục fidelity và nghe độc lập với reward.

### V14-17 — Conditional PED-ANOVA: Hyperparameter Importance in Hierarchical & Dynamic Search Spaces

Baba, Kaito; Ozaki, Yoshihiko; Watanabe, Shuhei; 2026; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2601.20800). Chủ đề 9, 10.

Results/Conclusion: biến chỉ hoạt động có điều kiện có thể nhận importance sai do leakage của gating. Hợp trực tiếp cảnh báo các hyperparameter inactive của M3; không đổi importance hồi tố.

### V14-18 — Test-Time Scaling of Diffusion Models via Noise Trajectory Search

Ramesh, Vignav; Mardani, Morteza; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2506.03164). Chủ đề 6.

Results/Conclusion: tìm noise trajectory ở mỗi bước SDE cải thiện reward cho ảnh nhưng tăng compute. SonicMaster đã tất định với recipe hiện tại; muốn thử phải khóa cơ chế tạo đa dạng mới trước.

### V14-19 — MUSHRA-1S: A scalable and sensitive test approach for evaluating top-tier speech processing systems

Lechler, Laura; Balic, Ivana; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2509.19219). Chủ đề 8.

§3/Conclusion: MUSHRA–1S nhạy với miền chất lượng cao hơn ACR trong speech; chọn anchor/reference ảnh hưởng độ nhạy. Sáu hoặc mười lăm phản hồi trong nguồn là kết quả riêng, không phải power guarantee cho ta.

### V14-20 — Target matching based generative model for speech enhancement

Wang, Taihui; Chen, Rilin; Lei, Tong; Li, Andong; Zhao, Jinzheng; Yu, Meng; Yu, Dong; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2509.07521). Chủ đề 2, 5.

Results/Conclusion: target matching và backbone âm thanh giữ đường chuyển có điều kiện, đánh giá chất lượng lẫn SI-SDR. Cần huấn luyện mới; không phải adapter có thể cắm ngay.

### V14-21 — Test-time scaling of diffusions with flow maps

Sabour, Amirmojtaba; Albergo, Michael S.; Domingo-Enrich, Carles; Boffi, Nicholas M.; Fidler, Sanja; Kreis, Karsten; Vanden-Eijnden, Eric; 2025; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2511.22688). Chủ đề 6, 4.

§1/3.1: flow-map lookahead đưa reward cuối đường về quá trình lấy mẫu; demo MNIST/image. Hữu ích phân biệt reward ở endpoint và reward surrogate, chưa chứng minh giữ fidelity audio.

### V14-22 — Agentic Music Post-Production

Koo, Jaywon; Koo, Junghyun; Martinez-Ramirez, Marco A.; Liao, Wei-Hsiang; Doh, Seungheon; Wu, Qiyu; Ordonez, Vicente; Mitsufuji, Yuki; 2026; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2610.29093). Chủ đề 1, 3, 7.

Conclusion/Limitations: agent điều khiển effect plan và critic; chính tác giả nêu một mix tham chiếu không bao quát mọi mix hợp lệ, metric còn giới hạn. Có trích SonicMaster; cập nhật novelty cho steering/mastering.

### V14-23 — PED-ANOVA: Efficiently Quantifying Hyperparameter Importance in Arbitrary Subspaces

Watanabe, Shuhei; Bansal, Archit; Hutter, Frank; 2023; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2304.10255). Chủ đề 9.

Conclusion và thiết kế local HPI: PED-ANOVA đo importance trong vùng tốt; global importance có thể đánh lạc hướng. Importance là phụ thuộc miền tìm kiếm, không quan hệ nhân quả.

### V14-24 — AudioSR: Versatile Audio Super-resolution at Scale

Liu, Haohe; Chen, Ke; Tian, Qiao; Wang, Wenwu; Plumbley, Mark D.; 2023; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2309.07314). Chủ đề 2.

Conclusion: AudioSR phục hồi bandwidth cho nhiều loại audio; nghe thử và tính tổng quát là hai phần đánh giá riêng. Không suy sửa được clipping/dynamics của SonicMaster.

### V14-25 — VoiceFixer: Toward General Speech Restoration with Neural Vocoder

Liu, Haohe; Kong, Qiuqiang; Tian, Qiao; Zhao, Yan; Wang, DeLiang; Huang, Chuanzeng; Wang, Yuxuan; 2021; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2109.13731). Chủ đề 2, 5.

Conclusion/reproducibility: analysis–synthesis với neural vocoder xử lý nhiều suy giảm speech; mở rộng nhạc là công việc tương lai trong nguồn. Không dùng như bằng chứng universal-music.

### V14-26 — Deep Reinforcement Learning that Matters

Henderson, Peter; Islam, Riashat; Bachman, Philip; Pineau, Joelle; Precup, Doina; Meger, David; 2017; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/1709.06560). Chủ đề 9, 10.

Discussion: seed, hyperparameter và implementation làm thay đổi kết luận RL; cần uncertainty/significance và disclosure. Chuyển nguyên tắc minh bạch, không chuyển cỡ mẫu giữa task.

### V14-27 — Deep Reinforcement Learning at the Edge of the Statistical Precipice

Agarwal, Rishabh; Schwarzer, Max; Castro, Pablo Samuel; Courville, Aaron; Bellemare, Marc G.; 2021; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2108.13264). Chủ đề 9, 10.

Discussion: điểm ước lượng và protocol không ổn định làm sai kết luận; cố định seed không giải quyết variability của thuật toán. Phân biệt bootstrap nguồn với inference/training seed.

### V14-28 — Denoising Diffusion Restoration Models

Kawar, Bahjat; Elad, Michael; Ermon, Stefano; Song, Jiaming; 2022; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2201.11793). Chủ đề 4, 5.

Conclusion: diffusion prior giải inverse problem tuyến tính thông qua posterior sampling. Hữu ích cho data consistency khi operator biết; SonicMaster suy giảm hỗn hợp không đáp ứng giả định sẵn.

### V14-29 — Consistency Models

Song, Yang; Dhariwal, Prafulla; Chen, Mark; Sutskever, Ilya; 2023; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2303.01469). Chủ đề 6.

Mô hình/phụ lục consistency distillation: rút quá trình sinh nhiều bước thành ánh xạ nhất quán; cần học/distillation. Không đổi steps khóa để giả làm tốc độ tương đương.

### V14-30 — AudioLDM 2: Learning Holistic Audio Generation with Self-supervised Pretraining

Liu, Haohe; Yuan, Yi; Liu, Xubo; Mei, Xinhao; Kong, Qiuqiang; Tian, Qiao; Wang, Yuping; Wang, Wenwu; Wang, Yuxuan; Plumbley, Mark D.; 2023; arXiv; venue chưa kiểm riêng. [Toàn văn](https://arxiv.org/html/2308.05734). Chủ đề 2, 6.

Conclusion: audio representation thống nhất hỗ trợ generation speech/music/sound và in-context. Generation phổ quát không đồng nghĩa restoration fidelity phổ quát.

### V14-31 — An Efficient Approach for Assessing Hyperparameter Importance

Frank Hutter; Holger Hoos; Kevin Leyton-Brown; 2014; ICML/PMLR32. [Toàn văn](https://proceedings.mlr.press/v32/hutter14.pdf). Chủ đề 9.

Abstract và Conclusion: tích phân biên của random forest lượng hóa hiệu ứng chính/tương tác trong miền hyperparameter. Cần surrogate đủ tốt; không gọi partial dependence gần đúng là exact fANOVA.

### V14-32 — Statistical Comparisons of Classifiers over Multiple Data Sets

Janez Demšar; 2006; JMLR7. [Toàn văn](https://www.jmlr.org/papers/volume7/demsar06a/demsar06a.pdf). Chủ đề 9.

Abstract và §1–3: so sánh paired nhiều dataset, Wilcoxon/Friedman và kiểm đa so sánh. Đơn vị dataset trong bài không phải nhiều seed; ở đây bootstrap theo source và Holm theo family khóa.

## Mười chủ đề và quyết định

| Chủ đề | Nguồn | Áp dụng / không áp dụng |
|---|---|---|
|1 SonicMaster và công trình sau|RESTORE; Agentic Music Post-Production|Áp dụng cập nhật novelty steering/restoration; không khẳng định tìm hết bài trích dẫn.|
|2 All-in-one|Miipher-2; VoiceFixer; AudioSR; RESTORE|Áp dụng thiết kế phân tách nội dung/suy giảm; speech và bandwidth không thay benchmark nhạc hiện tại.|
|3 Mixing/mastering|Diff-MST; ITO-Master; Diff2Mix|Áp dụng phân biệt style preference với khôi phục target duy nhất.|
|4 Perception–distortion|Looks Too Good; MOBOSR; DDRM|Áp dụng báo frontier hai trục; không suy định lý ảnh cho cặp metric của ta.|
|5 Over-processing|PASE; Hallucination metric-driven; RESTORE|Áp dụng copy-input, kiểm vùng tốt và fidelity; mechanism chưa được chứng minh trong dữ liệu ta.|
|6 Frozen model|SCORE; Miipher-2; Consistency Models; Noise Trajectory|Áp dụng làm giả thuyết vòng sau; không phát GPU khi chưa có diversity/memory gate.|
|7 Metric validity|MusicPrefs/MAD; Benchmarking Music; ITO-Master|Áp dụng M4 chính và nghe; không đổi metric khóa sau khi xem số.|
|8 Listening|Crowdsourcing MUSHRA; Rethinking MUSHRA; MUSHRA–1S|Áp dụng screening, hướng dẫn, anchor và sensitivity analysis; không tuyên bố n nghe chung đủ power.|
|9 HPO/statistics|fANOVA; PED-ANOVA; conditional PED; Demšar; Henderson; Agarwal|Áp dụng uncertainty theo đơn vị phù hợp, inactive parameters và multiple comparisons.|
|10 Evaluation/negative evidence|Aligning TTM; Benchmarking Music; Statistical Precipice; Subtask Mixing|Áp dụng câu chuyện có kiểm soát, phạm vi và failure conditions; kết quả âm không tự đủ novelty.|

## Assumed — Chưa xác minh
Semantic Scholar citation API đã trả429 trong phiên trước; giữ nhánh dừng, không retry và không nói đã quét exhaustive forward/backward. Tìm kiếm web và kiểm bibliography toàn văn chỉ là bổ sung có giới hạn. RESTORE và Agentic được kiểm có nhắc SonicMaster; sự nhắc đến không tự chứng minh sao chép hay quan hệ ưu tiên.

Đã loại arXiv2306.14874 vì là ANYmal Parkour, khác đề tài; hai URL khác không tải được được giữ receipt, không tính nguồn. Metadata arXiv2608.05506 tách tên Yun-Ning/Hung bất thường, giữ metadata nguyên bản; tên đầy đủ cần đối chiếu PDF trước bibliography xuất bản. CORE/deadline chưa kiểm không tự điền. Nguồn v12 N1–N10 giữ riêng, không cộng lại vào số mới.
