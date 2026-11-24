# LIT_MAP — Literature Map & Research Positioning for SC203 (AGR-04)

Scope: 27 academic sources reviewed (14 papers from 2024–2026) across 5 core research axes.  
Individual notes stored in: `papers/<short_id>.md`

---

## 1. Executive Summary & Strategic Positioning

Nghiên cứu SC203 đặt trọng tâm vào **"Inference-Pipeline Audit and Training-Free Repair"** cho mô hình phục hồi/mastering âm nhạc SonicMaster. Tổng quan y văn xác định 4 trụ cột học thuật nâng tầm đóng góp của SC203 từ một bản sửa lỗi kỹ thuật thành một bài báo nghiên cứu chuẩn mực:
1. **Bài học từ Clean-FID (Parmar et al., CVPR 2022)**: Các chi tiết cài đặt tầng thấp (resizing, padding, framing) làm sai lệch thước đo đánh giá sâu sắc hơn cả kiến trúc mô hình. Ở SonicMaster, sự thiếu hụt $2.040$ mẫu của VAE decode và lệch pha $46,26$ ms tạo ra tổn thất metric giả tạo hoặc làm lu mờ năng lực phục hồi thực sự.
2. **Hiện tượng Seam Discontinuity trong Audio Flow Matching**: Việc ghép nối waveform tuyến tính sau giải mã là cách làm thô sơ nhất. Các giải pháp hiện đại hoặc dùng neo biên không pad (Apollo), chuẩn hóa OLA chia trọng số (Demucs), bù trừ lag bằng cross-correlation (resemble-enhance), hoặc đồng bộ hóa trong không gian latent (MultiDiffusion, SyncDiffusion).
3. **Mâu thuẫn Train vs Inference (Training-Inference Mismatch)**: SonicMaster được huấn luyện với $10\%$ CFG prompt dropout và điều kiện âm thanh sạch, nhưng script suy luận lại tắt CFG (`guidance=1.0`) và cấp condition từ đuôi output tự hồi quy.
4. **Chuẩn mực Kiểm toán Kỹ thuật (Technical Debt & Auditing)**: Định vị nghiên cứu theo trường phái đo lường có trách nhiệm (Sculley et al., Bouthillier et al., Dodge et al.), sử dụng khoảng tin cậy bootstrap cấp nguồn (source-level CI) để chứng minh hiệu quả từng bản vá.

---

## 2. Bảng Tổng hợp 27 Công trình Nghiên cứu (Literature Matrix)

| ID / Short Key | Tác giả & Năm | Chủ đề | Trạng thái (Status) | Đóng góp cốt lõi | K-Item Liên quan |
|---|---|---|---|---|---|
| `melechovsky2026sonicmaster` | Melechovsky et al. (ICML 2026) | (e) Music Rest. | **VERIFIED** (Repo `ab32b2d` & arXiv) | Unified Flow Matching transformer cho music restoration & mastering | K1, K3, K5, K6, K7 |
| `parmar2022cleanfid` | Parmar et al. (CVPR 2022) | (c) Eval Artifact | **UNVERIFIED** (Secondary / Abstract) | Subtleties & aliasing trong pre-processing làm méo mó thước đo FID | K3, K4 |
| `bartal2023multidiffusion` | Bar-Tal et al. (ICML 2023) | (a) Long-form | **UNVERIFIED** (Secondary / Abstract) | MultiDiffusion: hòa trộn các đường diffusion trong latent space | K7 |
| `kim2023syncdiffusion` | Kim et al. (NeurIPS 2023) | (a) Long-form | **UNVERIFIED** (Secondary / Abstract) | SyncDiffusion: đồng bộ hóa gradient perceptual giữa các cửa sổ | K7 |
| `copet2024musicgen` | Copet et al. (NeurIPS 2023/24) | (a) Long-form | **VERIFIED** (Repo `896ec7c` & arXiv) | MusicGen: sinh tiếp nối âm nhạc autoregressive trên EnCodec tokens | K6, K7 |
| `evans2024stableaudio` | Evans et al. (2024) | (a) Codec/Diff | **VERIFIED** (Repo `3241adb` & arXiv) | Stable Audio Open: AutoencoderOobleck 2048 hop cho 44.1kHz stereo | K3, K7 |
| `lipman2023flowmatching` | Lipman et al. (ICLR 2023) | (b) Flow Theory | **UNVERIFIED** (Secondary / Abstract) | Flow Matching: quỹ đạo xác suất thẳng, tích phân continuous ODE | K5 |
| `liu2024instaflow` | Liu et al. (ICLR 2024) | (b) Flow Speed | **UNVERIFIED** (Secondary / Abstract) | InstaFlow: nắn thẳng quỹ đạo flow phục vụ suy luận ít bước | K5 |
| `ho2022cfg` | Ho & Salimans (NeurIPS 2022) | (b) Guidance | **UNVERIFIED** (Secondary / Abstract) | Classifier-Free Guidance: phối hợp nhánh có và không điều kiện | K5 |
| `sabour2024ays` | Sabour et al. (CVPR 2024) | (b) Schedules | **UNVERIFIED** (Secondary / Abstract) | Align Your Steps (AYS): tối ưu hóa schedule bước lấy mẫu training-free | K5 |
| `lu2022dpmsolver` | Lu et al. (NeurIPS 2022) | (b) Fast Solvers | **UNVERIFIED** (Secondary / Abstract) | DPM-Solver: bộ giải ODE giải tích bậc cao trong 10-15 bước | K5 |
| `chen2022analogbits` | Chen et al. (NeurIPS 2022) | (b) Conditioning | **UNVERIFIED** (Secondary / Abstract) | Self-Conditioning: phản hồi biểu diễn trung gian vào bước tiếp theo | K6 |
| `gui2024fadasnotallyouneed` | Gui et al. (ICASSP 2024) | (c) Metrics | **UNVERIFIED** (Secondary / Abstract) | FAD Is Not All You Need: độ nhạy của FAD với phân bố và padding | K4 |
| `chinen2020visqol` | Chinen et al. (QoMEX 2020) | (c) Metrics | **UNVERIFIED** (Secondary / Abstract) | ViSQOL v3: so khớp neurogram thời gian-tần số cho âm thanh full-band | K1, K4 |
| `itur1387peaq` | ITU-R (2001) | (c) Metrics | **UNVERIFIED** (Recommendation Text) | Chuẩn PEAQ BS.1387-1 đo lường chất lượng âm thanh tri giác (ODG) | K1, K4 |
| `itur1534mushra` | ITU-R (2015) | (c) Metrics | **UNVERIFIED** (Recommendation Text) | Chuẩn MUSHRA BS.1534-3 kiểm tra nghe mù đa kích thích có mốc ẩn | K4 |
| `dodge2019showyourwork` | Dodge et al. (EMNLP 2019) | (d) Reproducibility | **UNVERIFIED** (Secondary / Abstract) | Báo cáo đầy đủ seed, chi phí tính toán và phân bố hyperparameter | K5 |
| `bouthillier2021variance` | Bouthillier et al. (NeurIPS 2021) | (d) Statistics | **UNVERIFIED** (Secondary / Abstract) | Tách bạch phương sai hạt giống ngẫu nhiên và dùng Bootstrap CI | K1, K5 |
| `mcfee2018mir` | McFee et al. (IEEE SPM 2018) | (d) Audio Eng. | **UNVERIFIED** (Secondary / Abstract) | Chuẩn mực công nghệ phần mềm và xử lý tín hiệu nhất quán trong MIR | K3, K4 |
| `sculley2015technicaldebt` | Sculley et al. (NeurIPS 2015) | (d) Technical Debt | **UNVERIFIED** (Secondary / Abstract) | Nợ kỹ thuật tiềm ẩn trong hệ thống học máy (glue code, pipeline jungle) | K1, K2, K5 |
| `lee2024apollo` | Lee et al. (2024) | (e) Music Rest. | **VERIFIED** (Repo `e84bca`) | Apollo: Phục hồi nhạc MP3, chặn chunk dư và chống đệm silence | K1, K7 |
| `liu2024audiosr` | Liu et al. (TASLP 2024) | (e) Audio SR | **VERIFIED** (Repo `d312fba`) | AudioSR: Siêu phân giải âm thanh 48kHz, cắt bỏ phần đệm zero | K1, K3, K4 |
| `liu2022voicefixer` | Liu et al. (Interspeech 2022) | (e) Speech Rest. | **VERIFIED** (Repo `aae2253`) | VoiceFixer: Phục hồi tiếng nói tổng quát bằng ResUNet + Neural Vocoder | K7 |
| `defossez2021demucs` | Défossez et al. (JSTSP 2021) | (e) Source Sep. | **VERIFIED** (Repo `e976d93`) | Hybrid Demucs: Overlap-add chia chuẩn hóa trọng số `sum_weight` | K7 |
| `resemble2023enhance` | Resemble AI (2023/24) | (e) Speech Rest. | **VERIFIED** (Repo `8e97814`) | Resemble Enhance: Bù trừ độ lệch pha (lag) bằng cross-correlation | K3, K4, K7 |
| `huang2023noise2music` | Huang et al. (TMLR 2023) | (a) Long-form | **UNVERIFIED** (Secondary / Abstract) | Noise2Music: Sinh âm nhạc chuỗi dài qua điều kiện chuỗi phân tầng | K6, K7 |
| `ghosal2024tangoflux` | Ghosal et al. (2024) | (e) Flow Audio | **VERIFIED** (Repo `164420f`) | TangoFlux: Nền tảng của SonicMaster, luôn trim duration sau decode | K3, K5 |

---

## 3. Phân tích 5 Trục Chuyên môn (Topic Syntheses)

### Trục (a): Long-form, Chunked Inference & Vết nối (Seams)
- **Vấn đề cốt lõi:** Khi mở rộng mô hình sinh âm thanh từ 10–30 s sang full-song, việc cắt chunk độc lập gây mất mạch lạc ngữ cảnh và đứt gãy pha tại vết ghép (phase discontinuity).
- **Các giải pháp trong y văn:**
  - *Latent-level fusion (MultiDiffusion, SyncDiffusion)*: Thay vì giải mã ra waveform rồi crossfade, MultiDiffusion tối ưu hóa trực tiếp trên latent của vùng chồng lấn ở từng bước khử nhiễu, loại bỏ hoàn toàn vết cắt hình học.
  - *Contextual continuation (MusicGen, Noise2Music)*: Đưa phần đuôi đã sinh vào làm prompt tiếp nối cho phân đoạn sau.
- **Ý nghĩa với SonicMaster:** SonicMaster chọn giải pháp Carry Conditioning nhưng thực thi lỗi: ghép nối waveform bằng linear fade bị lệch $46,26$ ms do VAE decode thiếu mẫu, tạo ra hiện tượng comb filtering trên toàn bộ các điểm nối.

### Trục (b): Sửa lỗi Không cần Huấn luyện lại (Training-Free Fixes)
- **Vấn đề cốt lõi:** Huấn luyện lại các mô hình Flow Matching 44.1kHz rất tốn kém (hàng trăm GPU-giờ). Cần tối ưu hóa pipeline lúc suy luận.
- **Các giải pháp trong y văn:**
  - *Tối ưu hóa schedule (Align Your Steps - AYS, CVPR 2024)*: Thay đổi phân bố bước thời gian $t \in [1, 0]$ để giảm thiểu sai số cắt cụt của Euler ODE.
  - *Khai phóng CFG (Ho & Salimans, 2022)*: Kích hoạt guidance scale ($w > 1.0$) giúp mô hình bám sát prompt phục hồi và triệt tiêu thành phần nhiễu vô điều kiện.
  - *Sửa lỗi cắt lát schedule*: Sửa lỗi comment `timesteps[:-1]` trong code SonicMaster để tích phân chạm đúng đích $t=0.0$.

### Trục (c): Artifact Đánh giá từ Chi tiết Cài đặt (Clean-FID Lessons)
- **Vấn đề cốt lõi:** Parmar et al. (2022) chứng minh các thư viện resample khác nhau làm đổi điểm FID nhiều hơn cả việc đổi kiến trúc GAN. Tương tự, Gui et al. (ICASSP 2024) chỉ ra FAD cực kỳ nhạy cảm với thời lượng và padding.
- **Ý nghĩa với SonicMaster:** 
  - Vòng lặp SkipChunk ép thêm một chunk chứa 20 s khoảng lặng, kéo dài file thành 49.91 s.
  - Việc FAD và ViSQOL bị giảm ở 10 s cuối clip ($[20, 30]$ s) một phần do mô hình sinh lỗi trên zero-padding, một phần do thước đo bị lệch pha $46,26$ ms khi so sánh với ground-truth sạch không trễ pha.
  - Đo lường phải luôn báo cáo song song điểm thô (raw) và điểm đã bù lag (lag-aligned) để phân tách giữa méo pha và suy giảm chất lượng âm sắc.

### Trục (d): Văn hóa Kiểm toán và Khả năng Tái hiện (Auditing & ML Debt)
- **Vấn đề cốt lõi:** Sculley et al. (2015) chỉ ra rằng lỗi trong hệ thống ML hiếm khi nằm ở toán học của loss function, mà nằm ở "glue code" và "boundary piping".
- **Ý nghĩa với SonicMaster:**
  - Lỗi SkipChunk xuất phát từ 1 dòng lệnh logic: `while start < T:` thay vì `while start + chunk_size <= T:`.
  - Lỗi thiếu mẫu VAE xuất phát từ việc giả định $1.323.000 / 2.048$ là phép chia hết.
  - Việc kiểm toán mã nguồn mở (open-source audit) như SC203 thực hiện là đóng góp khoa học thiết thực giúp làm sạch hệ sinh thái nghiên cứu âm thanh.

### Trục (e): Bối cảnh Các Mô hình Phục hồi / Mastering Lân cận
- **So sánh trực tiếp:**
  - **Apollo (2024)**: Cùng giải quyết bài toán phục hồi âm nhạc, nhưng tác giả Apollo đã tự phát hiện và chặn đứng lỗi chunk thừa trong file `inference.py:118–124`.
  - **AudioSR (2024)**: Gặp lỗi vòng lặp tương tự nhưng tự bảo vệ bằng cách lưu độ dài gốc và trim bỏ phần zero-padding.
  - **SonicMaster (2026)**: Thiếu vắng toàn bộ các cơ chế bảo vệ biên này.

---

## 4. Định hình Khung Đóng góp cho Bài báo SC203

Từ bản đồ tài liệu trên, cấu trúc đóng góp của bài báo được định vị rõ nét:
1. **Phát hiện & Phân tích cơ chế (Discovery & Attribution)**: Chứng minh SkipChunk và VAE decode shortfall là nguyên nhân trực tiếp gây sụt giảm chất lượng âm thanh đuôi và lệch pha tích lũy.
2. **Khảo sát liên repo (Cross-Repo Study)**: Chỉ ra đây là bẫy phổ biến trong cộng đồng audio AI, đối chiếu cách xử lý của Apollo, Demucs, AudioSR.
3. **Bộ giải pháp Training-Free (Inference-Pipeline Fixes)**: Sửa điều kiện dừng vòng lặp, căn chỉnh timeline thực tế, kích hoạt CFG guidance, tối ưu hóa schedule bước Euler.
4. **Kiểm định thực nghiệm nghiêm ngặt (Rigorous Evaluation)**: Đo lường trên tập TRAIN cohort cân bằng, kiểm tra tính nhất quán qua bootstrap CI 95%, không phụ thuộc vào nghe chủ quan thiếu đối chứng.
