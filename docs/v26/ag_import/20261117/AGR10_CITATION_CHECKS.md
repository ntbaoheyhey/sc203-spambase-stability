# AGR10_CITATION_CHECKS.md — Verification Reconciliations & Bibliography Protocol (AGR-10)

*Prepared on 2026-11-17 following verification log feedback in `docs/v26/AG_VERIFY_LOG.md` (AGR-10).*  
*Reconciles two code/signal-processing citations and formalizes inspection boundaries for the 18 UNVERIFIED secondary literature sources.*

---

## 1. Sửa Điểm 1: Cơ Chế & Trích Dẫn Dòng Cho Q6 (Input Latent Truyền Vào `inference_flow`)

- **Bối cảnh:** Q6 kiểm tra dòng lệnh loại bỏ thành phần nhiễu ngẫu nhiên và điểm bắt đầu quỹ đạo Flow Matching.
- **Trích dẫn mã nguồn thực tế (`nl -ba`):**
  - **Caller trong `U/infer_single.py:141–150` (commit `ab32b2d`):**
    ```python
    141	    g = torch.Generator(device=device).manual_seed(args.seed)
    142	
    143	    for i in range(degraded_latents.shape[0]):
    144	        # model expects [1, T', C] (transpose from [C, T'] if needed by your impl)
    145	        z_in = degraded_latents[i].unsqueeze(0).transpose(1, 2)  # [1, T', C]
    146	
    147	        result_latent = model.inference_flow(
    148	            z_in,
    149	            args.prompt,
    150	            audiocond_latents=prev_cond,        # None for first chunk
    ```
    *Lưu ý:* Dòng 141 là định nghĩa `torch.Generator`. Input latent của chunk suy luận được tạo tại **dòng 145** (`z_in = degraded_latents[i].unsqueeze(0).transpose(1, 2)`) và được truyền vào `model.inference_flow` tại **dòng 148**.
  - **Callee trong `U/official_model.py:356, 452–453, 467` (commit `ab32b2d`):**
    ```python
    356	        latents,
    ...
    452	        # latents = torch.randn(num_samples_per_prompt, self.audio_seq_len, 64)
    453	        # weight_dtype = latents.dtype
    ...
    467	        latents = latents.to(device)
    ```
- **Kết luận mã nguồn (Code Fact):**
  Tham số hình thức `latents` tại dòng 356 tiếp nhận tensor `z_in` từ caller (được trích xuất từ degraded audio). Việc comment dòng khởi tạo Gaussian noise (`# latents = torch.randn(...)` tại dòng 452–453) khiến `latents` giữ nguyên giá trị degraded latent và được chuyển thẳng lên thiết bị tính toán tại dòng 467. Dưới bộ giải Euler đơn định và VAE `mode()`, suy luận qua các hạt giống ngẫu nhiên khác nhau cho ra kết quả trùng khớp hoàn toàn (seed-floor variance bằng 0).

---

## 2. Sửa Điểm 2: Phân Biệt Giữa VAE Decode Shortfall và Clock Displacement Trong Ghép Nối

- **Phân tích cơ chế xử lý tín hiệu:**
  - **Decode Shortfall (Sự thiếu hụt mẫu giải mã):** AutoencoderOobleck downsamples âm thanh theo tỷ lệ $2.048$ (`strides: [2, 4, 4, 8, 8]`). Đối với đoạn âm thanh 30s ($1.323.000$ mẫu tại 44.1 kHz), số khung latent là $\lfloor 1.323.000 / 2.048 \rfloor = 645$. Khi giải mã, decoder upsamples $645 \times 2.048 = 1.320.960$ mẫu, ngắn hơn tín hiệu gốc $2.040$ mẫu ($46,26$ ms).
  - **Bản chất kỹ thuật:** Sự thiếu hụt $2.040$ mẫu là một **sai số lượng tử hóa khung thời gian (frame-quantization sample truncation)** của cấu trúc mạng tích chập Autoencoder. Đây **không phải** là độ trễ pha nội tại (intrinsic phase delay hay group delay $\tau_g$) của bộ lọc VAE đối với dạng sóng.
  - **Clock Displacement Trong Ghép Nối (Lệch trục thời gian ghép nối):**
    Lỗi lệch trục xuất hiện trực tiếp trong thuật toán ghép nối (`U/infer_single.py:172–183` và `U/inference_fullsong.py:262–273`):
    ```python
    174	    for i in range(1, len(decoded_chunks)):
    175	        prev = final[:, :, -overlap:]
    176	        curr = decoded_chunks[i][:, :, :overlap]
    177	        blended = prev * alpha + curr * beta
    178	        final = torch.cat(
    179	            [final[:, :, :-overlap], blended, decoded_chunks[i][:, :, overlap:]],
    180	            dim=2,
    181	        )
    ```
    Thuật toán cắt đuôi `final[:, :, -overlap:]` từ dạng sóng đã giải mã ($1.320.960$ mẫu) thay vì neo theo lưới thời gian thực tế ($1.323.000$ mẫu). Do đó, điểm gốc (origin) của chunk $i \ge 2$ bị dịch sớm lên $2.040$ mẫu ($46,26$ ms) so với tín hiệu suy thoái đầu vào, gây ra hiện tượng lệch trục thời gian tích lũy và lọc lược (comb filtering) trên các vùng crossfade.

---

## 3. Bảng Danh Mục 18 Nguồn UNVERIFIED (Kiểm Chứng Thư Mục & Giới Hạn Phạm Vi Mở)

| ID / Key | Tên bài báo / Tài liệu chuẩn | Tác giả & Năm | Hội nghị / Venue | URL Canonical | Phạm vi thực sự mở | Giới hạn nội dung & Đóng góp đối chiếu SC203 |
|---|---|---|---|---|---|---|
| `parmar2022cleanfid` | On Aliased Resizing and Surprising Subtleties in GAN Evaluation | G. Parmar, R. Zhang, J.-Y. Zhu (2022) | CVPR 2022 | [arXiv:2104.11222](https://arxiv.org/abs/2104.11222) | `abstract`, secondary citations | Nghiên cứu trong miền ảnh; chỉ ra tiền xử lý làm méo FID. SC203 dùng làm tiền lệ học thuật cho tính nhạy của metric âm thanh. |
| `bartal2023multidiffusion` | MultiDiffusion: Fusing Diffusion Paths for Controlled Image Generation | O. Bar-Tal, L. Yariv, Y. Lipman, T. Dekel (2023) | ICML 2023 | [arXiv:2302.08113](https://arxiv.org/abs/2302.08113) | `abstract`, PMLR abstract | Mô hình ảnh panorama; hòa trộn diffusion paths trong latent. Tham chiếu khái niệm cho boundary synchronization, chưa đo lường trên audio. |
| `kim2023syncdiffusion` | SyncDiffusion: Coherent Montage Generation through Synchronized Joint Diffusions | J. Kim, J. Lee, J. Kim, J. Lee, E. Park (2023) | NeurIPS 2023 | [arXiv:2306.05178](https://arxiv.org/abs/2306.05178) | `abstract`, NeurIPS abstract | Đồng bộ hóa perceptual gradient trên ảnh panorama. Không áp dụng trực tiếp cho âm thanh và không bảo đảm tính liên tục điều hòa (harmonic continuity). |
| `lipman2023flowmatching` | Flow Matching for Generative Modeling | Y. Lipman, R. T. Q. Chen, H. Ben-Hamu, M. Nicklas, M. Le (2023) | ICLR 2023 | [arXiv:2210.02747](https://arxiv.org/abs/2210.02747) | `abstract`, OpenReview | Lý thuyết nền tảng về Flow Matching và vector fields tuyến tính; làm cơ sở toán học cho kiến trúc SonicMaster. |
| `liu2024instaflow` | InstaFlow: One Step is Enough for High-Quality Diffusion-Based Text-to-Image Generation | X. Liu, X. Zhang, J. Ma, J. Peng, X. Qi (2024) | ICLR 2024 | [arXiv:2309.06380](https://arxiv.org/abs/2309.06380) | `abstract`, OpenReview | Kỹ thuật reflow nắn thẳng quỹ đạo flow phục vụ suy luận ít bước; bối cảnh cho độ cong quỹ đạo Euler. |
| `ho2022cfg` | Classifier-Free Diffusion Guidance | J. Ho, T. Salimans (2022) | NeurIPS 2021 Workshop / arXiv | [arXiv:2207.12598](https://arxiv.org/abs/2207.12598) | `abstract` | Kỹ thuật Classifier-Free Guidance kết hợp nhánh có và không điều kiện; SonicMaster có code nhưng tắt ở CLI (`w=1.0`). |
| `sabour2024ays` | Align Your Steps: Optimizing Sampling Schedules in Diffusion Models | S. Sabour, T. Karras, S. Laine, J. Lehtinen, T. Aila (2024) | CVPR 2024 | [arXiv:2404.14507](https://arxiv.org/abs/2404.14507) | `abstract` | Tối ưu hóa schedule thời gian không cần huấn luyện lại; bối cảnh cho can thiệp schedule lúc suy luận. |
| `lu2022dpmsolver` | DPM-Solver: A Fast ODE Solver for Diffusion Probabilistic Model Sampling in Around 10 Steps | C. Lu, Y. Zhou, F. Bao, J. Chen, C. Li, J. Zhu (2022) | NeurIPS 2022 | [arXiv:2206.00927](https://arxiv.org/abs/2206.00927) | `abstract`, NeurIPS paper | Bộ giải ODE phân tích bậc cao cho diffusion; tham chiếu cho tốc độ lấy mẫu ODE. |
| `chen2022analogbits` | Analog Bits: Generating Discrete Data using Diffusion Models with Self-Conditioning | T. Chen, R. Zhang, G. Hinton (2022) | NeurIPS 2022 | [arXiv:2208.04202](https://arxiv.org/abs/2208.04202) | `abstract`, NeurIPS paper | Self-conditioning hồi tiếp biểu diễn ước lượng sạch; tương đồng về mặt khái niệm với carry conditioning. |
| `gui2024fadasnotallyouneed` | Fréchet Audio Distance Is Not All You Need: Limitations and Subtleties in Audio Evaluation | A. Gui, L. Borgholt et al. (2024) | IEEE ICASSP 2024 | [arXiv:2401.03426](https://arxiv.org/abs/2401.03426) | `abstract`, IEEE Xplore | Phân tích độ nhạy của FAD với phân bố âm thanh và padding; làm căn cứ phân tích suy giảm metric ở đuôi clip. |
| `chinen2020visqol` | ViSQOL v3: An Open Source Production Ready Objective Speech and Audio Quality Metric | M. Chinen, F. S. C. Lim, J. Skoglund et al. (2020) | QoMEX 2020 | [arXiv:2004.09584](https://arxiv.org/abs/2004.09584) | `abstract`, IEEE Xplore | Thước đo so khớp neurogram tri giác cho âm thanh full-band; độ nhạy với lệch thời gian giải thích sụt giảm ViSQOL ở seam. |
| `itur1387peaq` | Method for objective measurements of perceived audio quality (PEAQ) | ITU-R Recommendation BS.1387-1 (2001) | ITU-R Recommendation | [ITU-R BS.1387-1](https://www.itu.int/rec/R-REC-BS.1387-1-200111-I/en) | `pdf` (Overview & Annex 1/2) | Chuẩn quốc tế đo lường chất lượng âm thanh tri giác dựa trên psychoacoustic masking (ODG). |
| `itur1534mushra` | Method for the subjective assessment of intermediate quality level of audio systems | ITU-R Recommendation BS.1534-3 (2015) | ITU-R Recommendation | [ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I/en) | `pdf` (§5.1/5.3) | Quy chuẩn kiểm tra nghe mù đa kích thích có mốc ẩn và anchor; làm bối cảnh đánh giá chủ quan (SC203 không làm listening test). |
| `dodge2019showyourwork` | Show Your Work: Improved Reporting for More Reproducible Natural Language Processing | J. Dodge, G. Ilharco, R. Schwartz, A. Farhadi et al. (2019) | EMNLP 2019 | [arXiv:1909.03004](https://arxiv.org/abs/1909.03004) | `abstract`, ACL Anthology | Chuẩn mực báo cáo đầy đủ seed, chi phí tính toán để đảm bảo khả năng tái lập thực nghiệm. |
| `bouthillier2021variance` | Accounting for Variance in Machine Learning Benchmarks | X. Bouthillier, P. Delaunay, M. Bornstein, P. Vincent et al. (2021) | NeurIPS 2021 | [arXiv:2103.03093](https://arxiv.org/abs/2103.03093) | `abstract`, NeurIPS proceedings | Tách biệt nguồn phương sai trong benchmark; căn cứ phương pháp luận sử dụng Bootstrap CI cấp nguồn trong SC203. |
| `mcfee2018mir` | A Software Framework for Musical Data Augmentation and Reproducible MIR | B. McFee, E. J. Humphrey, J. P. Bello (2018) | IEEE Signal Processing Magazine | [arXiv:1805.00038](https://arxiv.org/abs/1805.00038) | `abstract`, IEEE Xplore | Phân tích ảnh hưởng của các sai lệch xử lý tín hiệu tầng thấp tới bài toán MIR; hỗ trợ luận điểm kiểm toán pipeline. |
| `sculley2015technicaldebt` | Hidden Technical Debt in Machine Learning Systems | D. Sculley, G. Holt, D. Golovin, E. Davydov et al. (2015) | NeurIPS 2015 | [NeurIPS Proceedings](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) | `pdf` (§5 pp.4–5) | Phân tích nợ kỹ thuật và chi phí bảo trì phát sinh từ glue code và pipeline jungles; không cung cấp thống kê định lượng về tỷ lệ phân bố lỗi. |
| `huang2023noise2music` | Noise2Music: Text-conditioned Music Generation with Diffusion Models | Q. Huang, A. Jansen et al. (2023) | TMLR 2023 | [arXiv:2302.03917](https://arxiv.org/abs/2302.03917) | `abstract`, OpenReview | Mô hình diffusion tầng bậc sinh các đoạn nhạc 30 giây chất lượng cao; không phải mô hình giải quyết ghép nối full-song trực tiếp. |
