# D10: Prior Work for Long-Form and Chunked Inference in Audio Diffusion and Flow Matching (Corrected)

## Research Question
How do existing diffusion and flow-matching frameworks for long-form audio generation, super-resolution, and restoration handle chunk boundaries, overlap blending, and final tail chunks during sliding-window inference, and how do their evaluation protocols (sub-window averaging, cross-view coherence, whole-sequence metrics) compare to isolating the final redundant chunk boundary?

---

## 1. Summary of Corrected Evidence

1. **Windowing, Latent Fusion, and Stopping Policies**:
   - **MultiDiffusion (Bar-Tal et al., ICML 2023 / arXiv:2302.08113v2)**: Fuses overlapping crops at each reverse step via least-squares weighted averaging ($J_{t-1} = \sum_i W_i \otimes \Phi(I_t^i)$). It pre-selects canvas dimensions as integer multiples of the step size, avoiding partial tail chunks in the reported setup.
   - **A²SB (Kong et al., arXiv:2501.11311v1)**: Implements MultiDiffusion sliding windows ($W=256$ frames = 2.97s, hop $H=128$, 50% overlap) for hour-long audio restoration. For arbitrary input lengths not matching integer multiples of $W$, A²SB explicitly uses **cyclic padding** on the final input window.
   - **SaFa / Swap Forward (Dai et al., arXiv:2502.05130v1)**: Examines how MultiDiffusion averaging across overlapping subviews smooths high frequencies. SaFa replaces averaging with bidirectional latent swapping (Self-Loop Latent Swap) and Reference-Guided Latent Swap.
     - *Distinction*: SaFa's discussion of "monotonous tails" refers to *acoustic decay tails* (blurred harmonic decay and sustain in spectrograms caused by low-pass averaging), **not** the *final redundant input chunk* of SC203's inference loop.
   - **Stable Audio Tools (`autoencoders.py@3241adba`, Evans et al. 2024)**: Within the `decode_audio` chunking helper (lines 1032–1074), latents are partitioned into chunks ($chunk\_size=128, overlap=32$). Rather than zero-padding, the helper **anchors the final chunk to the signal end** (`chunk_starts.append(total_latents - chunk_size)`), producing a longer final overlap, and trims half the overlap off inner edges at the midpoint ($overlap // 2$). This implementation applies specifically to the `decode_audio` helper, not necessarily all generation pipelines in the repository.
   - **FreeAudio (Jiang et al., arXiv:2507.08557v1)**: In §3.2, FreeAudio applies Contextual Latent Composition across overlapping segments with an overlap margin of $\epsilon$ seconds, using midpoint cutting ($\epsilon/2$ from adjacent blocks) and Contextual Cut-and-Concatenate to assemble the output waveform.
   - **AudioLBM (Li et al., arXiv:2509.17609v3)**: Employs schedule-dependent MultiDiffusion with larger overlaps during early sampling steps (structural layout) and reduced/zero overlaps with shifted positions during late steps.
   - **Movie Gen Audio (Polyak et al., arXiv:2410.13720v1)**: Evaluates autoregressive flow-matching audio context extension against naive chunk concatenation ("Audio-stitch"), demonstrating that independent chunk stitching causes boundary clicks and discontinuous musical flow.

2. **Evaluation Protocols Across Prior Art**:
   - **Whole-Sequence and Sub-Window Aggregation**: Prior works evaluate long-form audio through overall metrics aggregated across whole sequences (e.g., A²SB evaluates LSD, SiSpec, and ViSQOL on full 10s–6min clips; Movie Gen evaluates human preference across complete scenes).
   - **Sub-Window Crops and Fusion**: FreeAudio (§4.2) extracts three 10-second crops from the beginning, middle, and end of long-form audio, computing an averaged CLAP score, and includes subjective evaluations of temporal coherence across segments.
   - **Cross-View Coherence Metrics**: SaFa (Table 2, App. B) crops 10-second clips from sliding windows (overlap rate 0.2) to evaluate **Intra-LPIPS** (on Mel-spectrograms) and **Intra-CLAP** (cosine similarity of audio CLAP embeddings), measuring cross-view coherence across adjacent sliding windows.
   - **Search Scope Observation**: Within the specific sections and papers opened in this audit, evaluation metrics target whole-sequence fidelity, sub-window averages, or cross-window coherence. No isolated scalar metric specifically isolating performance degradation at the boundary of a *final redundant zero-padded input chunk* was observed in these reviewed sections. This represents a characteristic of the audited literature sample, not an exhaustive proof of absence across all published works.

---

## 2. Claim Table (Max 8 Claims)

| Claim ID | Model / Work | Canonical Source | Version / Commit / Date | Section / Lines Verified | Verbatim Quote (<= 25 words) | Tail / Boundary Handling Mechanism | Evaluation Methodology & Scope | Confidence |
|---|---|---|---|---|---|---|---|---|
| D10-1 | MultiDiffusion | `https://arxiv.org/abs/2302.08113` | ICML 2023 / arXiv:2302.08113v2 | Appendix B.1, Algorithm 2 | *"for a panorama with spatial resolution H 0 × W 0 , we consider overlapping crops of size H × W where H = W = 64"* | Sliding window crops fused via least-squares weighted averaging. Canvas size pre-constrained to multiples of step size; no tail padding. | Evaluated on full panoramic images via user study, FID, and CLIP similarity; whole-canvas aggregate metrics. | HIGH |
| D10-2 | SaFa (Swap Forward) | `https://arxiv.org/abs/2502.05130` | arXiv:2502.05130v1 (Feb 2025) | Section 2.1–2.3, Section 3.2, Table 2, App. B | *"leading to visual blurriness and low-quality audio with distortion and monotonous tails. This phenomenon is particularly evident in spectrally rich audio"* | Replaces MultiDiffusion averaging with bidirectional latent swap in overlap regions. "Monotonous tails" denotes blurred acoustic decay/reverb tails. | Evaluates 10s window crops averaged on FD, FAD, KL; reports Intra-LPIPS and Intra-CLAP for cross-view coherence. | HIGH |
| D10-3 | A²SB (Audio Schrödinger Bridge) | `https://arxiv.org/abs/2501.11311` | arXiv:2501.11311v1 (Jan 2025) | Section 3.6, Eq. 20, Algorithm 1 | *"Cyclic padding is used to ensure the last input window has a full temporal width of W."* | MultiDiffusion sliding windows (50% overlap, $W=256$, hop $H=128$). Last input window uses cyclic padding to reach full width $W$. | Evaluates 10s to 6-minute tracks using full-sequence LSD, SiSpec, ViSQOL, and human MOS; whole-clip metrics. | HIGH |
| D10-4 | Stable Audio Tools | `https://github.com/Stability-AI/stable-audio-tools` | Commit `3241adba4fc2a85cf5b29d9eb68d42f40a28e820` | `stable_audio_tools/models/autoencoders.py#L1039-L1073` | *"The final chunk may have a longer overlap in order to keep chunk_size consistent for all chunks."* | In `decode_audio` helper, anchors final chunk to `total_latents - chunk_size` without zero-padding; midpoint trimming ($overlap // 2$). | Scope restricted to `decode_audio` chunking helper. Docstring notes empirical diffing; no formal benchmark table in code. | HIGH |
| D10-5 | AudioLBM (Latent Bridge Models) | `https://arxiv.org/abs/2509.17609` | arXiv:2509.17609v3 (Sept 2025) | Section 4.1 | *"employing larger overlap sizes in the early sampling steps, while using smaller ones but shifting window positions in the later steps"* | Schedule-dependent MultiDiffusion: larger overlaps in early steps, smaller/zero overlaps with shifted window positions in later steps. | Evaluates 2.56s–5.12s audio excerpts using LSD, SSIM, ViSQOL, and SigMOS; whole-excerpt evaluation. | HIGH |
| D10-6 | Movie Gen Audio | `https://arxiv.org/abs/2410.13720` | arXiv:2410.13720v1 (Oct 2024) | Section 5.3, Section 6.2 | *"Simply stitching independently generated audio segments together (Audio-stitch) causes abrupt transitions and incoherent music."* | Replaces naive chunk concatenation ("Audio-stitch") with autoregressive flow-matching context extension across segment boundaries. | Evaluates full video clips using human preference studies (continuity, sync) and automated metrics; whole-scene scope. | HIGH |
| D10-7 | AudioSR | `https://arxiv.org/abs/2309.07314` / GitHub `haoheliu/versatile_audio_super_resolution` | arXiv:2309.07314v1 (Sept 2023) | Paper Section 4; CLI `--chunking` / `app.py` | *"For longer audio, AudioSR provides chunking with overlap to prevent out-of-memory errors during latent diffusion processing."* | Sliding window chunks (`chunk_duration`, `overlap_duration`) with linear crossfading and RMS amplitude matching; tail sliced to remaining length. | Paper evaluates exclusively on fixed 5.12s segments (LSD, ViSQOL); CLI chunking is an engineering utility without boundary metrics. | HIGH |
| D10-8 | FreeAudio | `https://arxiv.org/abs/2507.08557` | arXiv:2507.08557v1 (July 2025) | Section 3.2, Section 4.2, Appendix B | *"Finally, decoded segments are trimmed and concatenated to produce long-form audio outputs."* | Contextual Latent Composition over overlapping segments ($\epsilon$ overlap margin) with midpoint trimming and waveform concatenation. | Evaluates three 10s crops (start/mid/end) for fused CLAP; measures Intra-LPIPS, Intra-CLAP, and subjective temporal coherence. | HIGH |

---

## 3. Detailed Technical Analysis

### 3.1 MultiDiffusion (Bar-Tal et al., ICML 2023)
- **Formulation**:
  MultiDiffusion formulates global generation as a least-squares quadratic optimization over overlapping crops $\{F_i(J_t)\}_{i=1}^n$ at each diffusion step $t$:
  $$J_{t-1} = \sum_{i=1}^n \frac{F_i^{-1}(W_i)}{\sum_j F_j^{-1}(W_j)} \otimes F_i^{-1}(\Phi(F_i(J_t)))$$
- **Boundary Handling**:
  The number of crops is explicitly parameterized as $n = \frac{H'-64}{step} \cdot \frac{W'-64}{step}$ with $step=8$ in latent space. The canvas resolution is pre-selected to be an integer multiple of the step, so no partial tail window or zero-padding is introduced.
- **Evaluation**:
  Evaluation is conducted on complete panoramic images using FID, CLIP similarity, and human preference studies.

### 3.2 SaFa: Swap Forward (Dai et al., arXiv:2502.05130v1)
- **Problem Formulation (§2.1–2.3, §3.2)**:
  SaFa identifies that element-wise averaging across overlapping subviews acts as a progressive low-pass filter on Mel-spectrograms, smoothing out high frequencies. This causes spectral aliasing and **"monotonous tails"** (acoustic decay and sustain portions of instruments losing harmonic texture).
- **Distinction from SC203**:
  SaFa's "monotonous tails" refers to the *acoustic timbre of sustained sounds and reverb tails* degraded by averaging. In contrast, SC203 investigates the *stopping policy of the inference loop* (whether an extra zero-padded input chunk past the signal end degrades the tail of the audio).
- **Cross-View Evaluation (Table 2, App. B)**:
  SaFa evaluates generation quality by taking 10-second crops from the sliding window operation (overlap rate 0.2) to compute FD, FAD, and KL. In addition, it introduces:
  - **Intra-LPIPS**: Measures spectral perceptual distance across overlapping subviews.
  - **Intra-CLAP**: Measures cosine similarity of CLAP embeddings between different views to quantify cross-view semantic consistency.

### 3.3 A²SB: Audio Schrödinger Bridge (Kong et al., arXiv:2501.11311v1)
- **Temporal MultiDiffusion (§3.6, Eq. 20)**:
  A²SB applies sliding windows along the audio time axis with $W=256$ STFT frames (2.97s at 44.1 kHz) and hop $H=128$ (50% overlap).
- **Cyclic Padding Policy**:
  To ensure the final window matches width $W$ when the total length is not an exact multiple, A²SB employs **cyclic padding** (`"Cyclic padding is used to ensure the last input window has a full temporal width of W"`).
- **Evaluation**:
  Evaluates whole audio tracks (10s to 6 min) using LSD, SiSpec, ViSQOL, and human MOS across full clips.

### 3.4 Stable Audio Tools (`models/autoencoders.py#L1032-L1074`)
- **Exact Slicing Logic in `decode_audio`**:
  ```python
  chunk_starts = list(range(0, total_latents - chunk_size + 1, hop_latents))
  if chunk_starts[-1] != total_latents - chunk_size:
      chunk_starts.append(total_latents - chunk_size)
  ```
- **Midpoint Splicing**:
  Inner overlapping boundaries are trimmed at the midpoint (`half_overlap_samples = (overlap // 2) * samples_per_latent`).
- **Scope & Limitations**:
  This logic belongs to the `decode_audio` chunked helper function in `DiffusionAutoencoder` / `AudioAutoencoder`. It does not necessarily describe all pipelines in the repository, and the code comment regarding empirical diffing does not preclude formal evaluations in external benchmarks.

### 3.5 FreeAudio (Jiang et al., arXiv:2507.08557v1)
- **Contextual Latent Composition (§3.2)**:
  Partitions long audio into overlapping segments of length $M_{max}$ with an overlap margin of $\epsilon$ seconds. For latent segment $b_i$, the overlap with $b_{i-1}$ retains the first $\epsilon/2$ from $b_i$ and the last $\epsilon/2$ from $b_{i-1}$.
- **Evaluation Protocol (§4.2, App. B)**:
  - Extracts three 10-second crops from the beginning, middle, and end of the audio to compute an averaged CLAP score for long-form synthesis.
  - Measures cross-view coherence via Intra-LPIPS and Intra-CLAP.
  - Human listening tests evaluate three explicit dimensions: overall audio quality, temporal coherence across segments, and timing alignment.
  - No dedicated scalar metric for the isolated final tail boundary was observed in the audited text.

---

## 4. Synthesis: Implications for SC203

| Aspect | Prior Art Consensus | SC203 Status & Distinction |
|---|---|---|
| **Loop Stopping Policy** | Varied ad-hoc tail treatments: Cyclic padding (A²SB), signal end-anchoring (Stable Audio Tools helper), pre-calculated canvas sizing (MultiDiffusion), zero-padding (Demucs, SonicMaster). | SonicMaster baseline padded extra zero chunks beyond signal end. SkipChunk enforces an exact stopping condition, avoiding redundant zero-padded chunks. |
| **Overlap Blending vs. Stopping** | SaFa addresses high-frequency attenuation from averaging; FreeAudio and Stable Audio use midpoint cut-and-splice. | SkipChunk operates strictly on chunk scheduling and stopping policy, independent of intra-chunk blending. |
| **Evaluation Focus** | Evaluates whole tracks, sub-window crops (start/mid/end in FreeAudio), or cross-view coherence (Intra-CLAP/Intra-LPIPS in SaFa/FreeAudio). | SC203 evaluates the paired effect of the final redundant chunk specifically at the tail window (+0.31 PQ improvement, runtime -46%). |

---

## 5. UNVERIFIED
1. **Exhaustive Literature Scope**: While no dedicated metric specifically for the final redundant input chunk boundary was observed in the reviewed sections of MultiDiffusion, SaFa, A²SB, Stable Audio, AudioLBM, Movie Gen, AudioSR, and FreeAudio, this audit does not exhaust all published audio diffusion literature.
2. **Movie Gen Internal Mathematical Weights**: The exact implementation details of Movie Gen's context extension are proprietary to Meta AI and not fully detailed in arXiv:2410.13720.

---

## 6. SELF-CHECK (3 Selected Claims)

- **Claim D10-8 (FreeAudio)**: Verified via `https://arxiv.org/abs/2507.08557v1`, Section 3.2, Section 4.2, Appendix B. Confirms Contextual Latent Composition over overlapping segments, midpoint trimming ($\epsilon/2$), evaluation using three 10s crops (start/mid/end) for fused CLAP, Intra-LPIPS/Intra-CLAP, and subjective temporal coherence across segments. **PASS**.
- **Claim D10-2 (SaFa)**: Verified via `https://arxiv.org/abs/2502.05130v1`, Section 2.1–2.3, Section 3.2, Table 2, Appendix B. Text confirms "monotonous tails" describes acoustic decay/reverb tails degraded by MultiDiffusion averaging (distinct from SC203 redundant input chunks), and confirms evaluation uses 10s window crops with Intra-LPIPS and Intra-CLAP for cross-view coherence. **PASS**.
- **Claim D10-4 (Stable Audio Tools)**: Verified via `stable_audio_tools/models/autoencoders.py#L1039-L1073` at commit `3241adba4fc2a85cf5b29d9eb68d42f40a28e820`. Confirms end-anchoring (`total_latents - chunk_size`) and midpoint trimming, with scope explicitly restricted to the `decode_audio` chunking helper. **PASS**.
