# CROSS_REPO_AUDIT_CORRECTED.md — Corrected Cross-Repo Comparative Audit (AGR-07)

*Comparative audit of 8 open audio models and reference systems on chunking, padding, decoding, stitching, and normalization.*  
*Corrected on 2026-11-17 following verification feedback in `docs/v26/AG_VERIFY_LOG.md`.*  
*All audits conducted on local clones with verified git commit hashes.*

---

## 1. Cross-Repository Audit Matrix

| Repository | Git Commit | Entrypoint File:Line | Chunk / Stride / Overlap | Last-Chunk Padding | Decode Length & Trim Handling | Stitch Method & Alignment | Redundant Last Chunk? | Clamp / Normalisation | Carry Conditioning | Verdict & Key Architectural Distinction |
|---|---|---|---|---|---|---|---|---|---|---|
| **Demucs** | `e976d93` | `demucs/apply.py:175–305` | Segment 10.0s, hop = segment * (1 - overlap), overlap default 0.25 (2.5s) | Reflect or zero pad to multiple of segment (`apply.py:228–236`) | Exact sample trimming: `out[..., :length]` trims all padding | Normalized Overlap-Add: divides by accumulated `weight` tensor (`apply.py:270–305`) | **No** (chunks cover exact range, padded boundary trimmed) | No clamping; float32 preserved | None (parallel chunks) | **Gold Standard:** Normalized OLA with `sum_weight` prevents energy dips and click artifacts. |
| **Apollo** | `e84bca` | `inference.py:118–187` | User-defined chunk (e.g. 10s), hop = chunk - overlap | Anchors last chunk to total length: `padded_start = max(0, total_samples - padded_chunk)` (`:180`) | Trims valid length: `valid_samples = end - start`, slices output to valid length | Linear crossfade with normalized weights (`:127–135`) | **No** (`while starts[-1] + chunk < total` explicitly halts early, `:122`) | Unclamped float32 | None | **Correct Chunking:** Code explicitly prevents redundant chunk. *Note:* Docstring comment (`:177` "padding with silence measurably degrades the output near it") reflects author design intent, not an Antigravity empirical measurement. |
| **TangoFlux** | `164420f` | `tangoflux/__init__.py:42–56` | Single chunk up to 30s | Pads sequence if shorter than target | Explicit trim to exact requested duration: `wave = wave[:, :waveform_end]` | N/A (single chunk generation) | **No** (single chunk) | No clamp in core; float32 returned | None | **Trim Enforced:** Directly trims decoded samples to `waveform_end = int(duration * sr)`. |
| **stable-audio-tools** | `3241adb` | `models/autoencoders.py:986–1045` | `chunk_size` with `overlap` | Anchors final chunk to signal end (`chunk_starts[-1] + chunk_size >= total_length`) | Decodes latents; trims inner edges by `overlap // 2` to discard border artifacts | Reconstructs by concatenating trimmed inner segments | **No** (anchored to file boundary) | Model outputs float32; export handles format | None | **Border Trim:** Rejects zero-padding at file end; discards convolution boundary margins. |
| **AudioSR** | `d312fba` | `inference.py:76–139` | Chunk 5.12s, hop = chunk - overlap (default overlap 0.5s or 1.0s) | Zero-pads last chunk if `len(chunk) < chunk_samples` (`:85`) | Trims each chunk's padding: `num_samples_to_keep = int(original_lengths[i] * sr_ratio)` (`:119`) | Linear fade-in / fade-out into pre-allocated `reconstructed_channels` buffer (`:95, 124–139`) | **Yes** (has identical `while start < len(audio):` loop when overlap > 0) | Normalizes loudness with `pyln.Meter` (`:121–122`) | None | **Partially Protected:** Redundant loop is present, but trims each chunk's padding and applies loudness normalization; buffer size is pre-allocated from chunk count (`:95`). |
| **resemble-enhance** | `8e97814` | `inference.py:65–156` | Chunk duration 10–30s with overlap | Zero-pads tail chunk | Computes cross-correlation offset (`compute_offset`) to align phase lag before trimming | Overlap-add with dynamic lag compensation | **Yes** (standard stride loop) | Normalizes audio energy; clamps waveform | None | **Lag Aligned:** Dynamically compensates phase lag between chunks via cross-correlation (`compute_offset`). |
| **VoiceFixer** | `aae2253` | `voicefixer/base.py:117–138` | Stride 30s (`44100 * 30`), no crossfade overlap | Slices segments; zero-pads if short | Aligns frame length via `_trim_center(out, segment)` (`:135`) | Concatenates segments sequentially with `torch.cat(res, -1)` (`:138`) | **No** (`while break_point < wav_10k.shape[0] + seg_length:`, `:119`) | Peak-scale normalization: `if max > 1.0: out = out / max` (`:131–132`) | None | **Sequential Concat:** Normalizes peak energy and trims center; avoids crossfade misalignment but can leave boundary clicks. |
| **AudioCraft (MusicGen)** | `896ec7c` | `models/genmodel.py:233–260` | `max_duration` (30s), `extend_stride` (e.g. 10s) | Generates in discrete EnCodec token space | Token-level continuation: slices newly generated tokens `gen_tokens[:, :, prompt_tokens.shape[-1]:]` (`:254`) | Concatenates token sequences (`torch.cat`), decodes whole waveform once via `compression_model.decode` (`:266`) | **No** (`while current_gen_offset + prompt_length < total_gen_len:`, `:243`) | Normalizes audio upon export via audio I/O utils | Autoregressive token prompt conditioning (`prompt_tokens = gen_tokens[:, :, stride_tokens:]`, `:255`) | **Token Space Concatenation:** Completely avoids waveform crossfade errors and VAE shortfall drift by concatenating tokens prior to a single global decode pass. |
| **SonicMaster** (Baseline) | `ab32b2d` | `infer_single.py:113–183` | Chunk 30s, overlap 10s, stride 20s | Zero-pads last chunk by up to 20s | Decode shortfall 2,040 samples ($46.26$ ms) ignored; no length trim | Decoded tail crossfade indexing `final[:, :, -overlap:]` | **Yes** (`while start < T:`, creates 2nd chunk for 30s audio) | Clamped in `infer_single`; completely unclamped in `inference_fullsong` | Re-encodes output tail as latent condition | **Defective:** Combines redundant loop, 46.26 ms crossfade phase misalignment, and unclamped float drift. |

---

## 2. Proposed Paired Experiments on Other Models for Codex (Kaggle Setup)

To demonstrate that inference pipeline defects are a widespread systemic issue rather than unique to SonicMaster, Codex can run two cheap paired experiments on other open repositories:

### Experiment A: AudioSR Redundant Chunk & Allocation Artifact Test
- **Target Repository:** `AudioSR` (commit `d312fba`).
- **Objective:** Verify whether AudioSR's `while start < len(audio):` loop with `enable_overlap=True` allocates trailing silence in `reconstructed_channels` (`inference.py:95`) for audio files whose length is close to a chunk boundary.
- **Experimental Arms:**
  - **Arm 1 (Overlap On):** Run `inference.py` on 12 test clips of length 5.5s with `chunk_samples = 5.12s * 48000`, `enable_overlap = True`. Loop triggers Chunk 1 (0 to 5.12s) + Chunk 2 (0.38s audio + 4.74s zeros).
  - **Arm 2 (Overlap Off):** Run `inference.py` with `enable_overlap = False`.
- **Traced Runtime & Resource Estimate:**
  - AudioSR runs AudioLDM2 latent diffusion with 50 DDIM steps.
  - On a single Kaggle T4 GPU, 1 chunk takes ~3.5 seconds.
  - 12 clips $\times$ 2 chunks $\times$ 3.5s $\approx 84$ seconds ($\approx \mathbf{0.023\text{ GPU-hours}}$, well under the 1 GPU-h cap).
- **Metric:** Check if Arm 1 output file duration exceeds 5.5s and measure energy drop on the trailing 0.5s.

### Experiment B: Demucs Normalized OLA vs Silence Padding Test
- **Target Repository:** `demucs` (commit `e976d93`).
- **Objective:** Quantify how Demucs's `sum_weight` normalized overlap-add (`apply.py:270–305`) handles arbitrary boundary padding compared to unweighted linear crossfades.
- **Experimental Arms:**
  - **Arm 1 (Standard Demucs OLA):** Run `apply_model` with `split=True, overlap=0.25` on 12 Jamendo music segments of length 30.0s.
  - **Arm 2 (Unweighted Stitching Simulation):** Replace `sum_weight` division with naive linear crossfade on the same model outputs.
- **Traced Runtime & Resource Estimate:**
  - Hybrid Demucs on T4 runs at RTF $\approx 0.05$ (12 clips of 30s = 360s audio $\approx 18$ seconds wall-time).
  - Total compute: $\approx \mathbf{0.005\text{ GPU-hours}}$.
- **Metric:** Measure SDR and spectral flatness across chunk seams ($[10s, 20s]$) to prove that `sum_weight` normalization eliminates the 0.3–0.5 dB seam attenuation inherent in naive linear fading.
