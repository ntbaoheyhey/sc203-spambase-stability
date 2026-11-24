# G0: DIFFERENTIATE — cần chứng minh khác biệt thực nghiệm

Ngày kiểm: 20/11/2026. C1 tự làm phần A1 do Antigravity không khả dụng. Kết luận **DIFFERENTIATE**, không phải xác nhận “chưa ai làm decoder nhìn input”. D1 tiếp tục trong phạm vi phục hồi nhiều loại lỗi với SonicMaster/Oobleck đóng băng; chỉ có thể nhận đóng góp nếu vượt no-X và blend ở PQ khớp, không sao chép lỗi và có ablation. G0 không thay G1 và chưa có kết quả IAD.

## Tiền lệ gần và phần khác biệt phải giữ

| Bài / phần đã đọc trực tiếp | Trùng ý tưởng nào | Phạm vi D1 cần phân biệt |
|---|---|---|
| [FlashSR §II-B](https://arxiv.org/html/2501.10807v1) | SR Vocoder dùng waveform độ phân giải thấp; encoder 1D đưa đặc trưng vào từng tầng BigVGAN trước AMP. Có đánh giá music. Đây là tiền lệ trực tiếp của giải mã nhìn input. | Adapter gắn vào Oobleck và restorer đóng băng; nhiều loại lỗi không chỉ bandwidth extension; kiểm reintroduction và frontier, không nhận kiến trúc injection nói chung là mới. |
| [DisCoder §III-A](https://arxiv.org/html/2502.12759v1) | Music vocoder, fine-tune DAC decoder, thêm skip từ encoder mel tới đầu decoder. | Input bị lỗi độc lập với latent dự đoán của restorer, budget no-X và hiệu ứng từng loại lỗi. |
| [AudioGAR §3, §4 và Table 3](https://arxiv.org/html/2610.05691v1) | Encoder/generator đóng băng, fine-tune decoder trên latent gần phân phối sinh; có TangoMusic. | Học dùng X tại decoder và sweep mức dùng X, không chỉ sửa mismatch của latent. DFT0 cần budget rõ để tách hai lời giải thích. |
| [VoiceBridge §3](https://arxiv.org/html/2509.25275v1) | Latent bridge cho speech, EP-VAE và tinh chỉnh giai đoạn sau với mục tiêu waveform/perceptual. | Không nhận joint decoder adaptation là mới; giữ backbone/codec gốc cố định, báo trainable adapter và generality hạn chế. |
| [Back to Mel §III-D](https://arxiv.org/html/2611.22628v1) | Degraded phase đưa vào vocoder; quality-guided lựa chọn pha giúp tránh dùng phase reverb không tin cậy. | Prompt-conditioned mức tin cậy của X trong nhạc nhiều lỗi và kiểm frontier trên panel nguồn độc lập; chưa chứng minh tốt hơn cơ chế chọn quality. |
| [StableSR §3.2](https://arxiv.org/html/2305.07015v2) | CFW dùng đặc trưng encoder nhiều mức để hiệu chỉnh decoder và hệ số fidelity/realism. | Nguồn kiến trúc cross-domain phải được trích; chuyển sang audio đơn thuần chưa đủ novelty. |

C1 đã đọc trực tiếp HTML phương pháp/đánh giá của sáu bài trên, cùng SonicMaster, LOUDAR, Historical Music Restoration và DiTSE. Abstract-only ở các thẻ khác chỉ đủ sàng lọc, không đủ kết luận vắng một đường conditioning. Không kiểm chứng lại tuyên bố SOTA của tác giả. Mọi so sánh “D1 cần” dưới đây là suy luận thiết kế, không là kết quả.

## Thẻ bằng chứng 2024–2026

Quy ước: **H** = đọc HTML phương pháp/đánh giá; **A** = đọc abstract trên nguồn tác giả/arXiv/proceedings; **P** = trang chính thức xác minh xuất bản. Có 32 bài trong bảng, trong đó 30 có bản đầu hoặc công bố mới từ 2024; AudioSR và VRDMG có preprint 2023 nhưng xuất bản ICASSP 2024, ghi riêng để không dịch năm. StableSR 2023 và Blau–Michaeli 2018 là nền bổ sung, không tính vào 32.

| ID | Bài, năm, mức đọc, URL | Bằng chứng liên quan | Hệ quả với D1 / giới hạn |
|---|---|---|---|
| 01 | [SonicMaster](https://arxiv.org/html/2508.03448v1), 2025; [ICML 2026](https://proceedings.mlr.press/v306/melechovsky26a.html), H/P | Flow matching phục hồi nhạc theo prompt; 19 loại lỗi, 5 nhóm; có objective và subjective evaluation. | Backbone và taxonomy chính; cần metric riêng loại lỗi. Không dùng tên hội nghị ISMIR cho bài này. |
| 02 | [LOUDAR](https://arxiv.org/html/2608.01972v1), 2026, H | Latent operator cho distortion chưa biết, cập nhật theo input cùng diffusion prior; đánh giá vocal/guitar. | D1 khác ở decoder adapter sau restorer đóng băng; input-aware inference nói chung đã có. |
| 03 | [End-to-End Historical Music Restoration in Latent Space](https://arxiv.org/html/2610.00607v1), 2026, H | Phục hồi nhạc lịch sử bằng latent model với degradation tổng hợp, so objective/listening. | Cần nói rõ synthetic-to-real và trần autoencoder; không suy bất kỳ model latent nào cũng hưởng IAD. |
| 04 | [AudioGAR](https://arxiv.org/html/2610.05691v1), 2026, H | Fine-tune decoder trên latent trung gian của generator đóng băng; có music. | Bắt buộc cite và phân biệt latent mismatch với thông tin bổ sung X. |
| 05 | [VoiceBridge](https://arxiv.org/html/2509.25275v1), 2025, H | EP-VAE và latent bridge cho nhiều degradation speech; tinh chỉnh có liên hệ waveform. | Không claim đầu tiên fine-tune decoder cho restoration; speech không tự là bằng chứng music. |
| 06 | [DisCoder](https://arxiv.org/html/2502.12759v1), 2025, H | DAC-based music vocoder có encoder skip và decoder fine-tuning. | Prior art trực tiếp; không nhận skip/audio decoder adaptation là mới. |
| 07 | [DiTSE](https://arxiv.org/html/2504.09381v2), 2025, H | Latent DiT với conditioning cho fidelity, speaker và content speech. | Cần nhiều thước đo ngoài quality; không đồng nhất speaker identity với vocal fidelity của nhạc. |
| 08 | [Apollo](https://arxiv.org/abs/2409.08514), 2024 / ICASSP 2025, A/P | Band-sequence restoration cho audio/music bị nén; generative training ở sample rate cao. | Baseline mạnh nhưng domain compression khác 19 lỗi; báo applicability và budget. |
| 09 | [FlashSR](https://arxiv.org/html/2501.10807v1), ICASSP 2025, H/P | Distilled latent SR; SR Vocoder nhận mel dự đoán và waveform LR, injection đa tầng. | Phủ định claim rộng “không decoder nào nhìn input cho phục hồi nhạc”. Đối chiếu kiến trúc bắt buộc. |
| 10 | [AudioSR](https://openresearch.surrey.ac.uk/esploro/outputs/conferencePaper/AudioSR-Versatile-Audio-Super-Resolution-at-Scale/991012966502346), ICASSP 2024; preprint 2023, A/P | Diffusion SR cho speech, music, sound effects. | Baseline bandwidth extension; tránh diễn giải gain từ thay low-frequency như toàn frontier. |
| 11 | [Music Source Restoration](https://arxiv.org/abs/2505.21827), 2025, A | Tách nguồn đồng thời đảo degradation của stem/mixture; RawStems, U-Former baseline. | D3 phải cite; stem-restoration đã có, separator pseudo-reference không là stem sạch thật. |
| 12 | [A2SB](https://arxiv.org/abs/2501.11311), 2025, A | Audio-to-audio bridge trên waveform 44,1 kHz, bandwidth extension/inpainting và audio dài. | Ví dụ mạnh không qua vocoder; D1 không tuyên bố mọi bottleneck đều là codec. |
| 13 | [FLowHigh](https://arxiv.org/abs/2501.04926), ICASSP 2025, A | Single-step flow matching SR; đánh giá VCTK, LSD và ViSQOL. | Học cost/quality reporting; VCTK không chứng minh trên nhạc. |
| 14 | [LatentFlowSR](https://arxiv.org/abs/2604.09188), 2026, A | Autoencoder chịu nhiễu và latent CFM, điều kiện latent LR, giải mã HR. | Conditioning input trong latent đã có; cần full method nếu đưa vào comparison architecture cuối. |
| 15 | [Audio Super-Resolution with Latent Bridge Models](https://arxiv.org/abs/2509.17609), NeurIPS 2025, A | Latent-to-latent bridge, frequency-aware conditioning, cascade vượt 48 kHz. | Không claim đầu tiên latent bridge/audio SR; nhiều sample rate không tương đương nhiều loại lỗi. |
| 16 | [SAGA-SR](https://arxiv.org/abs/2509.24924), 2025, A | DiT flow matching với text và spectral roll-off embeddings. | Prompt/acoustic conditioning không mới; cần isolate lợi ích tại decoder. |
| 17 | [FlowMAC](https://arxiv.org/abs/2409.17635), 2024, A | Conditional flow matching decoder cho codec general audio; pipeline đổi compute/quality. | Hệ số tốc độ/quality khác hệ số fidelity/quality; không đánh đồng hai frontier. |
| 18 | [FlowDec](https://arxiv.org/abs/2503.01485), 2025, A | Codec 48 kHz kết hợp non-adversarial training và stochastic flow postfilter. | Decoder/postfilter cải thiện cảm nhận đã có; D1 cần no-X và cheap postfilter. |
| 19 | [Music2Latent](https://arxiv.org/abs/2408.06500), 2024, A | Consistency autoencoder, cross-connections từ encoder lên các mức decoder. | Thêm tiền lệ multi-level conditioning; codec comparison phải tôn trọng architecture/rate. |
| 20 | [Music2Latent2](https://arxiv.org/abs/2501.17578), 2025, A | Summary embeddings, autoregressive consistency decoding hai chunk và refinement. | Tính liên tục dài là vấn đề riêng; lặp clip không chứng minh full-song. |
| 21 | [Stable Audio Open](https://arxiv.org/abs/2407.14358), 2024, A | Text-to-audio mở weights, Creative Commons data, stereo 44,1 kHz. | Nền latent/codec; không phải thí nghiệm phục hồi nhiều lỗi. |
| 22 | [Code Drift](https://arxiv.org/abs/2410.11025), 2024 / ICASSP 2025, A | Re-encoding có thể giảm chất lượng; fine-tune để cải thiện idempotence. | Round-trip loss và decoder adaptation đã được nghiên cứu; D1 kiểm đúng số lần codec. |
| 23 | [BABE-2 / Generative Equalizer](https://arxiv.org/abs/2403.18636), DAFx 2024, A/P | Ước lượng degradation filter cùng diffusion prior cho historical music. | EQ restoration và dựa vào input đã có; D1 khác vị trí adapter và đa loại lỗi. |
| 24 | [Token-Based Audio Inpainting via Discrete Diffusion](https://arxiv.org/abs/2507.08333), 2025 / ICLR 2026, A/P | Discrete diffusion trên tokenizer music, xử lý gap dài, regularization và span transitions. | Phục hồi latent không chỉ continuous VAE; không suy generality từ một restorer. |
| 25 | [Diffusion Models for Audio Restoration](https://arxiv.org/abs/2402.09821), IEEE SPM 2024, A/P | Tổng quan speech/music restoration, prior học được và inverse problems. | Nguồn tổng quan phạm vi, không là evidence độc lập về novelty hay performance. |
| 26 | [Regularized Schrödinger Bridge via Distortion-Perception Perturbation](https://arxiv.org/abs/2511.11686), 2025, A | Điều chỉnh training giữa clean và posterior mean để giảm drift/fidelity loss. | Audio perception–distortion và train/inference mismatch là vấn đề đã có. |
| 27 | [Rethinking Training Targets, Architectures and Data Quality for Universal Speech Enhancement](https://arxiv.org/abs/2603.02641), 2026, A | Hai giai đoạn với mục tiêu distortion tại mức perceptual quality; khảo sát target/data. | So tại quality khớp không tự là đóng góp mới; D1 cần lợi ích và cơ chế riêng. |
| 28 | [SemantiCodec](https://arxiv.org/abs/2405.00233), 2024, A | Encoder semantic/acoustic, diffusion decoder cho general sound. | Phải phân biệt semantic preservation với waveform fidelity; thêm conditioning không tự mới. |
| 29 | [SALAD-VAE](https://arxiv.org/abs/2510.07592), 2025, A | VAE tần số, CLAP distillation và semantic compression. | CLAP có thể là loss và evaluator; phải báo trùng mục tiêu và không chỉ thắng proxy. |
| 30 | [Back to Mel / BaME](https://arxiv.org/html/2611.22628v1), 2026, H | Vocoder dùng degraded phase, chọn quality giữa zero/degraded phase, alignment fidelity/perception. | Prior input có thể hữu ích hoặc chép lỗi tùy degradation; là đối chiếu gần cho gate độ tin cậy. |
| 31 | [VRDMG](https://ai.sony/publications/vrdmg-vocal-restoration-via-diffusion-posterior-sampling-with-multiple-guidance), ICASSP 2024; preprint 2023, A/P | Vocal declipping/BWE dùng DPS với RePaint và pseudoinverse guidance. | Vocal restoration và guidance nhiều nguồn đã có; không gộp thành bằng chứng full-mix. |
| 32 | [DITTO](https://proceedings.mlr.press/v235/novack24a.html), ICML 2024, A/P | Tối ưu initial latent để điều khiển model music đóng băng; inpainting/outpainting/feature matching. | Frozen model adaptation/control đã có; D1 phải phân biệt decoder training với latent optimization. |

## Quyết định đưa vào paper và baseline

Viết: “We study degradation-aware input conditioning inside a frozen music restoration decoder, testing whether it improves the fidelity–quality frontier across heterogeneous corruptions.” Không viết “first input-aware decoder”, “no prior music decoder adaptation”, hay “skip connections are novel”. Giữ “study/propose” khi chưa có kết quả; chỉ đổi sang “improves” sau G1/G3 tương ứng.

Closest-work matrix trong paper phải có FlashSR, DisCoder, AudioGAR, BaME và StableSR. FlashSR là BWE; chạy nguyên checkpoint trên mọi lỗi không tự tạo đối chứng công bằng. C4 đề xuất baseline tương thích và ngân sách trước DEV_FIT, nêu rõ trường hợp không tương thích; không mở lại thí nghiệm lịch sử. C2 giải thích zero-init/w=0, nơi injection và lợi ích prompt/vocal so với điều kiện X không gate. G1 vẫn yêu cầu vượt blend ở PQ khớp; nếu không đạt sau hai vòng thì D2 theo luật, không viện G0 để kéo dài.

Hạn chế rà soát: tìm bằng từ khóa và citation gần, không là systematic review đầy đủ hay bảo đảm mọi preprint đã được lập chỉ mục. Tình trạng venue của bài chưa có trang proceedings được giữ là preprint; không suy acceptance từ ngày đăng. Cần rà lại trước submission và cập nhật nếu xuất hiện prior art mới.

C1 đối chiếu thêm thực nghiệm của FlashSR, DisCoder và BaME khi xác định các đối chứng phân biệt giữa chép chi tiết từ X và phục hồi giọng ở cùng PQ. [Ba phép thử và hệ quả cho thiết kế](../lanes/c1/ag_import/AGQ_C1_007_CONTROLS.md)
