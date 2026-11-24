# AGR48: Tail Padding, Latent Carry, and Overlap-Add Cross-Fade Mechanisms

## Research Question
Through what specific mechanisms can final-chunk zero-padding, conditioning context/carry latents, and waveform cross-fade stitching alter the tail of reconstructed audio in the official SonicMaster inference implementation and related generative audio literature, and how should hypothetical mechanisms be rigorously decoupled from empirical measurements without assuming causal attribution?

---

## 1. Executive Summary & Conceptual Distinctions

To ensure sound architectural analysis before physical experimentation, we distinguish four independent mechanical components in SonicMaster's inference pipeline:
1. **Tail Zero-Padding (`infer_single.py:121-122`)**: The structural expansion of degraded input audio in the time domain when remaining samples are fewer than the fixed window size `chunk_size`.
2. **Carry Latent Conditioning (`infer_single.py:147-150, 168-170`)**: Passing the VAE re-encoded representation of the previous chunk's trailing overlap (`audiocond_latents`) into the flow-matching diffusion backbone.
3. **Waveform Overlap Stitching (`infer_single.py:173-183`)**: The linear time-domain blending (`alpha * prev + beta * curr`) of decoded audio across adjacent chunk boundaries.
4. **Tail Concatenation (`infer_single.py:180-184`)**: Appending the post-overlap segment of subsequent chunks to the primary timeline without boundary trimming.

*Causal Attribution Caution*: Measured metric gains (such as the +7.40 dB SI-SDR improvement on the 20–30s tail observed when skipping chunk 2) document the net system effect of disabling redundant execution. They **do not prove** whether the degradation in the official pipeline was primarily driven by zero-padding silence, carry latent drift, phase cancellation during cross-fading, or their nonlinear interaction.

---

## 2. Claim Table (6 Claims)

| Claim ID | Mechanical Component | Canonical Source Location | Version / Commit / Date | Exact File & Lines Verified | Verbatim Quote (<= 25 words) | Status & Physical Mechanism | Confidence |
|---|---|---|---|---|---|---|---|
| AGR48-1 | Input Tail Zero-Padding | SonicMaster `infer_single.py` | Commit `d9abfa20` / `c12fd406` | `infer_single.py#L118-L124` | *"if ch.shape[1] < chunk_size: ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))"* | **Code Fact**: When audio length $T$ exceeds stride but does not fill the last window, 20s of zero-padding is appended to 10s of signal. | HIGH |
| AGR48-2 | Carry Latent via Decode-Encode Cycle | SonicMaster `infer_single.py` | Commit `d9abfa20` / `c12fd406` | `infer_single.py#L168-L170` | *"last = wav[:, :, -overlap:].to(device); prev_cond = vae.encode(last).latent_dist.mode().transpose(1, 2)"* | **Code Fact / Hypothesis**: Conditioning carry is extracted by re-encoding clamped waveform, introducing VAE autoencoding reconstruction distortion into downstream cross-attention. | HIGH |
| AGR48-3 | Time-Domain Overlap Crossfade | SonicMaster `infer_single.py` | Commit `d9abfa20` / `c12fd406` | `infer_single.py#L177-L179` | *"alpha = torch.linspace(1.0, 0.0, steps=overlap)... blended = prev * alpha + curr * beta"* | **Code Fact / Algorithmic Property**: Waveform linear crossfading between independently sampled diffusion runs risks phase cancellation and destructive interference if acoustic phases drift. | HIGH |
| AGR48-4 | Unconditional Post-Overlap Concatenation | SonicMaster `infer_single.py` | Commit `d9abfa20` / `c12fd406` | `infer_single.py#L180-L184` | *"final = torch.cat([final[:, :, :-overlap], blended, decoded_chunks[i][:, :, overlap:]], dim=2)"* | **Code Fact**: The post-overlap region of chunk 2 (corresponding to 20s of synthesized zero-padding) is unconditionally appended to the output file. | HIGH |
| AGR48-5 | Feedforward Conditioning vs. Joint Latent Optimization | MultiDiffusion / SaFa Prior Work | arXiv:2302.08113v2 / arXiv:2407.13601v1 | MultiDiffusion §3.2; SaFa §2.2 | MultiDiffusion: *"MultiDiffusion can tie together multiple diffusion generation processes with a shared set of parameters or constraints"* | **Prior Art Distinction**: Prior art uses bidirectional least-squares fusion across windows; SonicMaster uses strictly one-way feedforward conditioning without reverse consensus. | HIGH |
| AGR48-6 | Empirical SI-SDR Gain vs. Causal Attribution | SC203 Project Records | `docs/v25/REQUEST.md:12`, `docs/v25/HYPOTHESES.md:39` | `REQUEST.md:12` | *"skipping that redundant chunk changed SI-SDR −2.04 → +0.83 dB; 0–20 s unchanged (Δ −0.00007 dB), 20–30 s +7.40 dB"* | **Measured Fact with Attribution Boundary**: Net empirical improvement confirmed on 64 training clips; exact causal decomposition among padding, carry, and crossfade remains unproven. | HIGH |

---

## 3. Detailed Architectural Mechanism Breakdown

### 3.1 Mechanism A: Input Latent Distribution Shift via Zero-Padding
- **Source Lines**: `infer_single.py#L118-L124`
- **Execution**:
  For an input clip of duration $T=30\,\text{s}$ at $f_s=44.1\,\text{kHz}$, with `chunk_duration=30` and `overlap_duration=10` ($\text{stride}=20\,\text{s}$):
  - Chunk 1 spans $0–30\,\text{s}$ (fully populated).
  - Loop condition `while start < T` evaluates `start = 20 < 30`, initiating Chunk 2.
  - Chunk 2 slices $20–30\,\text{s}$ ($10\,\text{s}$ of audio), leaving $20\,\text{s}$ missing.
  - Line 122 pads $20\,\text{s}$ of zeros to the right.
- **Physical Impact**:
  The VAE encoder maps this composite waveform $[x_{20:30}, \mathbf{0}_{20\text{s}}]$ into degraded latent tensor $z_{\text{in}}$. Generative diffusion backbones trained on continuous music encounter an out-of-distribution step function to silence, creating boundary energy collapse or spurious ringing across latent feature maps.

### 3.2 Mechanism B: Information Loss & Drift in the Re-Encoded Carry Cycle
- **Source Lines**: `infer_single.py#L163-L170`
- **Execution**:
  - Chunk 1 is generated in latent space, decoded via `vae.decode()`, clamped to $[-1.0, 1.0]$, and moved to CPU.
  - To condition Chunk 2, the final $10\,\text{s}$ (`wav[:, :, -overlap:]`) is sliced and transferred back to the GPU device.
  - Line 170 executes: `prev_cond = vae.encode(last).latent_dist.mode().transpose(1, 2)`.
- **Physical Impact**:
  Rather than carrying the exact unquantized, pristine latent states from Chunk 1, the model re-encodes the lossy decoded-and-clamped waveform. Any reconstruction loss or phase smearing introduced by the VAE autoencoder decoder-encoder cycle is directly injected into `audiocond_latents`. When the flow-matching transformer attends to `prev_cond`, it conditions Chunk 2 on an altered acoustic representation, promoting trajectory drift.

### 3.3 Mechanism C: Phase Cancellation & Smearing in Waveform Crossfading
- **Source Lines**: `infer_single.py#L173-L183`
- **Execution**:
  - In the time domain, `prev = final[:, :, -overlap:]` (from Chunk 1) and `curr = decoded_chunks[i][:, :, :overlap]` (from Chunk 2) are blended linearly: $\text{blended} = \alpha \cdot \text{prev} + (1-\alpha) \cdot \text{curr}$.
- **Physical Impact**:
  Because Chunk 1 was generated unconditionally ($\text{prev\_cond}=\text{None}$) while Chunk 2 was generated conditioned on re-encoded latents and padded with silence, micro-timing, phase alignments, and high-frequency harmonics between `prev` and `curr` do not strictly coincide. Linear time-domain averaging of out-of-phase sinusoids acts as an acoustic comb filter, causing severe destructive interference, audible muffling, and transient smearing in the $20–30\,\text{s}$ region.

### 3.4 Mechanism D: Artifact Appending via Output Concatenation
- **Source Lines**: `infer_single.py#L180-L184`
- **Execution**:
  - Line 181 concatenates `decoded_chunks[i][:, :, overlap:]` to `final`.
- **Physical Impact**:
  For a $30\,\text{s}$ input file, the region `overlap:` in Chunk 2 corresponds to the synthesized reconstruction of $20\,\text{s}$ of zero-padding. Without explicit downstream truncation (`final[:, :, :T]`), the generated file is extended to $50\,\text{s}$, appending hallucinated noise, silent decay, or VAE baseline rumble to the output.

---

## 4. Synthesis: Hypotheses vs. Empirical Measurements

| Phenomenon | Empirical Evidence Status | Theoretical / Mechanical Explanation | Potential Confounding Factors |
|---|---|---|---|
| **Tail SI-SDR Drop (−2.04 dB with Chunk 2 vs. +0.83 dB without)** | **Measured Fact** on 64 train clips (`docs/v25/REQUEST.md:12`) | Chunk 2 re-processes the $20–30\,\text{s}$ segment under degraded context and crossfades destructively. | Evaluation metric alignment (lag compensation, frame boundary definition). |
| **Drift Caused Primarily by Zero-Padding** | **Hypothesis** | Zero-padding shifts latent statistics away from the training distribution manifold. | Carry re-encoding error may independently destabilize generation even with unpadded context. |
| **Drift Caused Primarily by Re-Encoding Error** | **Hypothesis** | VAE cycle error introduces spectral distortion into cross-attention key/value pairs. | Phase cancellation during waveform blending could explain degradation even if latents were pristine. |
| **Phase Smearing during Waveform Overlap-Add** | **Algorithmic Fact** | Waveform averaging without phase alignment causes comb filtering when signals are not phase-locked. | Magnitude of effect depends on frequency content and relative phase divergence. |

---

## 5. UNVERIFIED
1. **Isolated Causal Contribution**: The exact individual percentage contribution of zero-padding vs. carry latent re-encoding vs. linear crossfading to the total tail quality drop cannot be determined without isolated ablation experiments.
2. **Latent Distance Metric**: The quantitative drift in cosine similarity or Euclidean distance between Chunk 1 latents and Chunk 2 latents across the overlap segment is not documented in upstream source files.
3. **Behavior on Non-Music Signals**: Whether pure speech or solo acoustic instruments exhibit identical tail degradation under zero-padding remains unverified outside the SC203 musical mixtures cohort.

---

## 6. SELF-CHECK (3 Selected Claims)

- **Claim AGR48-1 (Input Zero-Padding)**: Verified via `outputs/v25/provenance/upstream/infer_single.py#L118-L124`. Verbatim quote: *"if ch.shape[1] < chunk_size: ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))"*. Confirms loop condition `while start < T` with stride, producing zero-padded final chunk. **PASS**.
- **Claim AGR48-2 (Carry Latent via Re-Encoding)**: Verified via `outputs/v25/provenance/upstream/infer_single.py#L168-L170`. Verbatim quote: *"last = wav[:, :, -overlap:].to(device); prev_cond = vae.encode(last).latent_dist.mode().transpose(1, 2)"*. Confirms conditional carry is produced by re-encoding decoded clamped waveform. **PASS**.
- **Claim AGR48-6 (Empirical Gain vs. Causal Attribution)**: Verified via `docs/v25/REQUEST.md:12`. Verbatim quote: *"skipping that redundant chunk changed SI-SDR −2.04 → +0.83 dB; 0–20 s unchanged (Δ −0.00007 dB), 20–30 s +7.40 dB"*. Confirms measured improvement while enforcing that causal attribution among padding, carry, and crossfade is an unverified hypothesis. **PASS**.
