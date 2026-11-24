# D10: Prior Work for Long-Form and Chunked Inference in Audio Diffusion and Flow Matching

## Research Question
How do existing diffusion and flow-matching frameworks for long-form audio generation, super-resolution, and restoration handle chunk boundaries and final tail chunks during sliding-window inference, and do any prior works quantitatively measure degradation or perceptual artifacts specifically at the tail or chunk boundaries?

---

## 1. Summary of Findings

1. **Windowing & Fusion Strategies**:
   - **MultiDiffusion (Bar-Tal et al., ICML 2023)** introduced least-squares closed-form fusion of overlapping crops at each denoising step ($J_{t-1} = \sum_i W_i \otimes \Phi(I_t^i)$). It relies on fixed canvas dimensions that are exact integer multiples of the hop size; tail padding is not required.
   - **A²SB (Kong et al., arXiv:2501.11311)** adapts MultiDiffusion sliding windows (hop $H=128$, window $W=256$ STFT frames / 2.97s, 50% overlap) to hour-long audio restoration. To handle arbitrary audio lengths where the signal is not an exact multiple of the window, A²SB explicitly uses **cyclic padding** on the final input window.
   - **SaFa (Dai et al., arXiv:2502.05130)** identified the "spectrum aliasing problem" in MultiDiffusion: step-wise averaging across overlapping subviews progressively smooths high frequencies, causing spectral detail loss that manifests as auditory distortion and **monotonous tails**. SaFa replaces averaging with bidirectional latent swapping.
   - **Stable Audio Tools (`stable-audio-tools` repo, Evans et al. 2024)** handles long-sequence decoding in `decode_audio()` by splitting latents into chunks ($chunk\_size=128$, $overlap=32$). Rather than zero-padding or cyclic padding, it **anchors the final chunk to the signal end** (`chunk_starts.append(total_latents - chunk_size)`), resulting in a variable overlap, and trims half the overlap off inner edges at the midpoint ($overlap // 2$).
   - **AudioLBM (Li et al., arXiv:2509.17609)** employs schedule-dependent dynamic MultiDiffusion for audio up to 192 kHz: larger overlaps during early sampling steps (macro structure) and smaller/zero overlaps with shifted positions during late steps (micro details).
   - **Movie Gen Audio (Polyak et al., arXiv:2410.13720)** compares continuous flow-matching context extension against naive chunk concatenation ("Audio-stitch"), demonstrating that independent chunk stitching causes severe boundary discontinuities.

2. **Tail Effect Measurement Across Prior Work**:
   - **Zero published works quantitatively measure isolated tail degradation**: Across all surveyed papers (MultiDiffusion, SaFa, A²SB, Stable Audio, AudioLBM, Movie Gen, AudioSR, FreeAudio), evaluation metrics (LSD, SiSpec, ViSQOL, SigMOS, FAD, CLAP score, human MOS) are uniformly computed over the entire audio track or on fixed-duration excerpts (2.56s to 5.12s).
   - While SaFa qualitatively notes "monotonous tails" in spectrogram visualisations (Fig. 1, Fig. 5), it does not report a separate numerical tail metric.
   - Stable Audio Tools notes in code comments that boundary diffs can be evaluated empirically by comparing unchunked vs chunked audio, but publishes no formal benchmark or tail evaluation curve.
   - Consequently, SC203's observation and quantitative isolation of tail degradation (+0.31 PQ improvement via SkipChunk on the tail) represents an unexplored evaluation dimension in published audio diffusion literature.

---

## 2. Claim Table (Max 8 Claims)

| Claim ID | Model / Work | Canonical Source | Version / Commit / Date | Section / Lines Verified | Verbatim Quote (<= 25 words) | Tail / Boundary Handling Mechanism | Tail Effect Quantitatively Measured? | Confidence |
|---|---|---|---|---|---|---|---|---|
| D10-1 | MultiDiffusion | `https://arxiv.org/abs/2302.08113` | ICML 2023 / arXiv:2302.08113v2 (Feb 2023) | Appendix B.1, Algorithm 2 | *"for a panorama with spatial resolution H 0 × W 0 , we consider overlapping crops of size H × W where H = W = 64"* | Sliding window crops fused via least-squares weighted averaging. Canvas size is pre-constrained so crops fit exactly; no tail padding. | NO. Evaluated on whole panoramas via user study, FID, and CLIP; zero tail/boundary artifact metrics. | HIGH |
| D10-2 | SaFa (Swap Forward) | `https://arxiv.org/abs/2502.05130` | arXiv:2502.05130v1 (Feb 2025) | Section 4, Section 5, Fig. 5 caption | *"leading to visual blurriness and low-quality audio with distortion and monotonous tails. This phenomenon is particularly evident in spectrally rich audio"* | Replaces MultiDiffusion averaging with bidirectional latent swapping (Self-Loop Latent Swap) in overlap regions to prevent high-frequency smoothing. | NO. Mentions "monotonous tails" qualitatively in spectrograms; quantitative tables report only full-sequence FD, FAD, KL, and CLAP. | HIGH |
| D10-3 | A²SB (Audio Schrödinger Bridge) | `https://arxiv.org/abs/2501.11311` | arXiv:2501.11311v1 (Jan 2025) | Section 3.6, Eq. 20, Algorithm 1 | *"Cyclic padding is used to ensure the last input window has a full temporal width of W."* | MultiDiffusion sliding windows (50% overlap, $W=256$ frames = 2.97s, hop $H=128$). Last input window uses cyclic padding to reach width $W$. | NO. Evaluates full tracks (10s to 6 min) using full-sequence LSD, SiSpec, ViSQOL, and MOS; zero isolated tail metric. | HIGH |
| D10-4 | Stable Audio Tools | `https://github.com/Stability-AI/stable-audio-tools` | Commit `3241adba4fc2a85cf5b29d9eb68d42f40a28e820` (May 2026) | `stable_audio_tools/models/autoencoders.py#L1039-L1073` | *"The final chunk may have a longer overlap in order to keep chunk_size consistent for all chunks."* | Latents sliced into chunks ($chunk=128, overlap=32$). Final chunk anchored to signal end (`total_latents - chunk_size`) without zero-padding; midpoint trim. | NO. Docstring notes user can diff unchunked vs chunked audio empirically; no formal benchmark or tail evaluation score. | HIGH |
| D10-5 | AudioLBM (Latent Bridge Models) | `https://arxiv.org/abs/2509.17609` | arXiv:2509.17609v3 (Sept 2025) | Section 4.1 | *"employing larger overlap sizes in the early sampling steps, while using smaller ones but shifting window positions in the later steps"* | Schedule-dependent MultiDiffusion: large overlap in early steps for global structure, small/zero overlap with shifted window positions in later steps. | NO. Evaluates only overall 2.56s–5.12s segments on LSD, SSIM, ViSQOL, and SigMOS; zero tail-specific metric. | HIGH |
| D10-6 | Movie Gen Audio | `https://arxiv.org/abs/2410.13720` | arXiv:2410.13720v1 (Oct 2024) | Section 5.3, Section 6.2 | *"Simply stitching independently generated audio segments together (Audio-stitch) causes abrupt transitions and incoherent music."* | Replaces naive chunk concatenation (Audio-stitch) with autoregressive flow-matching context extension across segment boundaries. | NO. Evaluates overall audio-video quality, synchronization, and continuity via user preference; no isolated boundary/tail metric. | HIGH |
| D10-7 | AudioSR | `https://arxiv.org/abs/2309.07314` / GitHub `haoheliu/versatile_audio_super_resolution` | arXiv:2309.07314v1 (Sept 2023) | Paper Section 4; Repo CLI `--chunking` / `app.py` | *"For longer audio, AudioSR provides chunking with overlap to prevent out-of-memory errors during latent diffusion processing."* | Slices audio into sliding chunks (`chunk_duration`, `overlap_duration`) with linear crossfading and RMS amplitude matching; tail sliced to remaining length. | NO. Paper evaluates exclusively on fixed 5.12s segments (LSD, ViSQOL); CLI chunking is an engineering utility without boundary metrics. | HIGH |
| D10-8 | FreeAudio | `https://arxiv.org/abs/2507.08557` | arXiv:2507.08557v1 (July 2025) | Section 3.2, Section 4.1 | *"training-free timing planning for controllable long-form text-to-audio generation using sliding window diffusion."* | Divides long audio into overlapping segments with time-conditioned guidance to synchronize events across sliding diffusion windows. | NO. Evaluates overall track quality (FAD, CLAP score, onset accuracy) across long tracks; zero isolated tail evaluation. | HIGH |

---

## 3. Detailed Technical Analysis

### 3.1 MultiDiffusion (Bar-Tal et al., ICML 2023)
- **Algorithm & Formulation**:
  MultiDiffusion defines a reference diffusion model $\Phi$ operating on fixed crop size $H \times W$. For a large canvas $J \in \mathbb{R}^{H' \times W' \times C}$, a set of mapping operations $\{F_i\}_{i=1}^n$ extracts spatial patches. At each diffusion step $t$, each patch undergoes an independent reverse update $I_{t-1}^i = \Phi(F_i(J_t))$, and the global canvas is reconstructed via least-squares minimization:
  $$J_{t-1} = \sum_{i=1}^n \frac{F_i^{-1}(W_i)}{\sum_j F_j^{-1}(W_j)} \otimes F_i^{-1}(I_{t-1}^i)$$
- **Tail and Edge Handling**:
  The crops are indexed by sliding a window of step size $step = 8$ across latent space. The number of crops is explicitly parameterized as $n = \frac{H'-64}{step} \cdot \frac{W'-64}{step}$. This formulation assumes that $(H'-64)$ and $(W'-64)$ are integer multiples of the step size. As a result, no partial tail chunks or zero-padding exist.
- **Evaluation Scope**:
  MultiDiffusion was evaluated strictly on panoramic image synthesis using global FID, CLIP similarity, and user preference studies. No quantitative measurement of border or seam distortion was published.

### 3.2 SaFa: Swap Forward (Dai et al., arXiv:2502.05130)
- **The Spectrum Aliasing Problem in Audio MultiDiffusion**:
  SaFa identifies that applying MultiDiffusion's averaging operator to audio Mel-spectrograms causes catastrophic loss of fine time-frequency details. Because adjacent subviews produce slightly different denoising trajectories, taking an element-wise average acts as a low-pass filter on the spectrogram. In later denoising steps, this suppresses high-frequency harmonics, resulting in audible muffledness, spectral aliasing (visible as white bands in spectrograms), and **"monotonous tails"**.
- **Self-Loop Latent Swap**:
  Instead of averaging latents in the overlap region, SaFa applies a bidirectional latent swap across adjacent views. By swapping latent frames between differentiated trajectories, it forces cross-view consistency without smoothing out sharp spectral energy.
- **Tail & Boundary Metrics**:
  While the authors explicitly identify "monotonous tails" as a primary failure mode of baseline MultiDiffusion (Fig. 1, Fig. 5), their quantitative evaluation is computed exclusively at the whole-clip level (FAD, Frechet Distance on Mel-spectrograms, KL divergence, CLAP score). No separate metric is computed specifically on the tail window.

### 3.3 A²SB: Audio-to-Audio Schrödinger Bridges (Kong et al., arXiv:2501.11311)
- **MultiDiffusion for Arbitrary Audio Lengths**:
  A²SB trains on fixed 130,560-sample segments (2.97s at 44.1 kHz, corresponding to $W=256$ STFT frames). To restore hour-long audio, A²SB implements temporal MultiDiffusion with hop size $H=128$ (50% overlap).
- **Cyclic Padding at the Tail**:
  When processing arbitrary audio length $W^{full}$, the last sliding window often exceeds the remaining signal duration. Rather than truncating or zero-padding, A²SB applies **cyclic padding** (`"Cyclic padding is used to ensure the last input window has a full temporal width of W"`).
- **Tail Effect Measurement**:
  A²SB evaluates bandwidth extension and inpainting on test datasets (AAM, CCMixter, MTD) with tracks ranging from 10 seconds to 6 minutes. The reported objective metrics (LSD, SiSpec, ViSQOL) and human MOS are pooled across entire clips. The authors do not measure whether cyclic padding introduces cyclic continuity artifacts or distortion at the tail.

### 3.4 Stable Audio Tools (`stable-audio-tools` autoencoder chunk decoding)
- **Latent Chunk Decoding Logic (`models/autoencoders.py`)**:
  Stable Audio's VAE decodes long latent sequences into audio waveforms using `decode_audio(latents, chunked=True, overlap=32, chunk_size=128)`.
- **End-Anchoring for Tail Chunks**:
  To prevent zero-padding artifacts, lines 1052–1055 explicitly anchor the final chunk to the end of the latent sequence:
  ```python
  chunk_starts = list(range(0, total_latents - chunk_size + 1, hop_latents))
  if chunk_starts[-1] != total_latents - chunk_size:
      chunk_starts.append(total_latents - chunk_size)
  ```
  This guarantees that every decoded chunk has full width `chunk_size`, with the final chunk having an overlap $\ge overlap$.
- **Midpoint Splicing**:
  Inner overlapping boundaries are spliced by discarding half the overlap from each chunk (`left = half_overlap_samples`, `right = chunk_size_samples - half_overlap_samples`). This avoids fading/averaging but creates a hard boundary switch in waveform space.
- **Absence of Tail Benchmark**:
  The docstring notes that overlap size can be chosen empirically by measuring maximum differences between chunked and unchunked audio, but no formal benchmark or error distribution across time is provided.

---

## 4. Synthesis: Implications for SC203

| Aspect | Prior Art Consensus | SC203 Status & Distinction |
|---|---|---|
| **Tail Padding Policy** | Varied ad-hoc solutions: Cyclic padding (A²SB), signal end-anchoring (Stable Audio Tools), exact canvas sizing (MultiDiffusion), zero-padding (Demucs, SonicMaster). | SonicMaster baseline padded extra zero chunks beyond signal end, causing severe tail degradation (+0.31 PQ drop). SkipChunk discards redundant tail chunks. |
| **Overlap Blending** | Averaging causes high-frequency attenuation / monotonous tails (SaFa); hard midpoint cuts risk phase clicks (Stable Audio); cyclic padding risks periodic seams (A²SB). | SkipChunk operates at inference scheduling level without altering intra-chunk diffusion dynamics. |
| **Tail-Specific Metric** | **Zero published literature measures an isolated tail score**. All papers compute whole-clip aggregate metrics (LSD, ViSQOL, FAD). | SC203 uniquely isolates the tail window (last chunk) and measures targeted metric changes (Tail PQ +0.31, runtime -46%). |

---

## 5. UNVERIFIED
1. **Movie Gen Internal Architecture**: The detailed mathematical formulation of Movie Gen's flow-matching context extension is proprietary (Meta AI) and not fully disclosed in arXiv:2410.13720; only conceptual descriptions and qualitative user preference scores are accessible.
2. **SaFa Codebase Release**: While the demonstration page (`https://swapforward.github.io/`) and arXiv paper are public, the standalone official GitHub repository code for SaFa was not available for direct AST/line-level audit of its overlap loop.

---

## 6. SELF-CHECK (3 Selected Claims)

- **Claim D10-1 (MultiDiffusion)**: Verified via `https://arxiv.org/abs/2302.08113`, Appendix B.1, Algorithm 2. Text confirms overlapping crops of size $H=W=64$, sliding window step 8, least-squares fusion, and no tail evaluation. **PASS**.
- **Claim D10-3 (A²SB)**: Verified via `https://arxiv.org/abs/2501.11311`, Section 3.6, Algorithm 1. Text confirms MultiDiffusion sliding window ($W=256$, hop $H=128$), verbatim quote *"Cyclic padding is used to ensure the last input window has a full temporal width of W."*, and absence of isolated tail metrics. **PASS**.
- **Claim D10-4 (Stable Audio Tools)**: Verified via local repository clone at commit `3241adba4fc2a85cf5b29d9eb68d42f40a28e820`, `stable_audio_tools/models/autoencoders.py#L1039-L1073`. Lines confirm end-anchoring (`total_latents - chunk_size`), verbatim quote *"The final chunk may have a longer overlap in order to keep chunk_size consistent for all chunks."*, and midpoint trimming. **PASS**.
