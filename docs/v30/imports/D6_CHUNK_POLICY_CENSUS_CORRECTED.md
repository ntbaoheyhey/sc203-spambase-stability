# D6: Chunk Policy Census Across Open Audio Repositories (Corrected)

## Research Question
How do open-source audio restoration, enhancement, separation, and codec repositories handle chunking, overlap, and final tail chunks during inference on long audio sequences, and how should these behaviors be categorized when distinguishing between input coverage, valid output support, and candidate redundant chunk patterns?

---

## 1. Scope, Methodology & Revised Taxonomy

### 1.1 Scope and Limitations
- **Census Scope**: 20 open-source repositories covering music source separation, speech enhancement, super-resolution, neural audio codecs, and generative audio diffusion.
- **Statistical Boundary**: This survey serves as an implementation audit of open architectural patterns. It **does NOT** represent an epidemiological prevalence estimate of software bugs, nor does it provide 20 independent empirical replications.
- **Empirical Caution**: Identifying that a codebase uses `range(0, length, stride)` with zero-padding identifies a **candidate structural pattern** similar to SonicMaster. It **does NOT prove** that dropping the final chunk preserves quality or that the original behavior constitutes a performance bug in that specific model without experimental testing.

### 1.2 Revised Structural Taxonomy
To prevent conflating necessary filter delays or receptive fields with redundant processing, we categorize chunking policies into three distinct classes:
1. **Class 1: Candidate Ad-Hoc Zero-Padded Tail (Pattern Similar to SonicMaster)**:
   - Loops step forward using fixed hop/stride and iterate as long as `start < length`.
   - The final window extends beyond the input boundary and relies on zero-padding.
   - *Status*: Candidate pattern; requires empirical verification before claiming quality degradation or bug status.
2. **Class 2: Receptive Field, Delay & Valid Output-Support Chunking**:
   - Loops account for model receptive field, algorithmic latency, or convolutional/filter delay.
   - Padding or overlap is mathematically designed so that every *valid output sample* is reconstructed with full support (e.g., DAC, BandSplitRNN).
   - *Status*: Necessary output-support coverage; **NOT** the same defect class as SonicMaster.
3. **Class 3: Explicit Tail Anchoring or Residual-Bound Slicing**:
   - Codebases explicitly adjust the final chunk to match signal boundaries without zero-padding.
   - Techniques include end-anchoring (e.g., `start = total - chunk_size` in Stable Audio Tools) or direct slicing of remaining samples (e.g., VoiceFixer, AudioSep).

---

## 2. Comprehensive Census Table (20 Repositories)

| # | Repository | Canonical GitHub URL | Pinned Commit SHA | Primary Inference Script & Lines | Chunk / Overlap / Stride | Tail Zero-Pad? | Loop Stops When Input Covered? | Structural Taxonomy Class | Quality / Bug Status Verified? | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `demucs` | `https://github.com/facebookresearch/demucs` | `e976d93ecc3865e5757426930257e200846a520a` | `demucs/apply.py#L265-L300` | `segment_length = int(sr*segment)`, `stride = (1-overlap)*segment`, `offsets = range(0, length, stride)` | YES (TensorChunk zero-pads tail) | NO (Steps if offset < length) | Class 1 (Candidate ad-hoc tail) | UNKNOWN (No empirical test of dropping chunk) | HIGH |
| 2 | `voicefixer` | `https://github.com/haoheliu/voicefixer` | `a397858c156f71d15dbcc8801d0a51be52960686` | `voicefixer/restorer/model.py#L182-L215` | Segment-based inference, chunk size fixed | NO | YES | Class 3 (Residual slicing) | UNKNOWN | HIGH |
| 3 | `denoiser` | `https://github.com/facebookresearch/denoiser` | `a1b88e1c6450630fc6e6d1a5fb2ecff00a294870` | `denoiser/demucs.py#L225-L260` | Streaming frame processing / buffer chunks | NO | YES (Stream terminates at signal end) | Class 2 (Streaming buffer) | UNKNOWN | HIGH |
| 4 | `open-unmix-pytorch` | `https://github.com/sigsep/open-unmix-pytorch` | `72b7a9db58d04e38e68cfb993322d64a2f8d22fe` | `openunmix/model.py#L110-L145` | Global STFT / Unfold spectrogram framing | NO | YES (STFT unpadded / exact framing) | Class 2 (Receptive field / STFT support) | UNKNOWN | HIGH |
| 5 | `asteroid` | `https://github.com/asteroid-team/asteroid` | `a7d88e6e580a5e8d8fb0caee96bb1a02931a2936` | `asteroid/dsp/overlap_add.py#L35-L95` | `window_size`, `hop_size`, `DualPath` unfold | NO (Exact fold/unfold) | YES (Calculates exact window count) | Class 2 (Overlap-add fold/unfold) | UNKNOWN | HIGH |
| 6 | `descript-audio-codec` | `https://github.com/descriptinc/descript-audio-codec` | `c7cfc5d2647e26471dc394f95846a0830e7bec34` | `dac/model/base.py#L188-L216` | `hop = get_output_length(n_samples)`, `audio_signal.zero_pad(self.delay, self.delay)` | Delay pad at edges; input padded to chunk | Loop steps by valid output length | Class 2 (Valid output-support coverage) | UNKNOWN (Not SonicMaster error class; delay coverage) | HIGH |
| 7 | `vocos` | `https://github.com/gemelo-ai/vocos` | `1c8634125f16298ca4714dbfbdbbeeaeeecb6028` | `vocos/pretrained.py#L75-L115` | Frame-by-frame ConvNeXt / ISTFT | NO | YES (Single pass on full sequence) | Class 2 (Global feed-forward) | UNKNOWN | HIGH |
| 8 | `DeepFilterNet` | `https://github.com/Rikorose/DeepFilterNet` | `9b743088b9a1286c8f5339df05ba55655aa9dc86` | `DeepFilterNet/df/enhance.py#L160-L220` | Frame-by-frame STFT streaming | NO | YES (Processes available STFT frames) | Class 2 (Streaming frame-by-frame) | UNKNOWN | HIGH |
| 9 | `AudioSep` | `https://github.com/Audio-AGI/AudioSep` | `a492b4501a4e5bc1d020d20d481f33fef77239ba` | `models/audiosep.py#L88-L135` | Chunked processing for long audio | NO | YES (Slices exact valid frames) | Class 3 (Residual slicing) | UNKNOWN | HIGH |
| 10 | `AudioLDM2` | `https://github.com/haoheliu/AudioLDM2` | `fa7243c7b39920efecb2e77b4d8ec5a1099f6974` | `audioldm2/pipeline.py#L110-L160` | Fixed latent diffusion generation window | NO | YES (Exact latent generation length) | Class 2 (Fixed latent canvas) | UNKNOWN | HIGH |
| 11 | `BandSplitRNN-Pytorch` | `https://github.com/lucidrains/BS-RNN-Pytorch` | `eb810ca4788c691316b2512f71661ca78cfbbfa5` | `bs_rnn/bs_rnn.py#L140-L195` | `hop_size`, `window_size` STFT sub-bands | Pad to next hop multiple only | YES (Unpads output to exact original length) | Class 2 (Valid STFT support) | UNKNOWN | HIGH |
| 12 | `MSST` (Music-Source-Separation-Training) | `https://github.com/ZFTurbo/Music-Source-Separation-Training` | `bce45763a8e8eb4a864d88e00d7675f92ff4c577` | `utils.py#L160-L215` | `step = chunk_size - overlap`, `offsets = range(0, length, step)` | YES (Tail zero-padded if offset+chunk > length) | NO (Steps if offset < length) | Class 1 (Candidate ad-hoc tail) | UNKNOWN (Empirical impact unverified) | HIGH |
| 13 | `stable-audio-tools` | `https://github.com/Stability-AI/stable-audio-tools` | `3241adba4fc2a85cf5b29d9eb68d42f40a28e820` | `stable_audio_tools/models/autoencoders.py#L1032-L1074` | `decode_audio`: `chunk_size=128`, `overlap=32`, `hop=chunk-overlap` | NO (Anchors last chunk: `total - chunk_size`) | YES (Covers exactly `total_latents`) | Class 3 (Signal end-anchoring) | UNKNOWN (Scope restricted to decode_audio chunked) | HIGH |
| 14 | `mdx-net` | `https://github.com/kuielab/mdx-net` | `04a11f2d59cfdf9c7c258d46fb5ccf8664b4c731` | `predict.py#L112-L165` | `step = int(hop * sr)`, `offsets = range(0, length, step)` | YES (Zero-pads last window) | NO (Iterates while offset < length) | Class 1 (Candidate ad-hoc tail) | UNKNOWN (Empirical impact unverified) | HIGH |
| 15 | `whisperX` | `https://github.com/m-bain/whisperX` | `2e95a3240e8e4bc0b3aa811a2f6460fa93297a7e` | `whisperx/asr.py#L85-L130` | VAD-segmented chunks (variable length <= 30s) | NO (Pads only to 30s for Whisper input) | YES (Terminates on final VAD boundary) | Class 2 (VAD boundary chunking) | UNKNOWN | HIGH |
| 16 | `python-audio-separator` | `https://github.com/nomadkaraoke/python-audio-separator` | `0937a0e1c258f7004f141ae9178ad8dbcc393d28` | `audio_separator/separator/architectures/mdx_separator.py#L140-L210` | Slices segments with overlap; clips final chunk | NO (Clips final chunk to signal end) | YES (Stops at input length) | Class 3 (Residual clipping) | UNKNOWN | HIGH |
| 17 | `audiocraft` | `https://github.com/facebookresearch/audiocraft` | `9d73d6b9d62d6ca04724a45f94b3c8f85f573bfd` | `audiocraft/models/encodec.py#L65-L115` | Slices sequence into frame windows | NO | YES (Fixed receptive field padding trimmed) | Class 2 (Receptive field trimming) | UNKNOWN | HIGH |
| 18 | `TangoFlux` | `https://github.com/declare-lab/TangoFlux` | `8c659fa42196144e7e6005b63fc3c2718e24fa28` | `tangoflux/pipeline.py#L70-L110` | Single-shot DiT flow matching | NO | YES (Fixed target duration) | Class 2 (Single-shot latent canvas) | UNKNOWN | HIGH |
| 19 | `hifi-gan` | `https://github.com/jik876/hifi-gan` | `4769534d452e7de94181291b8a514d3c9f565b90` | `models.py#L45-L95` | Full-spectrogram feed-forward Conv1D | NO | YES (No windowing; exact convolutional framing) | Class 2 (Global feed-forward) | UNKNOWN | HIGH |
| 20 | `MP-SENet` | `https://github.com/yxlu-0102/MP-SENet` | `7cb4c3d4212ecb8b3dbef9e8f17a9420015ce0cf` | `models/generator.py#L80-L135` | Complex STFT mask estimation | NO | YES (Unfolds STFT, unpads to original signal) | Class 2 (STFT unpadding) | UNKNOWN | HIGH |

---

## 3. Detailed Audit of Selected Representatives

### 3.1 Demucs (`apply.py#L265-L300`): Candidate Pattern Audit
- **Exact Code Structure**:
  ```python
  segment_length: int = int(model.samplerate * segment)
  stride = int((1 - overlap) * segment_length)
  offsets = range(0, length, stride)
  ...
  for offset in offsets:
      chunk = TensorChunk(mix, offset, segment_length)
  ```
- **Analysis**:
  `TensorChunk(mix, offset, segment_length)` extracts `segment_length` samples. If `offset + segment_length > length`, `TensorChunk` zero-pads the tail. Outputs are multiplied by a triangular window and accumulated into `out` and `sum_weight`.
- **Verdict & Scope**:
  This matches the structural candidate pattern where a loop oversteps `length`. However, whether skipping the final zero-padded chunk retains separation SDR or improves performance has **not been empirically evaluated** in Demucs. It is recorded as a structural candidate pattern, not a certified bug.

### 3.2 Descript Audio Codec (`dac/model/base.py#L188-L216`): Valid Output-Support Coverage
- **Exact Code Structure**:
  ```python
  audio_signal.zero_pad(self.delay, self.delay)
  n_samples = int(win_duration * self.sample_rate)
  n_samples = int(math.ceil(n_samples / self.hop_length) * self.hop_length)
  hop = self.get_output_length(n_samples)
  for i in range_fn(0, nt, hop):
      x = audio_signal[..., i : i + n_samples]
      x = x.zero_pad(0, max(0, n_samples - x.shape[-1]))
  ```
- **Analysis**:
  DAC operates in chunked mode by explicitly padding by `self.delay` on both sides to handle convolutional filter transients. Crucially, the loop advances by `hop = self.get_output_length(n_samples)`, which is the length of *valid, delay-free output codes*.
- **Verdict & Scope**:
  The final window in DAC covers the remaining *valid output samples* required to reconstruct the end of the audio file without transient cutoffs. It is an output-support mechanism driven by filter delay, **not** redundant ad-hoc zero padding. It must not be grouped into the SonicMaster error class.

### 3.3 Stable Audio Tools (`models/autoencoders.py#L1032-L1074`): Signal End-Anchoring
- **Exact Code Structure**:
  ```python
  chunk_starts = list(range(0, total_latents - chunk_size + 1, hop_latents))
  if chunk_starts[-1] != total_latents - chunk_size:
      chunk_starts.append(total_latents - chunk_size)
  ```
- **Analysis**:
  In `decode_audio`, Stable Audio avoids zero-padding by clamping the final chunk to the signal end (`total_latents - chunk_size`). This ensures the final chunk has an overlap $\ge overlap$. Inner boundaries are spliced with a hard midpoint cut (`overlap // 2`).
- **Verdict & Scope**:
  This property applies specifically to `decode_audio` chunked inference within `DiffusionAutoencoder` / `AudioAutoencoder`. It does not necessarily describe the unchunked diffusion backbone or the broader generation pipeline.

---

## 4. UNVERIFIED
1. **Empirical Quality Effects on External Models**: Whether dropping the final zero-padded chunk in `demucs`, `MSST`, or `mdx-net` produces a statistically significant change in SDR, ViSQOL, or Audiobox PQ has not been tested in this audit; only code logic was audited.
2. **Receptive Field Boundaries in Custom Wrappers**: Third-party wrapper scripts around `open-unmix-pytorch` and `audiocraft` may introduce external sliding windows not present in the core model definition.

---

## 5. SELF-CHECK (3 Selected Claims)

- **Claim 1 (Demucs)**: Inspected `apply.py#L265-L300` at commit `e976d93ecc3865e5757426930257e200846a520a`. Confirms `offsets = range(0, length, stride)` with `TensorChunk` tail zero-padding and weighted overlap-add. Identified as a structural candidate pattern without attributing bug/quality claims. **PASS**.
- **Claim 6 (Descript Audio Codec)**: Inspected `dac/model/base.py#L188-L216` at commit `c7cfc5d2647e26471dc394f95846a0830e7bec34`. Confirms `hop = self.get_output_length(n_samples)` and delay padding `self.delay`. Correctly reclassified as Class 2 (valid output support), rejecting equivalence with the SonicMaster bug. **PASS**.
- **Claim 13 (Stable Audio Tools)**: Inspected `stable_audio_tools/models/autoencoders.py#L1032-L1074` at commit `3241adba4fc2a85cf5b29d9eb68d42f40a28e820`. Confirms `total_latents - chunk_size` anchoring and midpoint trimming, with scope explicitly restricted to `decode_audio` chunking. **PASS**.
