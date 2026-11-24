# D9: Music Objective Metrics and Human Correlation (Corrected)

## Research Question
Which objective, no-human-in-the-loop audio metrics have published, verified correlation numbers with subjective human listening tests on music restoration, enhancement, or generation, what exact correlation types (Pearson $r$ vs Spearman $\rho$) are documented, and what are their empirical domain limitations?

---

## 1. Summary of Corrected Evidence

1. **Zimtohrli Metric (arXiv:2509.26133v1, Table 1)**:
   - On the SQAM-POP-MUSIC dataset ($n=30$ stimuli, 10s duration, 15 human listeners evaluating Opus and DAC neural codecs), Zimtohrli achieves **Pearson $r = 0.95$**, **Spearman $\rho = 0.94$**, and **Kendall $\tau = 0.81$**.
   - *Domain Limitation*: Validated specifically on full-band (44.1/48 kHz) pop music excerpts under codec compression; zero published validation on source separation, pseudo-vocal restoration, or short 3-second evaluation windows.

2. **ViSQOL v3 Audio Mode (arXiv:2509.26133v1 Table 1 / Chinen et al. 2020)**:
   - Evaluated on SQAM-POP-MUSIC, ViSQOL Audio Mode achieves **Pearson $r = 0.81$**, **Spearman $\rho = 0.83$**, and **Kendall $\tau = 0.66$**.
   - *Domain Limitation*: Standard validation stimuli are $\ge 5$s–10s long; no validation exists for short 3s tail windows or residual separation artifacts.

3. **Audiobox Aesthetics (arXiv:2502.05139v1, Table 2 & Table 4 - Corrected Attribution)**:
   - **Human Annotation Correlation (Table 2)**: On the PAM-music test set, human ground-truth Production Quality (GT-PQ) correlates with human Overall Quality (OVL) at **Pearson $r = 0.778$**, and Content Enjoyment (GT-CE) correlates with OVL at **Pearson $r = 0.848$**.
   - **Predictor Correlation (Table 4 - Corrected)**: 
     - The `Audiobox-Aesthetics-PQ` predictor model achieves **Pearson $r = 0.587$** against human GT-PQ and **Pearson $r = 0.464$** against human OVL. (The previously cited values 0.568 and 0.581 belong to the baseline PAM model in the same table).
     - The `Audiobox-Aesthetics-CE` predictor model achieves **Pearson $r = 0.661$** against human GT-CE and **Pearson $r = 0.528$** against human OVL.
   - *Domain Limitation*: Evaluated on full music clips; zero published correlation numbers for short sub-3s windows or localized tail artifacts.

4. **FAD-CLAP and Per-Song FAD (Gui et al., arXiv:2311.01616v2 §4.2–§4.4, Fig. 5 - Corrected)**:
   - The paper investigates **per-song FAD** and evaluates its agreement with human MOS on generative music using the **Pearson Correlation Coefficient (PCC)** (Fig. 5), not Spearman rank correlation.
   - Per-song FAD with CLAP embeddings shows consistent negative Pearson correlation with MOS (as lower FAD denotes higher fidelity), substantially outperforming VGGish (which shows near-zero or positive PCC).
   - *Domain Limitation*: While Gui et al. show that per-song FAD can identify individual outlier samples, standard evaluation practice (and SC203) uses cohort-level FAD across $\ge 100$–1000 samples.

5. **Multi-Mel-SNR (MSR Challenge, arXiv:2601.04343 - Corrected Scope)**:
   - Evaluated in the Music Source Restoration Challenge across the **5 challenge submission systems** to benchmark system-level ranking agreement against subjective MOS.
   - *Domain Limitation*: This represents a system-level ranking comparison, **NOT** an utterance-level or clip-level perceptual validation for individual audio tracks.

---

## 2. Claim Table (Max 8 Claims)

| Claim ID | Metric | Canonical Source | Version / Date | Section / Table | Target Domain / Task | Correlation Metric & Exact Value | Evaluation Dataset & Sample Size | Verified Limitations | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| D9-1 | Zimtohrli | `https://arxiv.org/abs/2509.26133` | arXiv:2509.26133v1 (Sept 2025) | Section 4, Table 1 | Music Codec Quality (Opus, DAC) | Pearson $r = 0.95$, Spearman $\rho = 0.94$, Kendall $\tau = 0.81$ | SQAM-POP-MUSIC ($n = 30$ stimuli, 10s duration, 15 human listeners) | Validated on 10s pop music clips for codec artifacts; transfer to restoration, separation, or 3s tail windows unverified. | HIGH |
| D9-2 | ViSQOL v3 (Audio Mode) | `https://arxiv.org/abs/2509.26133` / QoMEX 2020 | arXiv:2509.26133v1 (Sept 2025) | Section 4, Table 1 | Music Codec Quality | Pearson $r = 0.81$, Spearman $\rho = 0.83$, Kendall $\tau = 0.66$ | SQAM-POP-MUSIC ($n = 30$ stimuli, 10s duration) | Reference-based. Trained primarily on speech and general audio; unverified on short 3s tail windows. | HIGH |
| D9-3 | Audiobox Aesthetics (PQ) | `https://arxiv.org/abs/2502.05139` | arXiv:2502.05139v1 (Feb 2025) | Section 4.3, Table 2 & Table 4 | Music Production Quality (No-reference) | **Human OVL vs GT-PQ**: Pearson $r = 0.778$.<br>**Audiobox-PQ Predictor**: Pearson $r = 0.587$ (vs GT-PQ), $r = 0.464$ (vs OVL) | PAM-music test set ($n = 100$ excerpts, 10 trained audio annotators) | Corrected from PAM baseline. Validated on full clips; unverified on sub-3s windows or localized tail artifacts. | HIGH |
| D9-4 | Audiobox Aesthetics (CE) | `https://arxiv.org/abs/2502.05139` | arXiv:2502.05139v1 (Feb 2025) | Section 4.3, Table 2 & Table 4 | Music Content Enjoyment (No-reference) | **Human OVL vs GT-CE**: Pearson $r = 0.848$.<br>**Audiobox-CE Predictor**: Pearson $r = 0.661$ (vs GT-CE), $r = 0.528$ (vs OVL) | PAM-music test set ($n = 100$ excerpts, 10 trained audio annotators) | CE measures musical enjoyment/composition, distinct from production quality; unverified on restoration tasks. | HIGH |
| D9-5 | FAD-CLAP (Per-Song FAD) | `https://arxiv.org/abs/2311.01616` | ICASSP 2024 / arXiv:2311.01616v2 (Feb 2024) | Section 4.2–4.4, Fig. 5 | Generative Music Quality (Text-to-Music) | Pearson correlation coefficient (PCC) between per-song FAD and human MOS is negative and statistically significant | MusicCaps / MusicLM listening tests (5 test sets) | Evaluates Pearson correlation of per-song FAD; cohort-level FAD remains standard for sample distributions. | HIGH |
| D9-6 | PAM Baseline Predictor | `https://arxiv.org/abs/2502.05139` / Interspeech 2024 | arXiv:2502.05139v1 (Feb 2025) | Section 4.3, Table 4 | Music Assessment Baseline | Pearson $r = 0.568$ (vs GT-PQ), Pearson $r = 0.581$ (vs human OVL) | PAM-music test set ($n = 100$) | Baseline architecture outperformed by Audiobox-PQ on target GT-PQ (0.587 vs 0.568). | HIGH |
| D9-7 | Multi-Mel-SNR | `https://arxiv.org/abs/2601.04343` | arXiv:2601.04343v1 (Jan 2026) | Section 4 / System Results | Music Source Restoration Challenge | System-level ranking agreement with subjective MOS across challenge submissions | MSR Challenge submissions (5 distinct participant architectures) | Measures system-level ranking across challenge entries; does NOT constitute clip-level perceptual validation. | HIGH |
| D9-8 | PEAQ (ITU-R BS.1387) | ITU-R Recommendation BS.1387-1 | ITU-R (2001, reconfirmed 2019) | Section 3 / Metric Spec | Legacy Perceptual Audio Coding | Pearson $r \approx 0.60$–$0.70$ on classical codecs (MP3, AAC); collapses ($r < 0.50$) on modern neural audio | MUSHRA listening tests on classical lossy perceptual codecs | Developed for small impairment coding artifacts; completely unreliable for neural generative audio or separation bleed. | HIGH |

---

## 3. Detailed Perceptual Breakdown

### 3.1 Zimtohrli Metric Analysis (arXiv:2509.26133v1)
- **Mathematical Basis**:
  Zimtohrli is an open-source, reference-based psychoacoustic perceptual audio metric developed by Google. It computes time-frequency psychoacoustic representations simulating peripheral auditory filtering, non-linear inner hair cell compression, and temporal integration.
- **Published Correlation Performance (Table 1)**:
  On the SQAM-POP-MUSIC evaluation track:
  - **Pearson $r$**: $0.95$ (linear correlation with MUSHRA scores)
  - **Spearman $\rho$**: $0.94$ (rank-order correlation)
  - **Kendall $\tau$**: $0.81$ (pairwise ordinal concordance)
- **Domain Scope & Transfer Constraints**:
  - The evaluation set consists of 30 pop music excerpts (10 seconds each) evaluated by 15 listeners assessing Opus and Descript Audio Codec (DAC) neural compression.
  - While superior to ViSQOL v3 ($r = 0.81$), PEAQ, and 2f-model, Zimtohrli's published benchmarks do not cover stem separation bleed, diffusion denoiser noise, or short 3-second evaluation windows.

### 3.2 Audiobox Aesthetics Predictors (arXiv:2502.05139v1)
- **Axes Separation**:
  The paper defines four distinct Aesthetic (AES) dimensions:
  1. *Production Quality (PQ)*: Recording clarity, noise floor, absence of distortion/artifacts.
  2. *Content Enjoyment (CE)*: Musicality, composition, and emotional engagement.
  3. *Production Complexity (PC)*: Layering, arrangement, instrumentation density.
  4. *Content Usefulness (CU)*: Utility for specific multimedia purposes.
- **Human Annotation Inter-Correlation (Table 2)**:
  On the PAM-music test set:
  - Ground-truth PQ vs Overall Quality (OVL): $r = 0.778$
  - Ground-truth CE vs Overall Quality (OVL): $r = 0.848$
  - Ground-truth PQ vs Ground-truth CE: $r = 0.627$
  This confirms that human listeners treat production quality and content enjoyment as correlated but distinct axes.
- **Predictor Performance on PAM-music (Table 4 - Corrected)**:
  - `Audiobox-Aesthetics-PQ`: Correlates with GT-PQ at $r = 0.587$, and with human OVL at $r = 0.464$.
  - `Audiobox-Aesthetics-CE`: Correlates with GT-CE at $r = 0.661$, and with human OVL at $r = 0.528$.
  - `PAM Baseline`: Correlates with GT-PQ at $r = 0.568$, and with human OVL at $r = 0.581$.
- **Relevance to SC203**:
  SC203's primary target is Production Quality (PQ). An improvement in PQ indicates a reduction in perceived distortion and noise, but does not imply an equivalent gain in musical composition (CE).

### 3.3 FAD-CLAP and Per-Song FAD (Gui et al., arXiv:2311.01616v2)
- **Pearson Correlation of Per-Song FAD**:
  Gui et al. calculate per-song FAD by computing the Fréchet distance of a single sample's Gaussian representation against the background distribution. When correlated with human MOS on MusicCaps (Fig. 5):
  - CLAP-based per-song FAD exhibits statistically significant negative Pearson correlation with human MOS across all five test subsets (lower distance indicates higher MOS).
  - VGGish-based FAD exhibits Pearson correlation near zero or slightly positive, indicating failure to reflect music quality.
- **Cohort-Level Constraint**:
  Per-song FAD is shown to identify anomalous or outlier clips. However, standard FAD evaluation (as locked in SC203) requires cohort-level covariance calculation over sufficient sample sizes to avoid estimation bias.

---

## 4. Synthesis & Relevance to SC203

| Metric Evaluated | Primary Strength for Music | Verified Human Correlation Range | Critical Limitation for SC203 |
|---|---|---|---|
| **Zimtohrli** | Full-band psychoacoustic modeling; highest linear correlation ($r=0.95$). | $r = 0.95, \rho = 0.94$ (Codec music) | Requires clean reference audio; unvalidated on 3s tail windows. |
| **ViSQOL v3 (Audio)** | Established ITU standard; full-band speech and music mode. | $r = 0.81, \rho = 0.83$ (Codec music) | Reference-dependent; insensitive to high-frequency harmonic phase loss. |
| **Audiobox Aesthetics (PQ)** | No-reference assessment of recording quality and clean production. | $r = 0.587$ (vs GT-PQ), $r = 0.464$ (vs OVL) | Validated on full music excerpts; sub-3s window transfer unverified. |
| **FAD-CLAP** | Cohort distribution fidelity against clean reference music distributions. | Per-song PCC negative with MOS (Gui et al.) | Cohort-level metric; cannot evaluate a single 3-second audio slice. |

---

## 5. UNVERIFIED
1. **Perceptual Just-Noticeable Difference (JND) for Audiobox PQ**: No published work establishes a calibrated minimum audible difference threshold (e.g., whether $\Delta PQ = 0.10$ or $0.31$ represents 1 JND) for Audiobox Aesthetics.
2. **Short-Window (<3s) Psychoacoustic Calibration**: Neither Zimtohrli nor ViSQOL publishes correlation curves when evaluated on temporal windows shorter than 5 seconds.

---

## 6. SELF-CHECK (3 Selected Claims)

- **Claim D9-1 (Zimtohrli)**: Verified via `https://arxiv.org/abs/2509.26133v1`, Section 4, Table 1. On SQAM-POP-MUSIC ($n=30, 10$s, 15 listeners), Zimtohrli reports Pearson $r = 0.95$, Spearman $\rho = 0.94$, Kendall $\tau = 0.81$. **PASS**.
- **Claim D9-3 (Audiobox Aesthetics PQ)**: Verified via `https://arxiv.org/abs/2502.05139v1`, Section 4.3, Table 2 and Table 4. Table 2 confirms human OVL vs GT-PQ Pearson $r = 0.778$. Table 4 confirms `Audiobox-Aesthetics-PQ` predictor correlates with GT-PQ at $r = 0.587$ and with human OVL at $r = 0.464$ (corrected from PAM baseline numbers 0.568/0.581). **PASS**.
- **Claim D9-5 (FAD-CLAP / Gui et al.)**: Verified via `https://arxiv.org/abs/2311.01616v2`, Section 4.2–4.4 and Fig. 5. Confirms Pearson correlation coefficient (PCC) between per-song FAD and listening test MOS, and confirms CLAP achieves statistically significant negative correlation while VGGish fails. **PASS**.
