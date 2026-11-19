# D11: Generality Candidate Models Implementation & Deployment Facts (Corrected)

## Research Question
What are the verified implementation facts (public weights, licensing, checkpoint availability, sample rate, documented hardware/VRAM requirements, input length handling/chunking behavior, inference commands, and public evaluation datasets) for open-source candidate models identified in the D6 census, alongside Apollo as a negative control, based strictly on accessible primary repository snapshots?

---

## 1. Candidate Models Census Table (10 Models)

*Fact Policy Enforcement*:
- All commit hashes and raw files have been independently verified as accessible (HTTP 200).
- Claims that "all 10 models run on T4 16GB" or unverified VRAM estimates have been removed; hardware requirements are marked **UNKNOWN** unless explicitly documented in the primary repository.
- Defect labels (e.g. "bug" or "redundant chunk") are strictly avoided for external models. We distinguish between:
  1. *Candidate zero-padded chunk loops*: loops stepping with stride while `offset < length` with zero-padding on the final chunk.
  2. *Valid output support framing with explicit trimming*: models that pad input to fit window/filter multiples but explicitly slice or trim output back to input length (e.g. `[:, :-pad]`).
  3. *Bounded-memory crossfading*: overlapping windows with normalized linear crossfades preserving input sample counts.

| # | Model / Repository | Canonical Repository URL | Verified Commit SHA | Verified Source File & Section | Public Weights Link & License | Checkpoint Availability & Sample Rate | Documented Hardware / VRAM | Supported Input Length & Chunking Mechanism | Verbatim Inference Command (from README) | Public Evaluation Dataset | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Demucs** (`facebookresearch/demucs`) | `https://github.com/facebookresearch/demucs` | `e976d93ecc3865e5757426930257e200846a520a` | `demucs/apply.py#L265-L315` | PyTorch Hub / Releases; MIT License | Checkpoints auto-downloaded (`htdemucs`); 44.1 kHz | README: *"Separating a track can take from a few minutes on a GPU to 20 minutes or more on a CPU"* (exact VRAM: UNKNOWN) | Arbitrary length; chunks into segments (default 7.8s) with overlap (default 0.25); weighted overlap-add; output allocated to exact `length` | `python3 -m demucs.separate -n htdemucs <audio_path>` | MUSDB18-HQ (public) | HIGH |
| 2 | **MSST** (`ZFTurbo/Music-Source-Separation-Training`) | `https://github.com/ZFTurbo/Music-Source-Separation-Training` | `1f700c386e0dd763fe0a57242bb9420dce987354` | `utils/model_utils.py#L176-L255` | Releases / Hugging Face; MIT License | Checkpoint paths passed via `--start_check_point`; 44.1 kHz | README: tested on GPUs with batch sizes; exact minimal VRAM: UNKNOWN | Arbitrary length; steps by `chunk_size // num_overlap`; pads tail chunk with reflect/constant padding, but accumulator explicitly slices `x[j, ..., :seg_len]`, discarding padded tail | `python inference.py --model_type bs_roformer --config_path configs/model_bs_roformer.yaml --start_check_point checkpoint.ckpt --input_folder input/ --store_dir output/` | MUSDB18-HQ / MoisesDB (public) | HIGH |
| 3 | **MDX-Net** (`kuielab/mdx-net`) | `https://github.com/kuielab/mdx-net` | `bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0` | `src/evaluation/separate.py#L10-L40` | External / Challenge weights; MIT License (code) | Standalone checkpoints not bundled in main tree (URL: UNKNOWN); 44.1 kHz | README specifies training requires *"at least four cuda-able GPUs (each >= 2080ti)"*; inference VRAM: UNKNOWN | Chunks input by `gen_size = sampling_size - 2*trim`; pads input to chunk multiple, but explicitly trims output via `tar_signal = np.concatenate(tar_signals, axis=-1)[:, :-pad]` | Inference via `separate_with_onnx(...)` in Python (standalone CLI command: UNKNOWN) | MUSDB18-HQ (public) | HIGH |
| 4 | **python-audio-separator** (`nomadkaraoke/python-audio-separator`) | `https://github.com/nomadkaraoke/python-audio-separator` | `4dd3477c0a8f5bfb0fb053c6ed444bb935cb150e` | `README.md#L320-L365` | Auto-downloads UVR models to `/tmp/audio-separator-models/`; Package MIT, weight licenses UNKNOWN | Multiple checkpoints (BS-RoFormer, MDX, Demucs); 44.1 kHz | Supports CUDA GPU, Apple Silicon MPS, or CPU; exact minimum VRAM: UNKNOWN | Arbitrary length; architecture-specific windowed execution; bounded overlap-add buffers | `audio-separator input.wav --model_filename model_bs_roformer_ep_317_sdr_12.9755.ckpt` | MUSDB18-HQ (public) | HIGH |
| 5 | **BS-RoFormer** (`lucidrains/BS-RoFormer`) | `https://github.com/lucidrains/BS-RoFormer` | `4b951924b57f46f817fc80ac17b828c7af01094d` | `README.md` & `bs_roformer/bs_roformer.py` | Architecture repo only (weights not bundled); MIT License | No official pretrained checkpoint bundled; 44.1 kHz | Hardware/VRAM requirements: UNKNOWN | Full-spectrogram multi-band RoFormer processing; sequence framing without ad-hoc chunk padding | Python script: `from bs_roformer import BSRoformer; model = BSRoformer(...)` | Benchmark in paper: MUSDB18 | HIGH |
| 6 | **VoiceFixer** (`haoheliu/voicefixer`) | `https://github.com/haoheliu/voicefixer` | `aae2253c85f97a87b844b6832384de249c23ab37` | `README.md` (Usage) | Zenodo / Hugging Face; CC BY-NC 4.0 / MIT wrapper | Checkpoint `voicefixer.pt` auto-downloaded; 44.1 kHz | Runs on CPU or GPU; exact VRAM: UNKNOWN | Segment-based slicing; residual sliced directly without zero-padding | `voicefixer --infile input.wav --outfile output.wav --mode 0` | VCTK / VoiceBank-DEMAND (speech) | HIGH |
| 7 | **AudioSep** (`Audio-AGI/AudioSep`) | `https://github.com/Audio-AGI/AudioSep` | `944583f18b84589dc965de3ad77525c945334252` | `README.md` (Quick Start) | Hugging Face (`AudioSep/audiosep_base_4M_steps.pt`); Apache 2.0 License | Official checkpoint available; 32 kHz | Hardware/VRAM requirements: UNKNOWN | Processes audio segments with cross-fade stitching; exact frame slicing | `python inference.py -c config/audiosep_base.yaml --checkpoint_path checkpoint/audiosep_base_4M_steps.pt --audio_path input.wav --text "singing voice"` | AudioCaps / VGGSound / MusicQA (public) | HIGH |
| 8 | **AudioLDM2** (`haoheliu/AudioLDM2`) | `https://github.com/haoheliu/AudioLDM2` | `b5786c5dc0ae8f766337fdc1b67ab6046586d14d` | `README.md` (Commandline Usage) | Hugging Face (`haoheliu/audioldm2-music`); CC BY-NC-SA 4.0 | Checkpoints available on HF Hub; 16 kHz / 48 kHz | Minimum VRAM: UNKNOWN | Fixed-duration latent diffusion generation canvas (e.g. 10.24s); does not chunk long audio sequences | `audioldm2 -t "techno music" --duration 10.0` | AudioCaps / MusicCaps (public) | HIGH |
| 9 | **MP-SENet** (`yxlu-0102/MP-SENet`) | `https://github.com/yxlu-0102/MP-SENet` | `89932cfe90d1dacb8e170e4a331d762462c21792` | `README.md#L30-L50` | Best checkpoints provided in `best_ckpt/` in repo; License: UNKNOWN | Pretrained checkpoint `best_ckpt/g_best_vb`; 16 kHz | Training shows `CUDA_VISIBLE_DEVICES=0,1`; inference VRAM: UNKNOWN | STFT complex mask estimation; unpads output STFT frames to original sample length | `python inference.py --checkpoint_file best_ckpt/g_best_vb --output_dir generated_files/MP-SENet_VB` | VoiceBank+DEMAND (speech) | HIGH |
| 10 | **Apollo (Negative Control)** (`JusperLee/Apollo`) | `https://github.com/JusperLee/Apollo` | `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6` | `README.md#L105-L120` | Hugging Face (`JusperLee/Apollo`, `apollo.bin`); CC BY-SA 4.0 | Official checkpoint available; 44.1 kHz | Supports CUDA, MPS, CPU; `--chunk-batch-size 1` for minimum memory; exact VRAM: UNKNOWN | Bounded-memory chunking (`--chunk-seconds=6 --overlap-seconds=1 --chunk-pad-seconds=1`); normalized linear crossfades preserve frame count | `python inference.py --in_wav=asserts/input_wav.wav --out_wav=output.wav --device=auto` | MUSDB18-HQ / MoisesDB (public) | HIGH |

---

## 2. Claim Table with Primary Sources & Quotes

| Claim ID | Model / Repository | Verified Source URL | Verified Commit SHA | Verified Section & Lines | Verbatim Quote (<= 25 words) | Confidence |
|---|---|---|---|---|---|---|
| D11-1 | Demucs | `https://github.com/facebookresearch/demucs` | `e976d93ecc3865e5757426930257e200846a520a` | `README.md` (Separating tracks) | *"Separating a track can take from a few minutes on a GPU to 20 minutes or more on a CPU"* | HIGH |
| D11-2 | MSST | `https://github.com/ZFTurbo/Music-Source-Separation-Training` | `1f700c386e0dd763fe0a57242bb9420dce987354` | `utils/model_utils.py#L240-L245` | *"result[..., start:start + seg_len] += x[j, ..., :seg_len] * window[..., :seg_len]"* | HIGH |
| D11-3 | MDX-Net (Sample 3) | `https://github.com/kuielab/mdx-net` | `bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0` | `src/evaluation/separate.py#L35` | *"tar_signal = np.concatenate(tar_signals, axis=-1)[:, :-pad]"* | HIGH |
| D11-4 | python-audio-separator (Sample 4) | `https://github.com/nomadkaraoke/python-audio-separator` | `4dd3477c0a8f5bfb0fb053c6ed444bb935cb150e` | `README.md#L320-L330` | *"Any file listed in the list models output can be specified... with the model_filename parameter"* | HIGH |
| D11-5 | BS-RoFormer | `https://github.com/lucidrains/BS-RoFormer` | `4b951924b57f46f817fc80ac17b828c7af01094d` | `README.md` (Description) | *"Implementation of Band-Split RoFormer, a SOTA music source separation architecture, in Pytorch"* | HIGH |
| D11-6 | VoiceFixer | `https://github.com/haoheliu/voicefixer` | `aae2253c85f97a87b844b6832384de249c23ab37` | `README.md` (Usage) | *"voicefixer --infile input.wav --outfile output.wav --mode 0"* | HIGH |
| D11-7 | AudioSep | `https://github.com/Audio-AGI/AudioSep` | `944583f18b84589dc965de3ad77525c945334252` | `README.md` (Quick Start) | *"python inference.py -c config/audiosep_base.yaml --checkpoint_path checkpoint/audiosep_base_4M_steps.pt --audio_path input.wav --text 'singing voice'"* | HIGH |
| D11-8 | AudioLDM2 | `https://github.com/haoheliu/AudioLDM2` | `b5786c5dc0ae8f766337fdc1b67ab6046586d14d` | `README.md` (Commandline Usage) | *"audioldm2 -t 'techno music' --duration 10.0"* | HIGH |
| D11-9 | MP-SENet (Sample 9) | `https://github.com/yxlu-0102/MP-SENet` | `89932cfe90d1dacb8e170e4a331d762462c21792` | `README.md#L35-L45` | *"python inference.py --checkpoint_file best_ckpt/g_best_vb --output_dir generated_files/MP-SENet_VB"* | HIGH |
| D11-10 | Apollo (Negative Control) | `https://github.com/JusperLee/Apollo` | `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6` | `README.md#L105-L115` | *"Normalized linear crossfades preserve the input frame count, and the overlap must be no more than half the chunk duration."* | HIGH |

---

## 3. Structural Comparison & Generality Boundaries

1. **Separation of Input Padding from Output Trimming**:
   - In **MDX-Net** (`src/evaluation/separate.py#L35`), input is padded to fit chunk multiples, but the output explicitly slices `[:, :-pad]`. This is valid output support with boundary trimming, not redundant tail appending.
   - In **MSST** (`utils/model_utils.py#L240-L245`), input chunks are padded to `chunk_size`, but the accumulation tensor slices `x[j, ..., :seg_len]`, discarding padded tail predictions.
   - In contrast, SonicMaster (`infer_single.py#L181`) unconditionally appends `decoded_chunks[i][:, :, overlap:]` without trimming.
2. **Negative Control Verification (Apollo)**:
   - Apollo (`JusperLee/Apollo`) implements bounded-memory inference (`--chunk-seconds=6 --overlap-seconds=1 --chunk-pad-seconds=1`) where normalized linear crossfades strictly preserve the original frame count without unanchored tail padding defects.
3. **Hardware Boundaries**:
   - Specific minimum VRAM thresholds and T4 16GB execution guarantees are not stated in the upstream README files of MP-SENet, AudioSep, AudioLDM2, or BS-RoFormer; these remain **UNKNOWN** until empirical measurement by Codex.

---

## 4. UNVERIFIED
1. **Minimum Inference VRAM**: Exact minimum GPU memory requirements for full-track inference across the 10 surveyed repositories are omitted in primary READMEs and designated UNKNOWN.
2. **Quality Impact on External Models**: Whether modifying chunk boundaries or tail policies produces measurable quality gains in external models (Demucs, MSST, MDX-Net) remains unverified.
3. **Weight Licensing for Aggregated Models**: Pre-trained model weights distributed via third-party Hugging Face links or Google Drive folders for UVR-derived community checkpoints inherit training datasets with unverified commercial licenses.

---

## 5. SELF-CHECK (3 Selected Claims Matching Sample 4 / 9 / 3)

- **Claim D11-4 (python-audio-separator - Sample 4)**: Verified via `https://github.com/nomadkaraoke/python-audio-separator` (commit `4dd3477c0a8f5bfb0fb053c6ed444bb935cb150e`), `README.md#L320-L330`. Verbatim quote: *"Any file listed in the list models output can be specified... with the model_filename parameter"*. Confirms package is MIT, weights auto-downloaded from UVR sources (individual weight licenses UNKNOWN), runs on CUDA/MPS/CPU, exact minimum VRAM UNKNOWN. **PASS**.
- **Claim D11-9 (MP-SENet - Sample 9)**: Verified via `https://github.com/yxlu-0102/MP-SENet` (commit `89932cfe90d1dacb8e170e4a331d762462c21792`), `README.md#L35-L45`. Verbatim quote: *"python inference.py --checkpoint_file best_ckpt/g_best_vb --output_dir generated_files/MP-SENet_VB"*. Confirms sample rate 16 kHz, weights provided in `best_ckpt/g_best_vb`, repository license file absent (UNKNOWN), inference VRAM requirement UNKNOWN. **PASS**.
- **Claim D11-3 (MDX-Net - Sample 3)**: Verified via `https://github.com/kuielab/mdx-net` (commit `bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0`), `src/evaluation/separate.py#L35`. Verbatim quote: *"tar_signal = np.concatenate(tar_signals, axis=-1)[:, :-pad]"*. Confirms valid output support framing with explicit `[:-pad]` trimming; external weights; training requires $\ge 4$ GPUs ($\ge 2080\text{Ti}$), inference VRAM UNKNOWN. **PASS**.
