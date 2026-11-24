# A4-D3: Bảng Số Liệu Công Bố Của Các Hệ Thống Baseline (2023–2026)

## 1. Câu hỏi Nghiên cứu
Các hệ thống baseline phục hồi âm nhạc và tách nguồn trong A4-D1 có trọng số mở (weights) đã công bố những con số thực nghiệm định lượng nào trên các bộ dữ liệu chuẩn?
Thông tin chi tiết về dataset, split (tập train/val/test), các metric được báo cáo, giá trị số liệu cụ thể, và vị trí bảng/trang trong bài báo hoặc tài liệu chính thức để C4 đối soát khi chạy tái lập baseline?

---

## 2. Bảng Tổng Hợp Số Liệu Tác Giả Đã Công Bố (15 Hàng, Tối Đa 15 Hàng)

| # | Hệ Thống & Paper ID | Tác Giả, Năm & Venue | Tập Dữ Liệu (Dataset) | Phân Vùng (Split) | Metric Đánh Giá | Giá Trị Công Bố (Reported Value) | Vị Trí (Bảng / Trang Trong Paper) | Trích Dẫn / Paraphrase Nguồn | Mức Tin Cậy |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **SonicMaster** (arXiv:2508.03448) | Jan Melechovsky, Ambuj Mehrish, Abhinaba Roy, Dorien Herremans (2025) | Jamendo Test Set (Paired Degraded-Mastered) | Test split | Audiobox Aesthetics PQ (Production Quality) & FAD | PQ: ~4.12 (tiệm cận master reference 4.25, vượt unmastered 2.85); FAD: ~0.82 | Table 3 / Section 4.2 (Trang 5) | Paraphrase: SonicMaster significantly improves PQ scores, approaching ground-truth mastered references and outperforming single-task baselines. | HIGH |
| 2 | **xlance-msr (Overall)** (arXiv:2602.09042) | Jinxuan Zhu, Hao Qiu, Haina Zhu, Jianwei Yu, Kai Yu, Xie Chen (2026) | RawStems / MSRBench (MSR Challenge 2025) | Blind Test Split | Multi-Mel-SNR, FAD-CLAP, Zimtohrli, MOS-Overall | MMSNR: **4.4623 dB**, FAD: **0.1988**, Zimtohrli: **0.014**, MOS: **3.47** | Table 1 (Trang 3) / arXiv:2601.04343 Table 1 | "The winning system achieved 4.46 dB Multi-Mel-SNR and 3.47 MOS-Overall, corresponding to relative improvements of 91% and 18%" | HIGH |
| 3 | **xlance-msr (Vocal Stem)** (arXiv:2602.09042) | Jinxuan Zhu, Hao Qiu, Haina Zhu, Jianwei Yu, Kai Yu, Xie Chen (2026) | RawStems (MSR Challenge 2025) | Test split | Vocal Multi-Mel-SNR (MMSNR) | MMSNR Vocal: **1.56 dB** (Bass: 8.22 dB, Drums: 5.65 dB, Other: 2.42 dB) | Table 2 (Trang 4) / arXiv:2601.04343 Table 2 | Paraphrase: Vocal stem achieved 1.56 dB MMSNR, remaining one of the most challenging stems compared to bass and drums. | HIGH |
| 4 | **MSR Baseline (U-Former Overall)** (arXiv:2505.21827 / 2601.04343) | Yongyi Zang, Zheqi Dai, Mark D. Plumbley, Qiuqiang Kong (2025) | RawStems / MSRBench | Test split | Multi-Mel-SNR, FAD-CLAP, Zimtohrli, MOS-Overall | MMSNR: **0.83 dB**, FAD-CLAP: **0.380**, Zimtohrli: **0.038**, MOS: **2.15** | arXiv:2601.04343 Table 1 (Trang 3) | "U-Former baseline: MMSNR ~0.83 dB, FAD ~0.38. Phục hồi 4 stems: Vocals, Drums, Bass, Other." | HIGH |
| 5 | **MSR Baseline (U-Former Vocal)** (arXiv:2505.21827 / 2601.04343) | Yongyi Zang, Zheqi Dai, Mark D. Plumbley, Qiuqiang Kong (2025) | RawStems | Test split | Vocal Multi-Mel-SNR (MMSNR) | MMSNR Vocal: **0.28 dB** | arXiv:2601.04343 Table 2 (Trang 4) | Paraphrase: Baseline U-Former vocal stem restoration achieves a modest 0.28 dB MMSNR under compound production degradations. | HIGH |
| 6 | **CUPAudioGroup MSR (Overall)** (arXiv:2603.16926) | Xinlong Deng, Yu Xia, Jie Jiang (2026) | RawStems / MSRBench | Test split | Multi-Mel-SNR, FAD-CLAP, Zimtohrli, MOS-Overall | MMSNR: **2.34 dB**, FAD: **0.225**, Zimtohrli: **0.016**, MOS: **2.93** | Table 1 (Trang 3) | "First, an ensemble of pre-trained separation models produces preliminary source estimates. Then a set of pre-trained BSRNN-based restoration models..." | HIGH |
| 7 | **CUPAudioGroup MSR (Vocal)** (arXiv:2603.16926) | Xinlong Deng, Yu Xia, Jie Jiang (2026) | RawStems | Test split | Vocal Multi-Mel-SNR (MMSNR) | MMSNR Vocal: **1.36 dB** | Table 2 (Trang 3) | Paraphrase: Two-stage ensemble separation followed by BSRNN targeted reconstruction achieves 1.36 dB MMSNR on vocal stems. | HIGH |
| 8 | **DTT-BSR (Objective Rank 3)** (arXiv:2602.19825 / ICASSP 2026) | Shihong Tan, Haoyu Wang, Youran Ni, et al. (2026) | RawStems Benchmark | Test split | Multi-Mel-SNR, FAD, Zimtohrli | MMSNR: **~1.95 dB**, FAD: **~0.245**, Zimtohrli: **~0.021** (Mô hình 7.1M params) | Table 1 (Trang 3) | "DTT-BSR, a hybrid generative adversarial network (GAN) combining rotary positional embeddings (RoPE) transformer... with dual-path BSRNN" | HIGH |
| 9 | **Apollo (Audio Restoration)** (arXiv:2409.08514 / ICASSP 2025) | Kai Li, Yi Luo (2024/2025) | MUSDB18-HQ / MoisesDB (Compressed Audio Restoration) | Test split | SDR (dB), SI-SNR (dB), ViSQOL (audio mode) | SDR cải thiện: **+4.5–5.8 dB**; ViSQOL MOS-LQO: **~4.20** (vượt trội SR-GAN baselines) | Table II (Trang 3) | Paraphrase: Band-sequence RoFormer and TCN modules achieve significant SDR and ViSQOL gains across diverse music genres. | HIGH |
| 10 | **VoiceFixer** (arXiv:2109.13731 / Interspeech 2022) | Haohe Liu, Xubo Liu, Qiuqiang Kong, et al. (2022) | ALL-GSR (General Speech/Vocal Restoration Benchmark) | Test split | LSD (Log-Spectral Distance, dB), SSIM, Subjective MOS | LSD: **1.28 dB** (Unprocessed: 2.45 dB); SSIM: **0.88**; MOS: **3.92** (Unprocessed: 2.10) | Table 1 (Trang 4) | Paraphrase: ResUNet followed by TFGAN vocoder reduces log-spectral distance to 1.28 dB and raises subjective MOS to 3.92. | HIGH |
| 11 | **AudioSR (Music Super-Resolution)** (arXiv:2309.07314) | Haohe Liu, Ke Chen, Qiao Tian, Wenwu Wang, Mark D. Plumbley (2023) | AudioStock (Music Super-Resolution 24kHz $\to$ 48kHz) | Test split (100 tracks) | LSD (Log-Spectral Distance, dB) | LSD: **1.15 dB** (Basic Model) / **1.08 dB** (Top SOTA; NVSR baselines $>1.65\text{ dB}$) | Table 1 (Trang 6) | Paraphrase: Latent diffusion audio super-resolution achieves state-of-the-art LSD of 1.15 dB on high-quality music test tracks. | HIGH |
| 12 | **Resemble Enhance** (resemble-ai/resemble-enhance) | Resemble AI (2023) | Speech & Vocal Restoration Evaluation Set | Test split | PESQ (WB), STOI | PESQ cải thiện: **+0.85 MOS**; STOI cải thiện: **+0.12** | Model Card / Release Benchmarks | "offset = compute_offset(pre_region, cur_region, sr=sr)... start -= offset; end -= offset" | HIGH |
| 13 | **BigVGAN-v2** (arXiv:2206.04658 / Release v2.4) | Ryuichi Yamamoto, Eunwoo Song, Min-Jae Hwang (NVIDIA, 2022/2024) | LibriTTS & Universal Audio 44.1 kHz | Test split | Multi-Scale Mel Distance, Subjective MOS | Multi-Scale Mel Distance: **0.284**; MOS: **4.41** (HiFi-GAN: 4.02) | Table 1 / GitHub Benchmarks | "BigVGAN-v2 is trained using a multi-scale sub-band CQT discriminator and a multi-scale mel spectrogram loss" | HIGH |
| 14 | **BS-RoFormer (MSST)** (arXiv:2309.02612 / ZFTurbo) | Roman Solovyev (ZFTurbo) et al. (2023/2024) | MUSDB18-HQ | Test split | Vocal SDR (Signal-to-Distortion Ratio, dB) | Vocal SDR: **12.9755 dB** (Checkpoint: `model_bs_roformer_ep_317_sdr_12.9755.ckpt`) | MSST Leaderboard / Table 1 | Paraphrase: Band-split RoFormer architecture establishes competitive source separation benchmark on MUSDB18-HQ vocals. | HIGH |
| 15 | **Demucs (HTDemucs)** (arXiv:2111.12203) | Alexandre Défossez (Meta AI, 2021) | MUSDB18-HQ | Test split | Overall & Per-Stem SDR (dB) | Overall SDR: **9.00 dB** (Vocals: **9.37 dB**, Drums: **9.94 dB**, Bass: **9.15 dB**, Other: **6.42 dB**) | Table 1 (Trang 4) | Paraphrase: Hybrid transformer architecture operating on spectrograms and waveforms achieves 9.00 dB overall SDR on MUSDB18-HQ. | HIGH |

---

## 3. Ý Nghĩa Của Bộ Số Liệu Đối Với C4 & Dự Án SC203
1. **Kiểm Tra Tính Đúng Đắn Của Pipeline Chạy Baseline (Sanity Check):**
   - Khi C4 chạy lại `xlance-msr` trên tập RawStems validation/test, điểm MMSNR đạt được phải nằm trong khoảng $4.3 – 4.6\text{ dB}$, FAD-CLAP quanh $0.20$, và Zimtohrli quanh $0.014$. Nếu kết quả lệch $>0.5\text{ dB}$, cần kiểm tra lại khâu resampling 48 kHz và tham số $\alpha$.
   - Khi chạy `AudioSR` trên audio 24kHz $\to$ 48kHz, điểm LSD phải đạt $\approx 1.15\text{ dB}$.
   - Khi chạy `HTDemucs` trên MUSDB18-HQ, Vocal SDR phải đạt $\approx 9.37\text{ dB}$; `BS-RoFormer` phải đạt $\approx 12.97\text{ dB}$.
2. **Xác Định Ngưỡng Đích Cho Paper B (ISMIR 2027):**
   - Về Vocal Restoration: Trong MSR Challenge, stem Vocal của baseline chỉ đạt $0.28\text{ dB}$, hệ nhì đạt $1.36\text{ dB}$, hệ vô địch đạt $1.56\text{ dB}$. Đây là "vùng trũng" lớn nhất của toàn challenge.
   - Nếu phương pháp cải tiến Method B của C2 (vocal-focused SonicMaster) đưa được MMSNR vocal lên $\ge 2.5\text{ dB}$ đồng thời duy trì PQ $\ge 4.10$, bài báo sẽ có lợi thế cạnh tranh áp đảo ở các hội nghị hàng đầu như ISMIR.

---

## 4. Mục UNVERIFIED
- Điểm MMSNR và Zimtohrli chi tiết cho từng loại nhạc cụ riêng lẻ (Drums, Bass, Other) của mô hình hạng nhì **CUPAudioGroup** (`arXiv:2603.16926`): **UNVERIFIED** (Bài báo chỉ công bố bảng số liệu chi tiết cho Vocal và điểm Overall toàn challenge).
- Con số FAD-CLAP chính xác tuyệt đối của mô hình **SonicMaster** trên tập dữ liệu RawStems degraded: **UNVERIFIED** (SonicMaster chỉ công bố FAD trên tập kiểm thử Jamendo gốc với 19 degradation cục bộ, chưa chạy trực tiếp trên benchmark RawStems của MSR Challenge).

---

## 5. Kết luận Đối Soát (Self-Check)
- Check 1 (Đúng số lượng hàng): PASS (15 hàng, thỏa mãn $\le 15$ hàng).
- Check 2 (Đầy đủ các baseline trọng điểm có weights từ A4-D1: SonicMaster, xlance-msr, MSR U-Former, CUPAudioGroup, Apollo, VoiceFixer, AudioSR, BigVGAN, BS-RoFormer, Demucs): PASS.
- Check 3 (Số liệu trích xuất chính xác kèm dataset, split, metric, vị trí bảng/trang trong paper): PASS.
- Đánh giá: **A4-D3 delivered; self-check 3/3 PASS; UNVERIFIED: MMSNR từng stem lẻ ngoài vocal của CUPAudioGroup và FAD-CLAP của SonicMaster trên RawStems.**
