# LIT_MAP_CORRECTED.md — Corrected Literature Map & Evidence Protocol (AGR-09)

*Corrected on 2026-11-17 following verification feedback in `docs/v26/AG_VERIFY_LOG.md`.*  
*Scope: 27 academic sources reviewed across 5 core research axes.*  
*Evidence Levels: `code` (opened local codebase directly), `pdf` (opened paper PDF text), `abstract` (opened canonical paper abstract/summary).*

---

## 1. Executive Summary & Research Positioning

Nghiên cứu SC203 đặt trọng tâm vào việc **kiểm toán đường ống suy luận (inference pipeline audit)** và đánh giá các giải pháp kỹ thuật không cần huấn luyện lại trên mô hình phục hồi âm nhạc SonicMaster (ICML 2026). Tổng quan tài liệu xác định 4 bối cảnh học thuật liên quan:
1. **Bài học từ Clean-FID (Parmar et al., CVPR 2022)**: Các chi tiết cài đặt tiền/hậu xử lý (resizing, padding, framing) có thể làm dịch chuyển thước đo tri giác độc lập với chất lượng sinh cốt lõi. Ở SonicMaster, sự lệch khung $2.040$ mẫu do VAE downsampling ($2.048$) cần được đo lường cẩn trọng để phân tách giữa sai số metric và chất lượng phục hồi thực tế.
2. **Xử lý biên trong mô hình sinh (Boundary Handling & Seams)**: Các phương pháp ghép nối bao gồm: neo biên không pad (Apollo: Li & Luo, ICASSP 2025), chuẩn hóa OLA chia trọng số `sum_weight` (Demucs: Défossez et al., 2021), bù trễ thời gian bằng tương quan chéo (Resemble Enhance, 2023), hoặc nối tiếp chuỗi token rời rạc (MusicGen: Copet et al., 2024). Trong miền ảnh, MultiDiffusion (Bar-Tal et al., 2023) và SyncDiffusion (Kim et al., 2023) đưa ra ý niệm đồng bộ hóa không gian latent cho các cửa sổ chồng lấn.
3. **Hiện tượng lệch pha Train vs Inference (Training-Inference Mismatch)**: Mismatch giữa điều kiện huấn luyện và cấu hình suy luận (ví dụ: điều kiện prompt dropout, pooling điều kiện âm thanh, và cờ guidance scale).
4. **Nợ kỹ thuật trong hệ thống học máy (Technical Debt in ML)**: Sculley et al. (NeurIPS 2015) chỉ ra các anti-pattern phổ biến như "glue code" và "pipeline jungles" làm gia tăng chi phí duy trì hệ thống ML. SC203 khảo sát thực nghiệm xem các lỗi đường ống biên có xuất hiện và ảnh hưởng tới chất lượng âm nhạc phục hồi hay không.

---

## 2. Bảng Tổng hợp 27 Công trình (Canonical Citations & Inspection Scope)

| ID / Short Key | Tác giả, Năm & Venue | Canonical Link | Phạm vi Mở Thực tế | Trạng thái | Đóng góp & Giới hạn liên quan tới SC203 | K-Item |
|---|---|---|---|---|---|---|
| `melechovsky2026sonicmaster` | Melechovsky et al. (ICML 2026) | [arXiv:2508.03448](https://arxiv.org/abs/2508.03448) | `code` (`ab32b2d`), `abstract` | **VERIFIED** | Unified Flow Matching transformer phục hồi âm nhạc; code inference có vòng lặp SkipChunk và decode shortfall $2.040$ mẫu. | K1, K3, K5, K7 |
| `parmar2022cleanfid` | Parmar, Zhang, Zhu (CVPR 2022) | [arXiv:2104.11222](https://arxiv.org/abs/2104.11222) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Thao tác tiền xử lý làm lệch thước đo FID; tương tự tính nhạy của metric âm thanh với lệch pha và padding. | K3, K4 |
| `bartal2023multidiffusion` | Bar-Tal et al. (ICML 2023) | [arXiv:2302.08113](https://arxiv.org/abs/2302.08113) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | MultiDiffusion: hòa trộn các đường diffusion trong latent space cho ảnh panorama; ý niệm đồng bộ latent cho cửa sổ lân cận. | K7 |
| `kim2023syncdiffusion` | Kim et al. (NeurIPS 2023) | [arXiv:2306.05178](https://arxiv.org/abs/2306.05178) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | SyncDiffusion: đồng bộ hóa gradient perceptual trên ảnh panorama; tương đồng về mặt ý tưởng cho ghép cửa sổ, không áp dụng trực tiếp cho âm thanh. | K7 |
| `copet2024musicgen` | Copet et al. (NeurIPS 2023/24) | [arXiv:2306.05284](https://arxiv.org/abs/2306.05284) | `code` (`896ec7c`: `genmodel.py`), `abstract` | **VERIFIED** | Sinh nối tiếp âm nhạc tự hồi quy trên EnCodec tokens; nối token trước khi decode toàn cục, tránh lỗi crossfade waveform. | K6, K7 |
| `evans2024stableaudio` | Evans et al. (2024) | [arXiv:2407.14358](https://arxiv.org/abs/2407.14358) | `code` (`3241adb`: `stable_audio_2_0_vae.json`) | **VERIFIED** | Kiến trúc AutoencoderOobleck downsampling ratio $2.048$ (`strides: [2,4,4,8,8]`); nguồn gốc hụt $2.040$ mẫu cho 30s. | K3, K7 |
| `lipman2023flowmatching` | Lipman et al. (ICLR 2023) | [arXiv:2210.02747](https://arxiv.org/abs/2210.02747) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Lý thuyết Flow Matching: quỹ đạo xác suất thẳng, tích phân continuous ODE phục vụ sinh dữ liệu liên tục. | K5 |
| `liu2024instaflow` | Liu et al. (ICLR 2024) | [arXiv:2309.06380](https://arxiv.org/abs/2309.06380) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Nắn thẳng quỹ đạo flow qua reflow/distillation để suy luận trong ít bước. | K5 |
| `ho2022cfg` | Ho & Salimans (NeurIPS 2022) | [arXiv:2207.12598](https://arxiv.org/abs/2207.12598) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Classifier-Free Guidance: phối hợp nhánh có và không điều kiện; SonicMaster có code CFG nhưng tắt mặc định (`w=1.0`). | K5 |
| `sabour2024ays` | Sabour et al. (CVPR 2024) | [arXiv:2404.14507](https://arxiv.org/abs/2404.14507) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Align Your Steps (AYS): tối ưu hóa schedule bước lấy mẫu không cần huấn luyện lại. | K5 |
| `lu2022dpmsolver` | Lu et al. (NeurIPS 2022) | [arXiv:2206.00927](https://arxiv.org/abs/2206.00927) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | DPM-Solver: bộ giải ODE giải tích bậc cao trong 10-15 bước cho diffusion models. | K5 |
| `chen2022analogbits` | Chen, Zhang, Hinton (NeurIPS 2022) | [arXiv:2208.04202](https://arxiv.org/abs/2208.04202) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Self-Conditioning: phản hồi biểu diễn ước lượng sạch vào bước khuếch tán kế tiếp. | K6 |
| `gui2024fadasnotallyouneed` | Gui et al. (ICASSP 2024) | [arXiv:2401.03426](https://arxiv.org/abs/2401.03426) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | FAD Is Not All You Need: độ nhạy của Fréchet Audio Distance với thời lượng và padding. | K4 |
| `chinen2020visqol` | Chinen et al. (QoMEX 2020) | [arXiv:2004.09584](https://arxiv.org/abs/2004.09584) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | ViSQOL v3: so khớp neurogram thời gian-tần số cho âm thanh full-band; nhạy cảm với lệch thời gian. | K1, K4 |
| `itur1387peaq` | ITU-R Recommendation (2001) | [ITU-R BS.1387-1](https://www.itu.int/rec/R-REC-BS.1387-1-200111-I/en) | `pdf` (Rec text overview) | **UNVERIFIED** (Standard spec) | Chuẩn PEAQ đo lường chất lượng âm thanh tri giác thông qua mô hình che lấp tâm lý học âm thanh. | K1, K4 |
| `itur1534mushra` | ITU-R Recommendation (2015) | [ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I/en) | `pdf` (§5.1/5.3) | **VERIFIED** (PDF spec) | Chuẩn MUSHRA kiểm tra nghe mù đa kích thích có mốc ẩn và anchor chuẩn hóa; làm bối cảnh cho đánh giá nghe chủ quan. | K4 |
| `dodge2019showyourwork` | Dodge et al. (EMNLP 2019) | [arXiv:1909.03004](https://arxiv.org/abs/1909.03004) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Yêu cầu báo cáo phân bố seed, ngân sách tính toán để đảm bảo khả năng tái lập thực nghiệm. | K5 |
| `bouthillier2021variance` | Bouthillier et al. (NeurIPS 2021) | [arXiv:2103.03093](https://arxiv.org/abs/2103.03093) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Phân tách phương sai hạt giống ngẫu nhiên và dùng Bootstrap CI cấp nguồn để đánh giá độ tin cậy. | K1, K5 |
| `mcfee2018mir` | McFee et al. (IEEE SPM 2018) | [arXiv:1805.00038](https://arxiv.org/abs/1805.00038) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Sai số xử lý tín hiệu tầng thấp (framing, padding) ảnh hưởng lan truyền tới kết quả đánh giá MIR. | K3, K4 |
| `sculley2015technicaldebt` | Sculley et al. (NeurIPS 2015) | [NeurIPS Proceedings](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) | `pdf` (§5 pp.4–5) | **VERIFIED** (PDF section) | Mô tả các anti-pattern nợ kỹ thuật ("glue code", "pipeline jungles") trong hệ thống máy học thực tế. | K1, K2, K5 |
| `lee2024apollo` | Li, K. & Luo, Y. (ICASSP 2025) | [arXiv:2409.08514](https://arxiv.org/abs/2409.08514) | `code` (`e84bca`: `inference.py`) | **VERIFIED** | Apollo: Phục hồi nhạc MP3; code `chunk_starts` chặn vòng lặp chunk dư (`starts[-1] + chunk < total`). | K1, K7 |
| `liu2024audiosr` | Liu et al. (TASLP 2024) | [arXiv:2309.07314](https://arxiv.org/abs/2309.07314) | `code` (`d312fba`: `inference.py`) | **VERIFIED** | AudioSR: Siêu phân giải âm thanh 48kHz; cắt bỏ phần padding từng chunk (`num_samples_to_keep`) và chuẩn hóa loudness. | K1, K3, K4 |
| `liu2022voicefixer` | Liu et al. (Interspeech 2022) | [arXiv:2109.13731](https://arxiv.org/abs/2109.13731) | `code` (`aae2253`: `base.py`) | **VERIFIED** | VoiceFixer: Phục hồi tiếng nói; cắt căn khung và chuẩn hóa peak-scale trước khi nối tuần tự bằng `torch.cat`. | K7 |
| `defossez2021demucs` | Défossez et al. (JSTSP 2021) | [arXiv:2111.03600](https://arxiv.org/abs/2111.03600) | `code` (`e976d93`: `apply.py:257–301`) | **VERIFIED** | Demucs: Chia tích lũy `sum_weight` trong overlap-add để bảo toàn năng lượng và hấp thụ phần đệm biên. | K7 |
| `resemble2023enhance` | Resemble AI (2023) | [GitHub: resemble-enhance](https://github.com/resemble-ai/resemble-enhance) | `code` (`8e97814`: `inference.py:35–99`) | **VERIFIED** | Resemble Enhance: Bù trễ thời gian bằng tương quan chéo FFT trên mel-spectrogram (`compute_offset`) trước khi ghép. | K3, K4, K7 |
| `huang2023noise2music` | Huang et al. (TMLR 2023) | [arXiv:2302.03917](https://arxiv.org/abs/2302.03917) | `abstract`, secondary cite | **UNVERIFIED** (Abstract) | Sinh nhạc 30 giây chất lượng cao từ text prompt bằng chuỗi mô hình diffusion tầng bậc (generator + super-resolution). | K6, K7 |
| `ghosal2024tangoflux` | Ghosal et al. (2024) | [arXiv:2412.21037](https://arxiv.org/abs/2412.21037) | `code` (`164420f`: `tangoflux/__init__.py:57–60`) | **VERIFIED** | TangoFlux: Nền tảng của SonicMaster; luôn cắt dạng sóng đầu ra theo đúng thời lượng (`wave[:, :waveform_end]`). | K3, K5 |

---

## 3. Phân tích 5 Trục Chuyên môn & Đính chính Học thuật

### Trục (a): Ghép nối Chunk & Đứt gãy Biên (Seam Discontinuities)
- **Vấn đề thực tế:** Khi xử lý âm thanh vượt quá độ dài cửa sổ huấn luyện (30s), ghép nối waveform bằng linear fade thô sơ dễ gây đứt gãy pha nếu có sai lệch thời gian.
- **Đối chiếu giải pháp trong y văn:**
  - *Miền ảnh (MultiDiffusion, SyncDiffusion)*: Tối ưu hóa gradient hoặc lấy trung bình latent cho ảnh panorama. Đây là ý niệm tham khảo về mặt khái niệm, không bảo đảm tính liên tục điều hòa (harmonic continuity) trong miền âm thanh.
  - *Miền token (MusicGen)*: Nối tiếp các token rời rạc trong không gian EnCodec và giải mã waveform một lần ở cuối, tránh được hoàn toàn việc ghép chéo waveform.
  - *Miền âm thanh (Noise2Music)*: Khảo sát sinh các đoạn nhạc 30s độc lập thông qua pipeline diffusion phân tầng, không phải là giải pháp nối dài full-song tự do.
- **Ý nghĩa với SonicMaster:** VAE Oobleck tạo ra độ trễ pha $46,26$ ms per-chunk do tỷ lệ downsampling không chia hết $1.323.000$ mẫu, làm méo mó các mối nối crossfade nếu không được căn chỉnh timeline.

### Trục (b): Tối ưu hóa Suy luận Không Cần Huấn luyện lại (Training-Free Fixes)
- **Vấn đề thực tế:** Cải thiện chất lượng và giảm lỗi mà không phải tốn kém huấn luyện lại mô hình.
- **Đính chính về Bộ giải Euler:**
  - Vòng lặp Euler trong SonicMaster chia khoảng $[1.0, 0.0]$ thành $N$ bước với $dt = 1/N$. Tổng khoảng tích phân là $N \times (1/N) = 1.0$.
  - Mặc dù comment của tác giả gây hiểu nhầm (`#so that we avoid taking a timestep of 1.0`), thuật toán toán học đã bao phủ trọn vẹn quỹ đạo từ $t=1.0$ về $t=0.0$. Không có lỗi cắt cụt endpoint tại $0.0$.
- **Các giải pháp hợp lệ:**
  - *Kích hoạt Classifier-Free Guidance (Ho & Salimans, 2022)*: Gỡ bỏ gate $w=1.0$ để mô hình tận dụng nhánh unconditional.
  - *Căn chỉnh timeline thực tế*: Bỏ chunk thừa và bù đắp $2.040$ mẫu decode shortfall.

### Trục (c): Artifact Đánh giá Tầng thấp (Clean-FID Lessons)
- **Vấn đề thực tế:** Parmar et al. (CVPR 2022) và Gui et al. (ICASSP 2024) chứng minh các bước tiền xử lý tầng thấp (resampling, padding, framing) có thể làm dịch chuyển điểm số FID/FAD mạnh hơn cả kiến trúc mạng.
- **Áp dụng cho SC203:** Vòng lặp SkipChunk ép thêm một chunk chứa 20s khoảng lặng, làm giảm điểm ViSQOL/PQ ở 10s cuối một phần do mô hình sinh trên padding, một phần do thước đo bị so khớp lệch pha với ground-truth. Đánh giá cần phân tách rõ giữa lệch pha thuần túy và suy giảm chất lượng âm sắc.

### Trục (d): Nợ Kỹ thuật & Khả năng Tái lập (Auditing & ML Debt)
- **Đính chính về Sculley et al. (2015):** Sculley et al. chỉ ra rằng nợ kỹ thuật tích lũy trong mã phụ trợ ("glue code", "pipeline jungles") là rủi ro lớn trong bảo trì hệ thống học máy. Tuy nhiên, bài báo không đưa ra thống kê tỷ lệ lỗi định lượng (không đo lường rằng lỗi "predominantly" nằm ở đâu).
- **Ý nghĩa cho SC203:** Lỗi SkipChunk và decode shortfall xuất phát từ mã điều phối suy luận (`infer_single.py`, `inference_fullsong.py`), minh chứng cho tầm quan trọng của việc kiểm toán mã nguồn mở.

### Trục (e): Khảo sát Các Mô hình Phục hồi Âm thanh Khác
- **Apollo (Li & Luo, ICASSP 2025):** Tác giả đã chủ động ngăn chặn chunk dư thông qua hàm `chunk_starts` (`starts[-1] + chunk < total`).
- **Demucs (Défossez et al., JSTSP 2021):** Sử dụng normalized overlap-add chia cho `sum_weight` để hấp thụ phần đệm biên và giữ cân bằng năng lượng.
- **AudioSR (Liu et al., TASLP 2024):** Cắt bỏ phần đệm zero của từng chunk (`num_samples_to_keep`) và chuẩn hóa năng lượng theo chuẩn ITU.

---

## 4. Định hình Câu hỏi Nghiên cứu cho SC203

Thay vì khẳng định tính mới tuyệt đối (novelty) chưa được chứng minh độc lập, nghiên cứu SC203 được định vị chính xác là một **nghiên cứu thực nghiệm (empirical case study)**:
1. *Câu hỏi 1:* Mức độ ảnh hưởng của lỗi vòng lặp SkipChunk và decode shortfall $2.040$ mẫu tới các thước đo chất lượng âm thanh (PQ, ViSQOL) là bao nhiêu trên tập dữ liệu chuẩn?
2. *Câu hỏi 2:* Liệu các mô hình phục hồi âm thanh mở khác (AudioSR, Apollo, Demucs) có gặp phải các mẫu lỗi tương tự trong đường ống suy luận hay không?
3. *Câu hỏi 3:* Các can thiệp tầng suy luận không cần huấn luyện lại (chặn chunk dư, bù trễ pha, căn chỉnh timeline, kích hoạt CFG) có thể phục hồi bao nhiêu phần trăm hiệu năng bị đánh mất?
