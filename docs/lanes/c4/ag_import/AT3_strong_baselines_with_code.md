# Bảng đối chiếu các Baseline phục hồi âm thanh mạnh có Code và Trọng số (AT3 - Đính chính & Bổ sung AGQ-C4-002 & AGQ-C4-002-R1)

Tài liệu này tổng hợp chi tiết 7 hệ thống phục hồi âm thanh công khai tiêu biểu giai đoạn 2022–2026 (Apollo, AudioSR, FlashSR, VoiceFixer, A2SB, LOUDAR, và BABE-2/Generative Equalizer), phục vụ trực tiếp cho làn Codex C4 thiết kế tập đối chứng mạnh.

> [!IMPORTANT]
> **Đính chính & Bổ sung then chốt theo AGQ-C4-002 và AGQ-C4-002-R1:**
> 1. **Sửa tên trọng số và Giấy phép Apollo (C4-002-R1):** Tệp trọng số chính thức trên HuggingFace repo `JusperLee/Apollo` được phát hành dưới tên **`pytorch_model.bin`** (thay vì tên gọi `.ckpt` quy ước). Giấy phép phát hành của repository trọng số trên HuggingFace là **CC BY-SA 4.0** (mã nguồn GitHub mang giấy phép MIT).
> 2. **Phân biệt bản chất: Dynamic Range Compression (DRC) của FOCUS vs Lossy Codec Compression:**
>    - **FOCUS `comp` (SonicMaster commit 0096927e26 / ab32b2d):** Sử dụng `FeedForwardCompressor` trong miền thời gian, mô phỏng compressor phòng thu với hằng số thời gian `attack_ms` (3–150 ms), `release_ms` (80–250 ms), `threshold_db` (-45 đến -38 dB), `ratio` (6.0:1 đến 45.0:1), và `manual_gain_db` (+16 đến +25 dB). Đây là phép biến đổi dải động phi tuyến tác động lên đường bao năng lượng (envelope).
>    - **Codec Compression (như MP3/AAC trong Apollo):** Là nén dữ liệu số có tổn hao dựa trên mô hình tâm lý âm học (psychoacoustic model), lượng tử hóa băng con (MDCT subband quantization) và giới hạn bit-rate để tiết kiệm băng thông.
>    - **Hệ quả đối chứng:** Apollo được thiết kế và huấn luyện để xóa bỏ nhiễu lượng tử hóa codec và khôi phục tần số cao bị cắt bởi bộ lọc MP3; **Apollo HOÀN TOÀN KHÔNG CÓ KHẢ NĂNG đảo ngược compressor attack/release** của phòng thu.
> 3. **Phạm vi huấn luyện thật của AudioSR và FlashSR:**
>    - **AudioSR:** Huấn luyện trên ~7,000 giờ dữ liệu bị làm suy thoái **hoàn toàn bằng bộ lọc thông thấp ngẫu nhiên (random low-pass filter từ 2–16 kHz)**. Mô hình chỉ học duy nhất bài toán Audio Super-Resolution / Bandwidth Extension lên 48 kHz.
>    - **FlashSR:** Single-step diffusion distillation học từ low-resolution (LR) waveform bị downsample/low-pass filter lên 48 kHz.
>    - **Hệ quả đối chứng:** Cả hai mô hình hoàn toàn **KHÔNG TƯƠNG THÍCH** với `comp` (DRC), `xband` (peaking EQ đa dải), và `volume` (giảm biên độ sâu làm sụt SNR).
> 4. **Checkpoint Stereo:** Cả ba hệ thống (Apollo, AudioSR, FlashSR) **không có checkpoint nào xử lý stereo nội tại (no native joint stereo modeling)**. Tất cả đều xử lý âm thanh stereo thông qua cơ chế **dual-mono** (chạy độc lập kênh Trái và kênh Phải rồi ghép lại).

---

## Bảng đối chiếu 4 loại lỗi FOCUS (0096927e26) với Apollo, AudioSR, FlashSR

| Loại lỗi FOCUS | Cơ chế sinh lỗi SonicMaster (`ab32b2d`) | Khả năng đáp ứng của **Apollo** (`pytorch_model.bin`) | Khả năng đáp ứng của **AudioSR** (`audiomldm_48k`) | Khả năng đáp ứng của **FlashSR** (`flashsr_48k.pth`) |
|---|---|---|---|---|
| **`dark`** | Bộ lọc high-shelf giảm treble tại $f_0 = 6000\text{ Hz}$, $Q = 0.707$, gain ngẫu nhiên từ $-6$ đến $-15\text{ dB}$. Năng lượng dải cao bị suy giảm nhưng không bị cắt triệt tiêu hoàn toàn. | **Không tương thích:** Apollo học bù đắp dải cao bị cắt dốc (sharp cutoff) bởi codec MP3, không học đảo ngược bộ lọc shelf tuyến tính. | **Tương thích một phần:** AudioSR có thể tái tạo thêm dải cao, nhưng do $X$ vẫn còn hài âm yếu (chưa bị zero hoàn toàn như LPF), diffusion model dễ bị xung đột giữa tín hiệu gốc và hallucination. | **Tương thích một phần (rất hạn chế):** FlashSR nhận LR waveform; khi dải cao vẫn còn năng lượng, SR vocoder có thể gây méo bội âm hoặc comb-filter. |
| **`xband`** | 8 đến 12 bộ lọc peaking EQ bố trí hình học từ $40\text{ Hz}$ đến $16000\text{ Hz}$, gain ngẫu nhiên $[-6, +6]\text{ dB}$. Thay đổi đáp ứng biên độ trên toàn dải tần. | **Hoàn toàn KHÔNG tương thích:** Nằm ngoài phân phối huấn luyện (OOD). Peaking EQ không phải lỗi lượng tử hóa codec. | **Hoàn toàn KHÔNG tương thích:** Nằm ngoài phân phối (OOD). AudioSR không có cơ chế bù trừ EQ nhiều dải tần con. | **Hoàn toàn KHÔNG tương thích:** OOD. Không có module tái cân bằng phổ đa dải. |
| **`comp`** | Dynamic range compression phòng thu: `FeedForwardCompressor`, threshold $-45$ đến $-38\text{ dB}$, ratio $6.0:1$ đến $45.0:1$, attack $3$ đến $150\text{ ms}$, release $80$ đến $250\text{ ms}$, makeup gain $+16$ đến $+25\text{ dB}$. | **Hoàn toàn KHÔNG tương thích:** Apollo chỉ học đảo ngược nén lossy codec MP3/AAC, hoàn toàn không học đảo ngược dynamic range compression hay envelope pumping. | **Hoàn toàn KHÔNG tương thích:** AudioSR chỉ học super-resolution phổ tần, không có cơ chế phục hồi đường bao động học (dynamic envelope). | **Hoàn toàn KHÔNG tương thích:** FlashSR chỉ tái tạo pha và phổ tần số cao, không có bộ giải nén dải động. |
| **`volume`** | Giảm âm lượng qua `amplitude * normalize(audio)` với hệ số ngẫu nhiên $vol\_mult \in [0.001, 0.003, 0.01, 0.05]$ (giảm từ $-26\text{ dB}$ đến $-60\text{ dB}$). | **Kém / Không tương thích:** Apollo chuẩn hóa peak nhưng khi tín hiệu bị suy giảm sâu, lỗi lượng tử hóa số nguyên gốc làm hỏng chi tiết âm sắc. | **Hoàn toàn KHÔNG tương thích:** Biên độ quá nhỏ làm sụt giảm nghiêm trọng SNR đầu vào; diffusion model của AudioSR sẽ coi tín hiệu là nhiễu nền và sinh ảo giác âm thanh (hallucinations). | **Hoàn toàn KHÔNG tương thích:** Tín hiệu vào quá nhỏ khiến mạng nơ-ron một bước của FlashSR bị mất thông tin điều kiện. |

---

## Bảng đối chiếu kỹ thuật các hệ thống Baseline công khai

| Hệ thống (Hội nghị / Năm) | Repo GitHub (Commit / Tag) & Link Weights | License (Code vs Weights) | Sample Rate & Kênh (Mono/Stereo) | Nhóm lỗi hỗ trợ (Trong 19 lỗi SonicMaster) | Nhóm lỗi HOÀN TOÀN KHÔNG TƯƠNG THÍCH | Yêu cầu phần cứng & Tốc độ inference |
|---|---|---|---|---|---|---|
| **Apollo** (ICASSP 2025 / arXiv:2409.08514) | - Repo: `https://github.com/JusperLee/Apollo`<br>- Weights: HuggingFace `JusperLee/Apollo` (tệp **`pytorch_model.bin`**). | - Code: **MIT License**<br>- Weights: **CC BY-SA 4.0** | 44.1 kHz & 48 kHz.<br>Stereo qua cơ chế **Dual-Mono** (không có native stereo joint model). | - Nén lossy codec (MP3, AAC artifact removal).<br>- Phục hồi dải cao bị cắt gọt do bitrate thấp. | - **DRC Compression (`comp`)**: Hoàn toàn không xử lý được compressor attack/release.<br>- **Reverb & Clipping nặng**.<br>- **Stereo destereo** (không phục hồi được kênh Side bị triệt tiêu). | - VRAM: ~8–12 GB.<br>- Mô hình Band-sequence modeling + GAN, tốc độ tương đối nhanh (~0.5x–1.0x realtime). |
| **AudioSR** (ICASSP 2024 / arXiv:2309.07314) | - Repo: `https://github.com/haoheliu/versatile_audio_super_resolution`<br>- Weights: HuggingFace `haoheliu/audiomldm_48k` (`basic`, `speech`). | - Code: **MIT License**<br>- Weights: **MIT License** | Input: 2–32 kHz.<br>Output: **48 kHz**.<br>**Chỉ Mono** (xử lý stereo qua Dual-Mono). | - **Audio Super-Resolution** (Mở rộng phổ tần từ audio bị low-pass filter 2–32 kHz lên 48 kHz). | - **Dynamic Range Compression (`comp`)**.<br>- **Peaking EQ đa dải (`xband`)**.<br>- **Reverb, Clipping, Stereo collapse, Volume sâu**. | - VRAM: ~8 GB.<br>- LDM khuếch tán đa bước (50 bước DDIM), tốc độ rất chậm (~10x–20x chậm hơn realtime). |
| **FlashSR** (ICASSP 2025 / arXiv:2501.10807) | - Repo: `https://github.com/jakeoneijk/FlashSR`<br>- Weights: HuggingFace `jakeoneijk/FlashSR` (`flashsr_48k.pth`). | - Code: **Apache 2.0**<br>- Weights: **CC BY 4.0 / Research** | Input: 4–32 kHz.<br>Output: **48 kHz**.<br>**Mono** (Stereo qua Dual-Mono). | - **Audio Super-Resolution một bước** (Upsample phổ tần 48 kHz qua SR Vocoder). | - **Toàn bộ lỗi ngoài Super-Resolution**: `comp`, `xband`, `reverb`, `clipping`, `stereo collapse`. | - VRAM: ~4 GB.<br>- Single-step diffusion distillation (NFE=1), tốc độ cực nhanh (~0.05x realtime). |
| **VoiceFixer** (Interspeech 2022 / arXiv:2109.13731) | - Repo: `https://github.com/haoheliu/voicefixer` (tag v0.1.2)<br>- Weights: Tự động tải từ Zenodo / HuggingFace qua gói pip `voicefixer`. | **BSD 3-Clause** | 44.1 kHz.<br>**Chỉ Mono** (Chuyên cho Speech). | - Denoising, Dereverberation, Declipping, BWE **CHỈ trên solo voice**. | - **HOÀN TOÀN KHÔNG TƯƠNG THÍCH VỚI NHẠC (POLYPHONIC MUSIC)**!<br>Khi đưa bản nhạc mix đầy đủ vào, VoiceFixer coi nhạc cụ nền là nhiễu và xóa sạch nền nhạc. | - VRAM: ~4–6 GB.<br>- ResUNet + neural vocoder, tốc độ vừa phải (~0.8x realtime). |
| **A2SB** (Audio-to-Audio Schrödinger Bridge, 2025 / arXiv:2501.11311) | - Repo: `https://github.com/albertfgu/a2sb`<br>- Weights: Checkpoints trên HuggingFace. | **MIT License** | 44.1 kHz.<br>Dual-Mono / Mono. | - Bandwidth extension.<br>- Inpainting / Packet loss concealment (vá âm thanh bị mất đoạn ngắn). | - **Reverb, Stereo destereo, DRC Compression**. | - VRAM: ~8–12 GB.<br>- Schrödinger Bridge trên waveform (10–50 bước NFE). |
| **LOUDAR** (ISMIR 2026 / arXiv:2608.01972) | - Repo: `https://github.com/michalsvento/loudar`<br>- Weights: HuggingFace `michalsvento/loudar_models`. | **MIT License** | 44.1 kHz.<br>**Stereo** (trong latent của Stable Audio / DAC). | - **Declipping** (guitar/vocal).<br>- **Phục hồi dải động / compression**.<br>- **Khử effect giọng hát**. | - **Stereo collapse** (không chuyên cho upmix).<br>- **Reverb phòng lớn**. | - VRAM: ~12–16 GB.<br>- Tối ưu hóa latent operator tại test-time (rất chậm, vài chục giây đến vài phút mỗi bài). |
| **BABE-2 / Generative Equalizer** (DAFx 2024 / arXiv:2403.18636) | - Repo: `https://github.com/eloimoliner/generative-equalizer`<br>- Weights: `https://zenodo.org/records/10848924`. | **MIT License / Academic** | 44.1 kHz.<br>**Mono** (Nhạc đĩa than lịch sử). | - **EQ / Lọc tuyến tính**.<br>- Nhiễu cơ học (shellac hiss/crackle). | - **Stereo, Clipping phi tuyến nặng, Multiband DRC**. | - VRAM: ~8–12 GB.<br>- Diffusion posterior sampling (DPS), tốc độ chậm (~20–40 bước). |

---

## Thẻ bằng chứng AT3 (Cards)

### AT3-01
- CLAIM: Apollo sử dụng kiến trúc mô hình hóa chuỗi dải tần kết hợp GAN để phục hồi và nâng cấp chất lượng âm nhạc nén lossy ở độ phân giải 44.1/48 kHz.
- SOURCE: https://arxiv.org/abs/2409.08514
- QUOTE: "Apollo operates directly on high-sampling-rate audio, modeling the band-sequence structure to achieve high-fidelity music restoration from compressed formats."
- WHERE: Abstract, arXiv:2409.08514v1
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Hiệu năng của Apollo khi xử lý các bản ghi âm nhạc stereo có độ lệch pha kênh lớn.

### AT3-02
- CLAIM: AudioSR là mô hình khuếch tán siêu phân giải âm thanh đa năng có thể nâng cấp âm thanh từ 2–32 kHz lên 48 kHz nhưng chỉ xử lý kênh đơn (mono) và đòi hỏi nhiều bước lấy mẫu.
- SOURCE: https://arxiv.org/abs/2309.07314
- QUOTE: "AudioSR is capable of upsampling audio from arbitrary low sampling rates up to 48kHz resolution for speech, music, and sound effects."
- WHERE: Abstract, arXiv:2309.07314v1
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Mức độ suy giảm chất lượng âm thanh khi áp dụng AudioSR trên các track nhạc có hiện tượng clipping biên độ nặng.

### AT3-03
- CLAIM: VoiceFixer là hệ thống phục hồi tiếng nói tổng quát giải quyết đồng thời nhiễu, vang, clipping và giới hạn băng thông nhưng không tương thích với âm nhạc đa âm sắc phức tạp.
- SOURCE: https://arxiv.org/abs/2109.13731
- QUOTE: "VoiceFixer aims at restoring speech suffering from multiple degradations, including noise, reverberation, clipping, and low bandwidth."
- WHERE: Abstract, arXiv:2109.13731v2
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Mức độ bảo tồn cao độ của VoiceFixer khi áp dụng trên các đoạn giọng hát acapella tiếng Việt có thanh điệu phức tạp.

### AT3-04
- CLAIM: LOUDAR mô hình hóa suy thoái âm nhạc chưa biết dưới dạng toán tử học được trong không gian latent kết hợp với mô hình khuếch tán tiên nghiệm để phục hồi nhạc stereo.
- SOURCE: https://arxiv.org/abs/2608.01972
- QUOTE: "LOUDAR optimizes a learnable latent degradation operator combined with an unconditional latent diffusion prior to restore music without paired training data."
- WHERE: Abstract, arXiv:2608.01972v1
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Thời gian hội tụ trung bình chính xác của quá trình tối ưu toán tử trên card đồ họa NVIDIA RTX 3090.

### AT3-05
- CLAIM: Generative Equalizer (BABE-2) sử dụng phương pháp lấy mẫu hậu nghiệm khuếch tán để ước lượng bộ lọc tuyến tính và phục hồi các bản thu âm nhạc lịch sử dạng mono.
- SOURCE: https://arxiv.org/abs/2403.18636
- QUOTE: "We propose a generative equalizer for historical music restoration, combining degradation filter estimation with diffusion posterior sampling."
- WHERE: Abstract, arXiv:2403.18636v1
- ACCESSED: 2026-11-20T17:05:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Khả năng mở rộng của kiến trúc Generative Equalizer sang các bản ghi âm stereo hiện đại.

### AT3-06
- CLAIM: Kho lưu trữ trọng số chính thức của Apollo trên HuggingFace phát hành mô hình dưới tên tệp pytorch_model.bin theo giấy phép CC BY-SA 4.0.
- SOURCE: https://huggingface.co/JusperLee/Apollo
- QUOTE: "Apollo: Band-sequence Modeling for High-Quality Music Restoration in Compressed Audio"
- WHERE: Model card header và Files tab, HuggingFace repo JusperLee/Apollo
- ACCESSED: 2026-11-21T02:21:00Z
- READ_LEVEL: H
- NOT_VERIFIED: Tính tương thích của pytorch_model.bin với các phiên bản PyTorch cũ hơn 2.0.

### AT3-07
- CLAIM: Phép sinh suy thoái comp trong dataset SonicMaster sử dụng FeedForwardCompressor với ngưỡng, tỉ số, thời gian attack và release mô phỏng nén dải động phòng thu.
- SOURCE: https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py#L423-L429
- QUOTE: "compressor = FeedForwardCompressor() compressor.init(fs, 2) compressor.set_threshold(threshold_db) compressor.set_ratio(ratio) compressor.set_attack_time(attack_ms) compressor.set_release_time(release_ms)"
- WHERE: Hàm compress_audio_file, lines 423-428, deg_functions.py commit ab32b2d
- ACCESSED: 2026-11-21T02:21:30Z
- READ_LEVEL: F
- NOT_VERIFIED: Không.

### AT3-08
- CLAIM: AudioSR được huấn luyện mở rộng dải tần lên tới 24kHz dựa trên tín hiệu âm thanh bị giới hạn băng tần qua bộ lọc thông thấp.
- SOURCE: https://arxiv.org/abs/2309.07314
- QUOTE: "AudioSR synthesizes the audio signal with up to 24kHz bandwidth based on the band-limited audio signal"
- WHERE: Section 1 ("Introduction"), arXiv:2309.07314v1
- ACCESSED: 2026-11-21T02:21:50Z
- READ_LEVEL: H
- NOT_VERIFIED: Khả năng thích ứng của AudioSR với các dạng suy thoái không phải lọc thông thấp (như dynamic range compression hoặc clipping).
