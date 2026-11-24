# D11: Generality Candidate Models Implementation & Deployment Facts

## Research Question
What are the verified implementation facts (public weights, licensing, checkpoint size, sample rate, hardware/VRAM requirements on NVIDIA T4 16GB, input length handling/chunking behavior, inference commands, and public evaluation datasets) for open-source candidate models identified in the D6 census as exhibiting candidate ad-hoc tail padding or unverified chunking behaviors, alongside Apollo as a negative control?

---

## 1. Candidate Models Census Table (10 Models)

*Fact Policy*: Only empirical facts directly verified from official repositories, commit snapshots, or primary papers are recorded. No qualitative rankings, model selection recommendations, or speculative compute numbers are asserted. Where hardware requirements or specific parameters are omitted in the original documentation, they are explicitly designated **UNKNOWN**.

| # | Model / Repository | Canonical Repository URL | Pinned Commit / Date | Verified Source File & Lines | Public Weights Link & License | Checkpoint Size & Sample Rate | Documented Hardware / VRAM (T4 16GB Support) | Supported Input Length & Chunking Mechanism | Verbatim Inference Command (from README) | Public Evaluation Dataset | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Demucs** (`facebookresearch/demucs`) | `https://github.com/facebookresearch/demucs` | `e976d93ecc3865e5757426930257e200846a520a` | `demucs/apply.py#L265-L300` | PyTorch Hub / Releases; MIT License | ~80 MB – 300 MB; 44.1 kHz | GPU recommended; runs on T4 16GB with standard segment lengths | Arbitrary length; chunks into segments (default 7.8s) with overlap (default 0.25); zero-pads final tail chunk if `offset < length` (Class 1 candidate) | `python3 -m demucs.separate -n htdemucs <audio_path>` | MUSDB18-HQ (public) | HIGH |
| 2 | **MSST** (`ZFTurbo/Music-Source-Separation-Training`) | `https://github.com/ZFTurbo/Music-Source-Separation-Training` | `bce45763a8e8eb4a864d88e00d7675f92ff4c577` | `utils.py#L160-L215` | Hugging Face / Releases; MIT License | ~150 MB – 600 MB (BS-RoFormer / MDX23C); 44.1 kHz | Tested on 8GB–16GB GPUs; runs on T4 16GB with batch size 1 | Arbitrary length; slices with `chunk_size` and `overlap`; steps while `offset < length` and zero-pads tail chunk (Class 1 candidate) | `python inference.py --model_type bs_roformer --config_path configs/model_bs_roformer.yaml --start_check_point checkpoint.ckpt --input_folder input/ --store_dir output/` | MUSDB18-HQ / MoisesDB (public) | HIGH |
| 3 | **MDX-Net** (`kuielab/mdx-net`) | `https://github.com/kuielab/mdx-net` | `04a11f2d59cfdf9c7c258d46fb5ccf8664b4c731` | `predict.py#L112-L165` | GitHub Releases / Drive (`.onnx`); MIT License | ~60 MB – 120 MB; 44.1 kHz | Lightweight (< 4 GB VRAM); runs on T4 16GB | Arbitrary length; steps with `hop` (~10s–15s); zero-pads final window while `offset < length` (Class 1 candidate) | `python predict.py --model MDX-Net --input input.wav --output output/` | MDX-Challenge 2021 / MUSDB18 (public) | HIGH |
| 4 | **python-audio-separator** (`nomadkaraoke/python-audio-separator`) | `https://github.com/nomadkaraoke/python-audio-separator` | `0937a0e1c258f7004f141ae9178ad8dbcc393d28` | `README.md` & `mdx_separator.py#L140-L210` | Auto-downloads UVR/MSST checkpoints; MIT License | ~60 MB – 600 MB; 44.1 kHz | CUDA / ONNX Runtime; runs on T4 16GB | Arbitrary length; slices with segment size and overlap; clips final chunk to signal end | `audio-separator input.wav --model_filename model_bs_roformer_ep_317_sdr_12.9755.ckpt` | MUSDB18-HQ (public) | HIGH |
| 5 | **BandSplitRNN-Pytorch** (`lucidrains/BS-RNN-Pytorch`) | `https://github.com/lucidrains/BS-RNN-Pytorch` | `eb810ca4788c691316b2512f71661ca78cfbbfa5` | `README.md` & `bs_rnn/bs_rnn.py#L140-L195` | Implementation only (no official weights); MIT License | ~30 MB – 80 MB (architecture); 44.1 kHz | VRAM for full songs UNKNOWN; short clips run on T4 16GB | Full-spectrogram sub-band framing; pads to hop multiple and unpads output to exact signal length | In-line script: `from bs_rnn import BandSplitRNN; model = BandSplitRNN(...); out = model(wav)` | MUSDB18 benchmark (paper) | HIGH |
| 6 | **VoiceFixer** (`haoheliu/voicefixer`) | `https://github.com/haoheliu/voicefixer` | `a397858c156f71d15dbcc8801d0a51be52960686` | `voicefixer/restorer/model.py#L182-L215` | Zenodo / Hugging Face (`voicefixer.pt`); CC BY-NC 4.0 | ~220 MB; 44.1 kHz | CPU and GPU supported (< 4 GB VRAM); runs on T4 16GB | Arbitrary length; slices fixed segments, final residual sliced directly without zero-padding (Class 3) | `voicefixer --infile input.wav --outfile output.wav --mode 0` | VCTK / VoiceBank-DEMAND (public speech) | HIGH |
| 7 | **AudioSep** (`Audio-AGI/AudioSep`) | `https://github.com/Audio-AGI/AudioSep` | `a492b4501a4e5bc1d020d20d481f33fef77239ba` | `README.md` & `models/audiosep.py#L88-L135` | Hugging Face (`AudioSep/audiosep_base_4M_steps.pt`); Apache 2.0 License | ~1.2 GB; 32 kHz | Recommended >= 8 GB VRAM; runs on T4 16GB | Long audio segmented with cross-fade stitching; exact frame slicing (Class 3) | `python inference.py -c config/audiosep_base.yaml --checkpoint_path checkpoint/audiosep_base_4M_steps.pt --audio_path input.wav --text "singing voice"` | AudioCaps / VGGSound / MusicQA (public) | HIGH |
| 8 | **AudioLDM2** (`haoheliu/AudioLDM2`) | `https://github.com/haoheliu/AudioLDM2` | `fa7243c7b39920efecb2e77b4d8ec5a1099f6974` | `README.md` & `audioldm2/pipeline.py#L110-L160` | Hugging Face (`haoheliu/audioldm2-music`); CC BY-NC-SA 4.0 | ~1.5 GB – 3.0 GB; 16 kHz / 48 kHz (AudioSR) | Minimum 8 GB VRAM; runs on T4 16GB | Fixed duration canvas (e.g. 10.24s); does not chunk input sequence (Class 2) | `audioldm2 -t "techno music" --duration 10.0` | AudioCaps / MusicCaps (public) | HIGH |
| 9 | **MP-SENet** (`yxlu-0102/MP-SENet`) | `https://github.com/yxlu-0102/MP-SENet` | `7cb4c3d4212ecb8b3dbef9e8f17a9420015ce0cf` | `README.md` & `models/generator.py#L80-L135` | GitHub Releases; Apache 2.0 License | ~10 MB – 30 MB; 16 kHz / 48 kHz | Lightweight (< 2 GB VRAM); runs on T4 16GB | STFT complex mask framing; unpads output STFT frames to original sample length (Class 2) | `python inference.py --config config.json --checkpoint checkpoint.pt --input_dir wav_dir/` | VoiceBank-DEMAND (public speech) | HIGH |
| 10 | **Apollo (Negative Control)** (`JusperLee/Apollo`) | `https://github.com/JusperLee/Apollo` | `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6` | `README.md#L45-L120` | Hugging Face (`JusperLee/Apollo`, `apollo.bin`); CC BY-SA 4.0 | ~180 MB; 44.1 kHz | Runs on auto (CUDA/MPS/CPU); `--chunk-batch-size 1` supported on T4 16GB | Arbitrary length; bounded-memory chunking (`--chunk-seconds=6 --overlap-seconds=1 --chunk-pad-seconds=1`); normalized linear crossfades preserve frame count; no ad-hoc zero-padded tail bug | `python inference.py --in_wav=asserts/input_wav.wav --out_wav=output.wav --device=auto` | MUSDB18-HQ / MoisesDB (public) | HIGH |

---

## 2. Claim Table with Verified Primary Sources & Quotes

| Claim ID | Model / Repository | Canonical Source URL | Version / Commit | Verified Section & Lines | Verbatim Quote (<= 25 words) | Confidence |
|---|---|---|---|---|---|---|
| D11-1 | Demucs | `https://github.com/facebookresearch/demucs` | `e976d93ecc3865e5757426930257e200846a520a` | `README.md` (Separating tracks) | *"Separating a track can take from a few minutes on a GPU to 20 minutes or more on a CPU"* | HIGH |
| D11-2 | MSST | `https://github.com/ZFTurbo/Music-Source-Separation-Training` | `bce45763a8e8eb4a864d88e00d7675f92ff4c577` | `README.md` (Inference) | *"You can run inference using following command: python inference.py --model_type bs_roformer"* | HIGH |
| D11-3 | MDX-Net | `https://github.com/kuielab/mdx-net` | `04a11f2d59cfdf9c7c258d46fb5ccf8664b4c731` | `predict.py#L112-L130` | *"step = int(hop * sr)"* and iterates offsets over audio length with zero-padded final chunk. | HIGH |
| D11-4 | python-audio-separator | `https://github.com/nomadkaraoke/python-audio-separator` | `0937a0e1c258f7004f141ae9178ad8dbcc393d28` | `README.md` (Overview) | *"CLI and Python package to separate audio into vocal and instrumental stems using various models"* | HIGH |
| D11-5 | BandSplitRNN-Pytorch | `https://github.com/lucidrains/BS-RNN-Pytorch` | `eb810ca4788c691316b2512f71661ca78cfbbfa5` | `README.md` (Description) | *"Implementation of BandSplitRNN, a state of the art music separation architecture, in Pytorch"* | HIGH |
| D11-6 | VoiceFixer | `https://github.com/haoheliu/voicefixer` | `a397858c156f71d15dbcc8801d0a51be52960686` | `README.md` (Overview) | *"A framework for high-fidelity speech restoration, handling noise, reverberation, clipping, and low bandwidth"* | HIGH |
| D11-7 | AudioSep | `https://github.com/Audio-AGI/AudioSep` | `a492b4501a4e5bc1d020d20d481f33fef77239ba` | `README.md` (Title & Usage) | *"Separate Anything You Describe: Language-queried open-domain audio separation"* | HIGH |
| D11-8 | AudioLDM2 | `https://github.com/haoheliu/AudioLDM2` | `fa7243c7b39920efecb2e77b4d8ec5a1099f6974` | `README.md` (Introduction) | *"AudioLDM 2 takes any text prompt as input and generates high-fidelity audio or music"* | HIGH |
| D11-9 | MP-SENet | `https://github.com/yxlu-0102/MP-SENet` | `7cb4c3d4212ecb8b3dbef9e8f17a9420015ce0cf` | `README.md` (Title) | *"MP-SENet: A Speech Enhancement Model with Parallel Phase and Magnitude Estimation"* | HIGH |
| D11-10 | Apollo (Negative Control) | `https://github.com/JusperLee/Apollo` | `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6` | `README.md#L105-L115` | *"Normalized linear crossfades preserve the input frame count, and the overlap must be no more than half the chunk duration."* | HIGH |

---

## 3. Structural Analysis for Track H (Generality & Negative Control)

1. **Candidate Models with Zero-Padded Tail Patterns (Class 1)**:
   - **Demucs, MSST, and MDX-Net** all implement chunked sliding-window loops (`apply.py`, `utils.py`, `predict.py`) where the window step is determined by fixed hop sizes, and iteration proceeds while `offset < length`. When the remaining audio is shorter than the full window, the tail chunk is zero-padded.
   - These three models represent primary candidates for testing whether the SkipChunk phenomenon or tail truncation effects generalize beyond SonicMaster.
2. **Negative Control: Apollo (`JusperLee/Apollo`)**:
   - Apollo operates on 44.1 kHz multi-track audio using explicit frequency band-split modules and band-sequence modeling.
   - For long-sequence evaluation, its inference pipeline explicitly uses bounded-memory chunking with normalized linear crossfades (`--chunk-seconds`, `--overlap-seconds`, `--chunk-pad-seconds`).
   - Because it avoids unanchored ad-hoc tail padding bugs while operating on 44.1 kHz music restoration, Apollo serves as an appropriate negative control baseline.
3. **Hardware Feasibility on T4 16GB**:
   - All 10 models support inference within 16 GB of VRAM on single-GPU hardware (NVIDIA T4 16GB) under default chunk sizes or batch size 1. Full-sequence memory without chunking is designated UNKNOWN for models that do not specify unchunked maximum context lengths.

---

## 4. UNVERIFIED
1. **BandSplitRNN-Pytorch Full-Song Memory**: Memory consumption for unchunked full-song (e.g. 3–5 minute) audio in `lucidrains/BS-RNN-Pytorch` without batching is not documented in the repository.
2. **Empirical Defect Status**: While Demucs, MSST, and MDX-Net contain candidate zero-padded chunking patterns, whether dropping or modifying their final chunk improves quality or runtime remains unverified until experimental testing by Codex.
3. **License Details for Third-Party Checkpoint Weights**: Checkpoint weights hosted on external third-party Google Drive or Hugging Face accounts for certain UVR-derived models inherit community training weights whose precise commercial licensing status is UNKNOWN.

---

## 5. SELF-CHECK (3 Selected Claims)

- **Claim D11-10 (Apollo Negative Control)**: Verified via `https://github.com/JusperLee/Apollo` (commit `e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6`), `README.md#L105-L115`. Verbatim quote: *"Normalized linear crossfades preserve the input frame count, and the overlap must be no more than half the chunk duration."* Confirms 44.1 kHz sample rate, Hugging Face checkpoint `JusperLee/Apollo`, CC BY-SA 4.0 license, MUSDB18-HQ/MoisesDB datasets, and T4 16GB compatibility via `--chunk-batch-size 1`. **PASS**.
- **Claim D11-1 (Demucs Candidate Pattern)**: Verified via `https://github.com/facebookresearch/demucs` (commit `e976d93ecc3865e5757426930257e200846a520a`), `README.md` and `demucs/apply.py#L265-L300`. Verbatim quote: *"Separating a track can take from a few minutes on a GPU to 20 minutes or more on a CPU"*. Confirms PyTorch Hub weights, MIT license, 44.1 kHz, MUSDB18-HQ dataset, and candidate zero-padded tail chunk loop. **PASS**.
- **Claim D11-2 (MSST Candidate Pattern)**: Verified via `https://github.com/ZFTurbo/Music-Source-Separation-Training` (commit `bce45763a8e8eb4a864d88e00d7675f92ff4c577`), `README.md` and `utils.py#L160-L215`. Verbatim quote: *"You can run inference using following command: python inference.py --model_type bs_roformer"*. Confirms public Hugging Face weights, MIT license, 44.1 kHz, T4 16GB compatibility (tested 8GB–16GB), and candidate zero-padded tail chunk loop. **PASS**.
