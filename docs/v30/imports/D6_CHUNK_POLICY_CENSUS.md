# D6: Khảo sát chính sách chunk trong 20 repository mã nguồn mở (Audio / Music / Speech)

**Câu hỏi nghiên cứu:** Trong các repository mã nguồn mở phục hồi, siêu phân giải, tăng cường, tách nguồn audio, music và speech có xử lý audio dài / chunked inference, chính sách chia chunk (chunk / overlap / stride), xử lý đệm đuôi (zero-pad), điều kiện dừng vòng lặp, và phương pháp ghép nối (OLA, crossfade, cắt ghép) được hiện thực như thế nào, và có xuất hiện pattern xử lý chunk thừa ở đuôi giống SkipChunk (chạy tiếp chunk sau khi input đã được phủ hết) hay không?

*Ghi chú phạm vi:* Bốn mô hình đã biết theo quy định được loại trừ, không lặp lại: SonicMaster, AudioSR, Resemble Enhance, Apollo. Khảo sát thuần túy đọc mã nguồn tại commit ghim, không phán xét là lỗi ("bug") khi chưa có đo đạc thực nghiệm độc lập.

---

## 1. Bảng tổng hợp chính sách chunk (20 repositories)

| STT | Repository / Canonical URL | Commit ghim | Domain | File & Dòng vòng lặp | Chunk / Overlap / Stride | Zero-pad đuôi | Dừng khi đã phủ hết input? | Cách ghép | Pattern giống SkipChunk |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `facebookresearch/demucs`<br>https://github.com/facebookresearch/demucs | `e976d93ecc3865e5757426930257e200846a520a` | Music Source Separation | `demucs/apply.py:266, 278-285` | `segment_length = int(model.samplerate * segment)` (~7.8s), overlap=0.25, `stride = int((1 - overlap) * segment_length)` | CÓ (`TensorChunk.padded`, F.pad 0) | KHÔNG (`range(0, length, stride)` lặp chừng nào `offset < length`) | Overlap-Add (OLA) có trọng số tam giác mũ (`transition_power`) | **CÓ** |
| 2 | `haoheliu/voicefixer`<br>https://github.com/haoheliu/voicefixer | `aae2253c85f97a87b844b6832384de249c23ab37` | Speech Restoration & Enhancement | `voicefixer/base.py:118-138` | `seg_length = 44100 * 30` (30s), overlap=0, stride=30s | KHÔNG (cắt lát đuôi ngắn không đệm) | CÓ (lặp `while break_point < wav.shape[0] + seg_length`, lát cuối ngắn) | Ghép nối trực tiếp (`torch.cat`, không overlap) | **KHÔNG** |
| 3 | `facebookresearch/denoiser`<br>https://github.com/facebookresearch/denoiser | `8afd7c166699bb3c8b2d95b6dd706f71e1075df0` | Speech Enhancement | `denoiser/demucs.py:280-285, 306-343` | `frame_length = total_length`, `stride = demucs.total_stride * num_frames`, overlap buffer | CÓ (trong `flush()` pad zero rồi slice `:pending_length`) | CÓ (dừng khi `pending < total_length`, phần dư flush riêng) | Stateful streaming buffer slice `:stride` | **KHÔNG** |
| 4 | `sigsep/open-unmix-pytorch`<br>https://github.com/sigsep/open-unmix-pytorch | `fb672c9584997c2b05e148eeaa65b4c23ed4693b` | Music Source Separation | `openunmix/model.py:299-309` | `wiener_win_len = 300` frames, overlap=0, stride=300 | KHÔNG (`min(nb_frames, pos + wiener_win_len)`) | CÓ (`pos = int(cur_frame[-1]) + 1`, dừng khi `pos >= nb_frames`) | Gán trực tiếp theo chỉ số khung STFT | **KHÔNG** |
| 5 | `asteroid-team/asteroid`<br>https://github.com/asteroid-team/asteroid | `eebbc76c731bfeeee355344c97a3d462bf795d7b` | Audio Source Separation Toolkit | `asteroid/dsp/overlap_add.py:92-102, 127-133` | `window_size`, `hop_size` (mặc định 50% overlap) | CÓ (`unfold` padding = `window_size`) | CÓ (xác định bởi số bước `unfold`) | Overlap-Add (OLA) qua `torch.nn.functional.fold` | **KHÔNG** |
| 6 | `descriptinc/descript-audio-codec`<br>https://github.com/descriptinc/descript-audio-codec | `c7cfc5d2647e26471dc394f95846a0830e7bec34` | Neural Audio Codec | `dac/model/base.py:206-214, 268-274` | `n_samples` (win_duration), `hop = get_output_length(n_samples)` | CÓ (`x.zero_pad(0, max(0, n_samples - x.shape[-1]))`) | KHÔNG (`for i in range_fn(0, nt, hop)`, lát cuối pad đầy đủ) | Nối mã discrete (`torch.cat(codes)`), decode nối audio | **CÓ** |
| 7 | `charactr-platform/vocos`<br>https://github.com/charactr-platform/vocos | `eb39abfc42c1dee4854d9b10d44dd7d4fd3b0e53` | Neural Vocoder / Audio Synthesis | `vocos/spectral_ops.py:60-73` | `win_length`, `hop_length` (khung STFT) | CÓ (`pad = win_length // 2` hai đầu) | CÓ (vectorized OLA theo chiều khung thời gian T) | Overlap-Add qua `torch.nn.functional.fold` chuẩn hóa envelope | **KHÔNG** |
| 8 | `Rikorose/DeepFilterNet`<br>https://github.com/Rikorose/DeepFilterNet | `7b14b895fe7fc42cab72b4a4c1e49c982bd6404b` | Real-time Speech Enhancement | `DeepFilterNet/df/enhance.py:231-250` | `n_fft`, `hop` (50% hoặc 75% overlap) | CÓ (`audio = F.pad(audio, (0, n_fft))` bù trễ STFT) | CÓ (cắt trả đúng độ dài gốc `audio[:, d : orig_len + d]`) | Khung STFT thời gian thực qua Rust/C backend | **KHÔNG** |
| 9 | `Audio-AGI/AudioSep`<br>https://github.com/Audio-AGI/AudioSep | `944583f18b84589dc965de3ad77525c945334252` | Universal Audio Separation | `models/resunet.py:682-713` | `WINDOW = NL + NC + NR` (5.0s), `stride = NC` (3.0s), overlap=2.0s | KHÔNG (cắt lát trực tiếp mảng audio) | KHÔNG RÕ (`while current_idx + WINDOW < L` dừng nhưng có nhánh kép trong vòng) | Cắt bỏ biên trái/phải (`NL:-NR`) gán trực tiếp vào mảng NumPy | **KHÔNG** |
| 10 | `haoheliu/AudioLDM2`<br>https://github.com/haoheliu/AudioLDM2 | `b5786c5dc0ae8f766337fdc1b67ab6046586d14d` | Text-to-Audio / Music Generation | `audioldm2/__main__.py:151-153`, `audioldm2/pipeline.py:187-208` | Cố định 10.24s (không chia chunk theo thời gian) | KHÔNG | KHÔNG ÁP DỤNG (sinh đơn cửa sổ 10s) | Không ghép (single segment) | **KHÔNG** |
| 11 | `amanteur/BandSplitRNN-Pytorch`<br>https://github.com/amanteur/BandSplitRNN-Pytorch | `f3375dc7c99633fd4756f2376a130e80c7b805f8` | Music Source Separation | `src/separator.py:72-84, 91-102, 115-128` | `ws` (window size), `hs` (hop size) | CÓ (tính `padding_add` chính xác để khớp chia đều) | CÓ (`y.unfold(-1, self.ws, self.hs)`) | Overlap-Add sau đó unpad cắt bỏ đúng phần đã bù | **KHÔNG** |
| 12 | `ZFTurbo/Music-Source-Separation-Training`<br>https://github.com/ZFTurbo/Music-Source-Separation-Training | `1f700c386e0dd763fe0a57242bb9420dce987354` | Music Source Separation (BS/Mel-RoFormer, SCNet) | `utils/model_utils.py:218-230, 242-255` | `chunk_size` từ config, `step = chunk_size // num_overlap` | CÓ (`nn.functional.pad(part, (0, chunk_size - chunk_len), mode=pad_mode, value=0)`) | KHÔNG (`while i < mix.shape[1]: i += step`, lặp cả khi chunk trước đã phủ hết đuôi) | Overlap-Add chuẩn hóa bằng mảng tích lũy `counter` | **CÓ** |
| 13 | `Stability-AI/stable-audio-tools`<br>https://github.com/Stability-AI/stable-audio-tools | `3241adba4fc2a85cf5b29d9eb68d42f40a28e820` | Audio/Music Generation & Autoencoding | `stable_audio_tools/models/autoencoders.py:1053-1073` | `chunk_size = 128`, `overlap = 32`, `hop = 96` (đơn vị latent) | KHÔNG ("Anchor final chunk to signal end" né zero-pad) | CÓ (dừng chính xác tại `total_latents - chunk_size`) | Cắt bỏ nửa vùng overlap ở các biên trong (`half_overlap`) ghép nối | **KHÔNG** |
| 14 | `kuielab/mdx-net`<br>https://github.com/kuielab/mdx-net | `bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0` | Music Source Separation | `src/evaluation/separate.py:43-65` | `model.sampling_size`, `trim = model.trim`, `true_samples = sampling_size - 2*trim` | CÓ (`right_pad = true_samples + trim - (len % true_samples)`) | KHÔNG (bù dư ít nhất `true_samples`, sinh thêm chunk zero thừa rồi cắt đuôi) | Cắt bỏ viền trim và nối liên tiếp | **CÓ** |
| 15 | `m-bain/whisperX`<br>https://github.com/m-bain/whisperX | `b904f02b7e1f26fd10fb04840d655ff27e88e464` | Speech Transcription & VAD | `whisperx/vads/vad.py:33-51`, `whisperx/asr.py:384-408` | `chunk_size = 30s` (ranh giới động theo khoảng lặng VAD), overlap=0 | KHÔNG (cắt theo timestamp VAD thực tế) | CÓ (kết thúc ở đoạn VAD cuối cùng) | Ghép văn bản / word timestamps | **KHÔNG** |
| 16 | `nomadkaraoke/python-audio-separator`<br>https://github.com/nomadkaraoke/python-audio-separator | `4dd3477c0a8f5bfb0fb053c6ed444bb935cb150e` | Audio Source Separation Wrapper | `audio_separator/separator/audio_chunking.py:75-87, 118-123` | `chunk_duration_ms` (vd 600s), overlap=0 | KHÔNG (`end_ms = min(start_ms + dur, total)`) | CÓ (số chunk = `ceil(total / chunk_duration)`) | Ghép nối đơn giản (`combined += chunk`, không overlap) | **KHÔNG** |
| 17 | `facebookresearch/audiocraft`<br>https://github.com/facebookresearch/audiocraft | `896ec7c47f5e5d1e5aa1e4b260c4405328bf009d` | Music & Audio Generation | `audiocraft/modules/jasco_conditioners.py:153-157` | `max_frames_to_process`, overlap=0 | KHÔNG (cắt lát slice trực tiếp `wav[..., start:start + max]`) | CÓ (`while start < wav.shape[-1] - 1`) | Ghép mã (`torch.cat(codes)`) | **KHÔNG** |
| 18 | `declare-lab/TangoFlux`<br>https://github.com/declare-lab/TangoFlux | `164420faa2b3f8a28bb013ccde7006422a616fc7` | Text-to-Audio Generation | `tangoflux/generate_crpo_dataset.py:94-105` | Chia danh sách prompt theo GPU, không chia chunk waveform | KHÔNG | CÓ | Chia batch prompt | **KHÔNG** |
| 19 | `jik876/hifi-gan`<br>https://github.com/jik876/hifi-gan | `4769534d45265d52a904b850da5a622601885777` | Neural Vocoder | `inference.py:50-61` | Không chia chunk theo thời gian (xử lý toàn câu qua ConvTranspose1d) | KHÔNG | KHÔNG ÁP DỤNG | Single pass toàn câu | **KHÔNG** |
| 20 | `yxlu-0102/MP-SENet`<br>https://github.com/yxlu-0102/MP-SENet | `89932cfe90d1dacb8e170e4a331d762462c21792` | Speech Enhancement | `inference.py:47-60` | Không chia chunk theo thời gian (STFT/ISTFT toàn file) | KHÔNG | KHÔNG ÁP DỤNG | Single pass toàn file | **KHÔNG** |

---

## 2. Chi tiết từng claim khảo sát

### Claim 1: Demucs — Overlap-add với padding và không dừng sớm
- **Canonical URL:** `https://github.com/facebookresearch/demucs`
- **Version/Commit:** `e976d93ecc3865e5757426930257e200846a520a`
- **File & Dòng:** `demucs/apply.py:266, 278-279`
- **Trích ngắn (≤ 25 từ):** `offsets = range(0, length, stride) ... for offset in offsets: chunk = TensorChunk(mix, offset, segment_length)`
- **Mức tin cậy:** HIGH. Vòng lặp duyệt mọi offset `< length`, chunk cuối được đệm zero (`mix.padded`) và tính toán đầy đủ ngay cả khi phần lớn chunk nằm ngoài tín hiệu gốc. Pattern giống SkipChunk: **CÓ**.

### Claim 2: VoiceFixer — Non-overlapping concatenation không zero-pad đuôi
- **Canonical URL:** `https://github.com/haoheliu/voicefixer`
- **Version/Commit:** `aae2253c85f97a87b844b6832384de249c23ab37`
- **File & Dòng:** `voicefixer/base.py:118-138`
- **Trích ngắn (≤ 25 từ):** `while break_point < wav_10k.shape[0] + seg_length: segment = wav_10k[break_point - seg_length : break_point] ... res.append(out) ... out = torch.cat(res, -1)`
- **Mức tin cậy:** HIGH. Chunk dài 30s không overlap; đoạn đuôi lấy lát thực tế không đệm zero thành 30s đầy đủ, ghép bằng `torch.cat`. Pattern giống SkipChunk: **KHÔNG**.

### Claim 3: Denoiser — Stateful streaming buffer với flush riêng
- **Canonical URL:** `https://github.com/facebookresearch/denoiser`
- **Version/Commit:** `8afd7c166699bb3c8b2d95b6dd706f71e1075df0`
- **File & Dòng:** `denoiser/demucs.py:280-285, 306-308`
- **Trích ngắn (≤ 25 từ):** `while self.pending.shape[1] >= self.total_length: frame = self.pending[:, :self.total_length] ... out = self.feed(padding); return out[:, :pending_length]`
- **Mức tin cậy:** HIGH. Streaming duy trì buffer trượt, chỉ tính khi đủ `total_length`; phần dư được `flush()` pad zero rồi cắt trả đúng `pending_length`. Pattern giống SkipChunk: **KHÔNG**.

### Claim 4: Open-Unmix — STFT Wiener chunking dừng chính xác
- **Canonical URL:** `https://github.com/sigsep/open-unmix-pytorch`
- **Version/Commit:** `fb672c9584997c2b05e148eeaa65b4c23ed4693b`
- **File & Dòng:** `openunmix/model.py:299-301`
- **Trích ngắn (≤ 25 từ):** `while pos < nb_frames: cur_frame = torch.arange(pos, min(nb_frames, pos + wiener_win_len)) pos = int(cur_frame[-1]) + 1`
- **Mức tin cậy:** HIGH. Cửa sổ 300 frame STFT không overlap; lát cuối co lại theo `min(nb_frames, ...)` và vòng lặp dừng ngay khi phủ hết `nb_frames`. Pattern giống SkipChunk: **KHÔNG**.

### Claim 5: Asteroid — Unfold/Fold overlap-add chuẩn hóa
- **Canonical URL:** `https://github.com/asteroid-team/asteroid`
- **Version/Commit:** `eebbc76c731bfeeee355344c97a3d462bf795d7b`
- **File & Dòng:** `asteroid/dsp/overlap_add.py:92-102, 127-133`
- **Trích ngắn (≤ 25 từ):** `unfolded = torch.nn.functional.unfold(x.unsqueeze(-1), kernel_size=(self.window_size, 1), padding=(self.window_size, 0), stride=(self.hop_size, 1))`
- **Mức tin cậy:** HIGH. Phân đoạn và tái tạo qua `unfold`/`fold` chuẩn hóa, padding biên đối xứng để đảm bảo điều kiện NOLA. Pattern giống SkipChunk: **KHÔNG**.

### Claim 6: Descript Audio Codec (DAC) — Zero-pad chunk đuôi đầy đủ
- **Canonical URL:** `https://github.com/descriptinc/descript-audio-codec`
- **Version/Commit:** `c7cfc5d2647e26471dc394f95846a0830e7bec34`
- **File & Dòng:** `dac/model/base.py:206-208`
- **Trích ngắn (≤ 25 từ):** `for i in range_fn(0, nt, hop): x = audio_signal[..., i : i + n_samples] x = x.zero_pad(0, max(0, n_samples - x.shape[-1]))`
- **Mức tin cậy:** HIGH. Bước nhảy `hop`, lát cuối được zero-pad đầy đủ độ dài `n_samples` trước khi nén thành discrete codes. Pattern giống SkipChunk: **CÓ**.

### Claim 7: Vocos — Frame-level ISTFT synthesis fold
- **Canonical URL:** `https://github.com/charactr-platform/vocos`
- **Version/Commit:** `eb39abfc42c1dee4854d9b10d44dd7d4fd3b0e53`
- **File & Dòng:** `vocos/spectral_ops.py:61-63`
- **Trích ngắn (≤ 25 từ):** `y = torch.nn.functional.fold(ifft, output_size=(1, output_size), kernel_size=(1, self.win_length), stride=(1, self.hop_length))[:, 0, 0, pad:-pad]`
- **Mức tin cậy:** HIGH. ISTFT overlap-add vector hóa trên toàn chuỗi khung thời gian STFT, không chia chunk đa giây. Pattern giống SkipChunk: **KHÔNG**.

### Claim 8: DeepFilterNet — Real-time STFT delay compensation padding
- **Canonical URL:** `https://github.com/Rikorose/DeepFilterNet`
- **Version/Commit:** `7b14b895fe7fc42cab72b4a4c1e49c982bd6404b`
- **File & Dòng:** `DeepFilterNet/df/enhance.py:233, 248-249`
- **Trích ngắn (≤ 25 từ):** `audio = F.pad(audio, (0, n_fft)) ... d = n_fft - hop; audio = audio[:, d : orig_len + d]`
- **Mức tin cậy:** HIGH. Đệm `n_fft` mẫu zero để bù độ trễ thuật toán thời gian thực của STFT, sau đó cắt trả chính xác theo `orig_len`. Pattern giống SkipChunk: **KHÔNG**.

### Claim 9: AudioSep — Slicing trực tiếp bỏ viền
- **Canonical URL:** `https://github.com/Audio-AGI/AudioSep`
- **Version/Commit:** `944583f18b84589dc965de3ad77525c945334252`
- **File & Dòng:** `models/resunet.py:682-683, 699`
- **Trích ngắn (≤ 25 từ):** `while current_idx + WINDOW < L: chunk_in = mixtures[:, :, current_idx:current_idx + WINDOW] ... current_idx += NC`
- **Mức tin cậy:** HIGH. Cửa sổ 5s (1s lề trái, 3s giữa, 1s lề phải), bước nhảy 3s; cắt bỏ lề và gán trực tiếp mảng; không pad zero đuôi thành 5s. Pattern giống SkipChunk: **KHÔNG**.

### Claim 10: AudioLDM2 — Single-window latent generation
- **Canonical URL:** `https://github.com/haoheliu/AudioLDM2`
- **Version/Commit:** `b5786c5dc0ae8f766337fdc1b67ab6046586d14d`
- **File & Dòng:** `audioldm2/__main__.py:152-153`
- **Trích ngắn (≤ 25 từ):** `For AudioLDM2 we currently only support 10s of generation ... duration = 10`
- **Mức tin cậy:** HIGH. Mô hình sinh latent diffusion theo một cửa sổ cố định 10.24s, không có vòng lặp chia chunk thời gian cho long audio. Pattern giống SkipChunk: **KHÔNG**.

### Claim 11: BandSplitRNN-Pytorch — Padding chẵn và unpad chính xác
- **Canonical URL:** `https://github.com/amanteur/BandSplitRNN-Pytorch`
- **Version/Commit:** `f3375dc7c99633fd4756f2376a130e80c7b805f8`
- **File & Dòng:** `src/separator.py:72-74, 79, 128`
- **Trích ngắn (≤ 25 từ):** `padding_add = self.hs - (duration + self.padding_whole * 2 - self.ws) % self.hs ... y = y.unfold(-1, self.ws, self.hs)`
- **Mức tin cậy:** HIGH. Tính toán chính xác lượng zero-pad cần thiết để tín hiệu chia hết cho hop size, sau OLA cắt bỏ chính xác lượng đã đệm (`unpad`). Pattern giống SkipChunk: **KHÔNG**.

### Claim 12: Music-Source-Separation-Training (MSST) — Vòng lặp đệm zero và không dừng khi đã phủ
- **Canonical URL:** `https://github.com/ZFTurbo/Music-Source-Separation-Training`
- **Version/Commit:** `1f700c386e0dd763fe0a57242bb9420dce987354`
- **File & Dòng:** `utils/model_utils.py:218-226`
- **Trích ngắn (≤ 25 từ):** `while i < mix.shape[1]: part = mix[:, i:i + chunk_size] ... part = nn.functional.pad(part, (0, chunk_size - chunk_len), mode=pad_mode, value=0)`
- **Mức tin cậy:** HIGH. Vòng lặp tiến bước theo `step = chunk_size // num_overlap`. Khi phần đuôi còn lại ngắn hơn `chunk_size`, mã nguồn đệm zero (hoặc reflect) lên đủ `chunk_size` và suy luận thêm một chunk thừa ở đuôi ngay cả khi tín hiệu đã được phủ. Pattern giống SkipChunk: **CÓ**.

### Claim 13: Stable Audio Tools — Neo chunk cuối vào đuôi tín hiệu (Anchor to end)
- **Canonical URL:** `https://github.com/Stability-AI/stable-audio-tools`
- **Version/Commit:** `3241adba4fc2a85cf5b29d9eb68d42f40a28e820`
- **File & Dòng:** `stable_audio_tools/models/autoencoders.py:1053-1055`
- **Trích ngắn (≤ 25 từ):** `chunk_starts = list(range(0, total_latents - chunk_size + 1, hop_latents)) if chunk_starts[-1] != total_latents - chunk_size: chunk_starts.append(total_latents - chunk_size)`
- **Mức tin cậy:** HIGH. Thiết kế chủ đích neo chunk cuối vào đuôi tín hiệu (`total_latents - chunk_size`), tăng độ chồng lấp với chunk liền trước thay vì zero-pad đuôi. Pattern giống SkipChunk: **KHÔNG**.

### Claim 14: MDX-Net — Bù đệm vượt đuôi và sinh chunk zero thừa
- **Canonical URL:** `https://github.com/kuielab/mdx-net`
- **Version/Commit:** `bbd46dbf2ceb26c3fbfbe412b5159bce2366c9c0`
- **File & Dòng:** `src/evaluation/separate.py:43-50, 64-65`
- **Trích ngắn (≤ 25 từ):** `right_pad = true_samples + model.trim - ((mix.shape[-1]) % true_samples) ... num_chunks = mixture.shape[-1] // true_samples`
- **Mức tin cậy:** HIGH. Đệm đuôi ít nhất `true_samples`, dẫn đến việc tạo thêm chunk zero ở đuôi rồi cắt bỏ sau khi ghép (`[:, :mix.shape[-1]]`). Pattern giống SkipChunk: **CÓ**.

### Claim 15: WhisperX — Cắt đoạn động theo VAD
- **Canonical URL:** `https://github.com/m-bain/whisperX`
- **Version/Commit:** `b904f02b7e1f26fd10fb04840d655ff27e88e464`
- **File & Dòng:** `whisperx/vads/vad.py:33-35`, `whisperx/asr.py:384`
- **Trích ngắn (≤ 25 từ):** `for seg in segments: if seg.end - curr_start > chunk_size and curr_end - curr_start > 0: merged_segments.append(...)`
- **Mức tin cậy:** HIGH. Chia đoạn động theo khoảng lặng giọng nói phát hiện bởi VAD (ngưỡng 30s), không zero-pad waveform đuôi. Pattern giống SkipChunk: **KHÔNG**.

### Claim 16: Python-Audio-Separator — Chia đoạn thời lượng lớn không overlap
- **Canonical URL:** `https://github.com/nomadkaraoke/python-audio-separator`
- **Version/Commit:** `4dd3477c0a8f5bfb0fb053c6ed444bb935cb150e`
- **File & Dòng:** `audio_separator/separator/audio_chunking.py:75-79, 122`
- **Trích ngắn (≤ 25 từ):** `for i in range(num_chunks): start_ms = i * self.chunk_duration_ms; end_ms = min(start_ms + self.chunk_duration_ms, total_duration_ms); chunk = audio[start_ms:end_ms]`
- **Mức tin cậy:** HIGH. Chia file âm thanh dài (vd 10 phút) thành các đoạn không overlap, đoạn đuôi lấy đúng thời lượng còn lại không đệm, ghép nối tuần tự `combined += chunk`. Pattern giống SkipChunk: **KHÔNG**.

### Claim 17: AudioCraft — Xử lý đoạn dài qua lát cắt tuần tự
- **Canonical URL:** `https://github.com/facebookresearch/audiocraft`
- **Version/Commit:** `896ec7c47f5e5d1e5aa1e4b260c4405328bf009d`
- **File & Dòng:** `audiocraft/modules/jasco_conditioners.py:153-156`
- **Trích ngắn (≤ 25 từ):** `while start < wav.shape[-1] - 1: wav_chunk = wav[..., start: start + max_frames_to_process]; codes.append(self._extract_coarse_drum_codes(wav_chunk, self.sample_rate)[0])`
- **Mức tin cậy:** HIGH. Xử lý track dài bằng cách cắt lát theo `max_frames_to_process`, không đệm zero ở đuôi, ghép tensor mã hóa bằng `torch.cat`. Pattern giống SkipChunk: **KHÔNG**.

### Claim 18: TangoFlux — Text-to-Audio cố định độ dài
- **Canonical URL:** `https://github.com/declare-lab/TangoFlux`
- **Version/Commit:** `164420faa2b3f8a28bb013ccde7006422a616fc7`
- **File & Dòng:** `tangoflux/generate_crpo_dataset.py:94-105`
- **Trích ngắn (≤ 25 từ):** `def split_into_chunks(data, num_chunks): avg = len(data) // num_chunks ... end = (i + 1) * avg if i != num_chunks - 1 else len(data)`
- **Mức tin cậy:** HIGH. Mô hình sinh âm thanh từ văn bản theo thời lượng cố định; logic chunking trong repo chỉ dùng để phân chia batch prompt giữa các GPU, không chia chunk waveform. Pattern giống SkipChunk: **KHÔNG**.

### Claim 19: HiFi-GAN — Xử lý toàn câu trong một forward pass
- **Canonical URL:** `https://github.com/jik876/hifi-gan`
- **Version/Commit:** `4769534d45265d52a904b850da5a622601885777`
- **File & Dòng:** `inference.py:50-55`
- **Trích ngắn (≤ 25 từ):** `for i, filname in enumerate(filelist): ... x = get_mel(wav.unsqueeze(0)); y_g_hat = generator(x)`
- **Mức tin cậy:** HIGH. Vocoder tích chập hoàn toàn (fully convolutional) xử lý toàn bộ spectrogram của câu thoại mà không chia chunk thời gian. Pattern giống SkipChunk: **KHÔNG**.

### Claim 20: MP-SENet — Speech enhancement phổ toàn file
- **Canonical URL:** `https://github.com/yxlu-0102/MP-SENet`
- **Version/Commit:** `89932cfe90d1dacb8e170e4a331d762462c21792`
- **File & Dòng:** `inference.py:51-54`
- **Trích ngắn (≤ 25 từ):** `noisy_amp, noisy_pha, noisy_com = mag_pha_stft(...) amp_g, pha_g, com_g = model(noisy_amp, noisy_pha) audio_g = mag_pha_istft(...)`
- **Mức tin cậy:** HIGH. Mô hình tăng cường tiếng nói xử lý biên độ và pha qua STFT toàn file âm thanh trong một lượt, không có vòng lặp chia chunk thời gian. Pattern giống SkipChunk: **KHÔNG**.

---

## 3. Mục UNVERIFIED

- **Tác động cảm nhận và đo lường định lượng của chunk đuôi trên các mô hình khác SonicMaster:** Hiện chỉ ghi nhận được sự hiện diện của pattern lặp/đệm đuôi trong mã nguồn thực tế tại các commit ghim (`demucs`, `MSST`, `mdx-net`, `descript-audio-codec`). Khảo sát này thuần túy đọc mã nguồn, chưa có phép đo chất lượng âm thanh (SDR, PQ, FAD) hay runtime cô lập trên phần cứng Kaggle T4 cho các mô hình này.
- **DiffRhythm:** Repository `asir2024/DiffRhythm` hiện không clone được trực tiếp qua URL công khai ban đầu (trả lỗi repository not found), do đó không đưa vào danh sách 20 repo kiểm chứng trực tiếp.

---

## 4. Tự kiểm tra (SELF-CHECK) 3 claims ngẫu nhiên

Chọn ngẫu nhiên 3 claims: **Claim 1 (Demucs)**, **Claim 12 (MSST)**, **Claim 13 (Stable Audio Tools)**.

1. **Claim 1 (Demucs):**
   - Vị trí: `ext/demucs/demucs/apply.py:266, 278-279`.
   - Đối chiếu mã nguồn tại commit `e976d93ecc3865e5757426930257e200846a520a`:
     - Dòng 266: `offsets = range(0, length, stride)`
     - Dòng 278: `for offset in offsets:`
     - Dòng 279: `    chunk = TensorChunk(mix, offset, segment_length)`
   - Kết luận kiểm chứng: **PASS**.

2. **Claim 12 (Music-Source-Separation-Training):**
   - Vị trí: `ext/Music-Source-Separation-Training/utils/model_utils.py:218-226`.
   - Đối chiếu mã nguồn tại commit `1f700c386e0dd763fe0a57242bb9420dce987354`:
     - Dòng 218: `while i < mix.shape[1]:`
     - Dòng 220: `    part = mix[:, i:i + chunk_size].to(device)`
     - Dòng 226: `    part = nn.functional.pad(part, (0, chunk_size - chunk_len), mode=pad_mode, value=0)`
   - Kết luận kiểm chứng: **PASS**.

3. **Claim 13 (Stable Audio Tools):**
   - Vị trí: `ext/stable-audio-tools/stable_audio_tools/models/autoencoders.py:1053-1055`.
   - Đối chiếu mã nguồn tại commit `3241adba4fc2a85cf5b29d9eb68d42f40a28e820`:
     - Dòng 1053: `chunk_starts = list(range(0, total_latents - chunk_size + 1, hop_latents))`
     - Dòng 1054: `if chunk_starts[-1] != total_latents - chunk_size:`
     - Dòng 1055: `    chunk_starts.append(total_latents - chunk_size)`
   - Kết luận kiểm chứng: **PASS**.

**Tổng kết SELF_CHECK: 3/3 PASS.**
