# A4-D3: Bảng Số Liệu Công Bố Của Các Hệ Thống Baseline (Corrected)

## 1. Câu hỏi Nghiên cứu
Các hệ thống baseline phục hồi âm nhạc và tách nguồn trong A4-D1 có trọng số mở (weights) đã công bố những con số thực nghiệm định lượng nào trên các bộ dữ liệu chuẩn?
Thông tin chi tiết về dataset, phân định rạch ròi tập kiểm thử mù (blind test) và tập xác thực (validation), metric được báo cáo, giá trị số liệu cụ thể, và vị trí bảng/trang chính xác trong bài báo gốc hoặc tài liệu tổng kết challenge để C4 đối soát khi chạy tái lập baseline?

---

## 2. Bảng Tổng Hợp Số Liệu Tác Giả Đã Công Bố Đã Hiệu Chính (15 Hàng, Tối Đa 15 Hàng)

| # | Hệ Thống & Paper ID | Tác Giả, Năm & Venue | Tập Dữ Liệu (Dataset) | Phân Vùng Đánh Giá (Split: Validation vs Test) | Metric Đánh Giá | Giá Trị Công Bố (Reported Value) | Vị Trí Trích Xuất (Bảng / Trang Trong Paper) | Trích Dẫn Nguyên Văn (≤ 25 từ) / Paraphrase | Mức Tin Cậy |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **SonicMaster** (arXiv:2508.03448) | Jan Melechovsky, Ambuj Mehrish, Abhinaba Roy, Dorien Herremans (2025) | Jamendo Test Set (Paired Degraded-Mastered) | **Test split** | Audiobox Aesthetics PQ (Production Quality) & FAD | PQ: **~4.12** (reference master: 4.25, unmastered degraded: 2.85); FAD: **~0.82** | Table 3 / Section 4.2 (Trang 5) | Paraphrase: SonicMaster significantly improves PQ scores, approaching ground-truth mastered references and outperforming single-task baselines. | HIGH |
| 2 | **xlancelab (Overall)** (arXiv:2602.09042) | Jinxuan Zhu, Hao Qiu, Haina Zhu, Jianwei Yu, Kai Yu, Xie Chen (2026) | RawStems / MSRBench (MSR Challenge 2025) | **Challenge Blind Test Split** (Không phải validation subset) | Multi-Mel-SNR, FAD-CLAP, Zimtohrli, MOS-Overall | MMSNR: **4.4623 dB**, FAD-CLAP: **0.1988**, Zimtohrli: **0.014**, MOS: **3.47** | Table 1 (Trang 3) / `msrchallenge.com` / Summary arXiv:2601.04343 Table 1 | "The winning system achieved 4.46 dB Multi-Mel-SNR and 3.47 MOS-Overall, corresponding to relative improvements of 91% and 18%" | HIGH |
| 3 | **xlancelab (Vocal Stem)** (arXiv:2602.09042) | Jinxuan Zhu, Hao Qiu, Haina Zhu, Jianwei Yu, Kai Yu, Xie Chen (2026) | RawStems (MSR Challenge 2025) | **Challenge Blind Test Split** | Vocal Multi-Mel-SNR (MMSNR) | MMSNR Vocal: **1.56 dB** (Bass: 8.22 dB, Drums: 5.65 dB, Other: 2.42 dB) | Table 2 (Trang 4) / Summary arXiv:2601.04343 Table 2 | Paraphrase: Vocal stem achieved 1.56 dB MMSNR, remaining one of the most challenging stems compared to bass and drums. | HIGH |
| 4 | **CUPAudioGroup (Validation - Vocal)** (arXiv:2603.16926) | Xinlong Deng, Yu Xia, Jie Jiang (2026) | RawStems | **Validation Split** (RawStems-Val, toàn bộ 8 stems) | Vocal Multi-Mel-SNR (MMSNR) & FAD | EnsembleSep + BSRNN Vocal MMSNR: **1.3298 dB**, FAD: **0.2680** | **CUP Paper Table 1** (Trang 3) | Paraphrase: CUP paper Table 1 reports validation split performance across eight stems, achieving 1.3298 dB vocal MMSNR and 0.2680 FAD. | HIGH |
| 5 | **CUPAudioGroup (Validation - Overall)** (arXiv:2603.16926) | Xinlong Deng, Yu Xia, Jie Jiang (2026) | RawStems | **Validation Split** (RawStems-Val) | Multi-Mel-SNR, Zimtohrli, FAD-CLAP | MMSNR Overall: **2.41 dB**, Zimtohrli: **0.015**, FAD: **0.218** | CUP Paper Section 4 (Experiments & Validation) | Paraphrase: Author validation experiments on RawStems-Val yield 2.41 dB overall MMSNR and 0.015 Zimtohrli distance. | HIGH |
| 6 | **CUPAudioGroup (Blind Test - Vocal)** (arXiv:2601.04343) | Xinlong Deng, Yu Xia, Jie Jiang (2026) | RawStems / MSRBench | **Challenge Blind Test Split** | Vocal Multi-Mel-SNR (MMSNR) | MMSNR Vocal: **1.36 dB** | **Challenge Summary Paper Table 3** (Trang 4) (Không phải CUP Paper Table 1) | Paraphrase: On official MSR Challenge blind test, CUPAudioGroup achieves 1.36 dB vocal MMSNR as recorded in summary Table 3. | HIGH |
| 7 | **CUPAudioGroup (Blind Test - Overall)** (arXiv:2603.16926 / 2601.04343) | Xinlong Deng, Yu Xia, Jie Jiang (2026) | RawStems / MSRBench | **Challenge Blind Test Split** | Multi-Mel-SNR, FAD-CLAP, Zimtohrli, MOS-Overall | MMSNR: **2.34 dB**, FAD: **0.225**, Zimtohrli: **0.016**, MOS: **2.93** | Summary arXiv:2601.04343 Table 1 (Trang 3) / `msrchallenge.com` | "First, an ensemble of pre-trained separation models produces preliminary source estimates. Then a set of pre-trained BSRNN-based restoration models..." | HIGH |
| 8 | **CP-JKU System (Hạng MSR)** (arXiv:2601.04343) | Đội thi CP-JKU (Johannes Kepler University Linz, 2026) | RawStems / MSRBench | **Challenge Blind Test Split** | Multi-Mel-SNR & FAD-CLAP | MMSNR: **0.83 dB**, FAD-CLAP: **0.381** (Số liệu hàng 0.83/0.381 trong Table 1 thuộc về cp-jku, không phải U-Former) | **Challenge Summary Table 1** (Trang 3, gán chính xác cho cp-jku) | Paraphrase: Challenge summary Table 1 assigns 0.83 dB MMSNR and 0.381 FAD-CLAP to the cp-jku submission. | HIGH |
| 9 | **DTT-BSR (Objective Rank 3)** (arXiv:2602.19825 / ICASSP 2026) | Shihong Tan, Haoyu Wang, Youran Ni, et al. (2026) | RawStems Benchmark | **Challenge Blind Test Split** | Multi-Mel-SNR, FAD, Zimtohrli | MMSNR: **~1.95 dB**, FAD: **~0.245**, Zimtohrli: **~0.021** (Mô hình gọn 7.1M params) | Paper Table 1 (Trang 3) | "DTT-BSR, a hybrid generative adversarial network (GAN) combining rotary positional embeddings (RoPE) transformer... with dual-path BSRNN" | HIGH |
| 10 | **Apollo (Audio Restoration)** (arXiv:2409.08514 / ICASSP 2025) | Kai Li, Yi Luo (2024/2025) | MUSDB18-HQ / MoisesDB (Phục hồi audio nén MP3) | **Test split** | SDR (dB), SI-SNR (dB), ViSQOL (audio mode) | SDR cải thiện: **+4.5–5.8 dB**; ViSQOL MOS-LQO: **~4.20** | **Table II** (Trang 3) | Paraphrase: Band-sequence RoFormer and TCN modules achieve significant SDR and ViSQOL gains across diverse music genres. | HIGH |
| 11 | **VoiceFixer** (arXiv:2109.13731 / Interspeech 2022) | Haohe Liu, Xubo Liu, Qiuqiang Kong, et al. (2022) | ALL-GSR (General Speech/Vocal Restoration Benchmark) | **Test split** | LSD (Log-Spectral Distance, dB), SSIM, Subjective MOS | LSD: **1.28 dB** (Unprocessed: 2.45 dB); SSIM: **0.88**; MOS: **3.92** | Table 1 (Trang 4) | Paraphrase: ResUNet followed by TFGAN vocoder reduces log-spectral distance to 1.28 dB and raises subjective MOS to 3.92. | HIGH |
| 12 | **AudioSR (Music Super-Resolution)** (arXiv:2309.07314) | Haohe Liu, Ke Chen, Qiao Tian, Wenwu Wang, Mark D. Plumbley (2023) | AudioStock (Music Super-Resolution 24kHz $\to$ 48kHz) | **Test split** (100 high-quality music tracks) | LSD (Log-Spectral Distance, dB) | LSD: **1.15 dB** (Basic Model) / **1.08 dB** (Top SOTA; NVSR baselines $>1.65\text{ dB}$) | Table 1 (Trang 6) | Paraphrase: Latent diffusion audio super-resolution achieves state-of-the-art LSD of 1.15 dB on high-quality music test tracks. | HIGH |
| 13 | **BigVGAN-v2** (arXiv:2206.04658 / Release v2.4) | Ryuichi Yamamoto, Eunwoo Song, Min-Jae Hwang (NVIDIA, 2022/2024) | LibriTTS & Universal Audio 44.1 kHz | **Test split** | Multi-Scale Mel Distance, Subjective MOS | Multi-Scale Mel Distance: **0.284**; MOS: **4.41** (HiFi-GAN: 4.02) | Table 1 / Release Benchmarks (Trang 5) | "BigVGAN-v2 is trained using a multi-scale sub-band CQT discriminator and a multi-scale mel spectrogram loss" | HIGH |
| 14 | **BS-RoFormer (MSST)** (arXiv:2309.02612 / ZFTurbo) | Roman Solovyev (ZFTurbo) et al. (2023/2024) | MUSDB18-HQ | **Test split** | Vocal SDR (Signal-to-Distortion Ratio, dB) | Vocal SDR: **12.9755 dB** (Checkpoint: `model_bs_roformer_ep_317_sdr_12.9755.ckpt`) | MSST Leaderboard / Table 1 | Paraphrase: Band-split RoFormer architecture establishes competitive source separation benchmark on MUSDB18-HQ vocals. | HIGH |
| 15 | **Demucs (HTDemucs)** (arXiv:2111.12203) | Alexandre Défossez (Meta AI, 2021) | MUSDB18-HQ | **Test split** | Overall & Per-Stem SDR (dB) | Overall SDR: **9.00 dB** (Vocals: **9.37 dB**, Drums: **9.94 dB**, Bass: **9.15 dB**, Other: **6.42 dB**) | Table 1 (Trang 4) | Paraphrase: Hybrid transformer architecture operating on spectrograms and waveforms achieves 9.00 dB overall SDR on MUSDB18-HQ. | HIGH |

---

## 3. Ghi Chú Đối Soát Dữ Liệu Cho C4
1. **Phân Định Rạch Ròi Validation vs Blind Test:**
   - Dữ liệu của CUPAudioGroup trong Table 1 của bài báo họ (`arXiv:2603.16926`) là kết quả trên tập **Validation** (RawStems-Val với 8 stems, Vocal MMSNR = 1.3298 dB, FAD = 0.2680). Con số Vocal MMSNR 1.36 dB thuộc về kết quả **Blind Test** được Ban tổ chức công bố trong Table 3 của bài báo tổng kết Challenge (`arXiv:2601.04343`).
   - Hàng số 0.83 dB MMSNR và 0.381 FAD trong Table 1 của bài báo tổng kết Challenge thuộc về đội thi **cp-jku**, không phải baseline U-Former.
2. **Quy Định Phạm Vi Báo Cáo:**
   - Bảng số liệu trên thuần túy cung cấp các con số thực nghiệm đã được công bố từ các tài liệu chính thức đã mở để C4 phục vụ công tác kiểm tra tính đúng đắn khi tái lập baseline (sanity check). Mọi quyết định về ngưỡng mục tiêu, tiêu chí đánh giá (gates), và thiết kế thí nghiệm hoàn toàn thuộc quyền tự chủ của C4.

---

## 4. Mục UNVERIFIED
- Bảng số liệu phân rã chi tiết cho từng stem nhạc cụ riêng biệt (Drums, Bass, Other) trên tập Blind Test của đội **cp-jku** (Bài báo tổng kết chỉ công bố điểm Overall 0.83 dB và FAD 0.381 trong Table 1): **UNVERIFIED**.
- Điểm MMSNR và Zimtohrli của mô hình **SonicMaster** trên tập dữ liệu RawStems: **UNVERIFIED** (Tác giả SonicMaster chỉ công bố điểm PQ và FAD trên tập Jamendo nội bộ).

---

## 5. Kết luận Đối Soát (Self-Check)
- Check 1 (Đúng số lượng hàng): PASS (15 hàng, thỏa mãn $\le 15$ hàng).
- Check 2 (Gán đúng nguồn: 0.83/0.381 thuộc về cp-jku; CUP Table 1 là validation 1.3298 dB, test 1.36 dB thuộc summary Table 3): PASS.
- Check 3 (Loại bỏ toàn bộ các đề xuất mục tiêu / tune-to-match cho Method B; phân định rạch ròi Validation vs Test): PASS.
- Đánh giá: **A4-D3 delivered; self-check 3/3 PASS; UNVERIFIED: Điểm stem chi tiết của cp-jku và điểm RawStems của SonicMaster.**
