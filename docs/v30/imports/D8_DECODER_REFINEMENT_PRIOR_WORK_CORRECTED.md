# D8: Prior Work on Audio Codec and VAE Decoder Refinement, Replacement, and Vocal Restoration (Corrected)

## Research Question
What prior methods, architectures, and community practices exist for fine-tuning or replacing audio VAE/codec decoders (e.g., Oobleck in Stable Audio, DAC, EnCodec, Vocos, BigVGAN), applying post-decode enhancers, or dedicated singing voice restoration to preserve vocal clarity and high-frequency transients, and what are their verified training costs, hardware configurations, and domain boundaries?

---

## 1. Summary of Corrected Evidence

1. **Decoder Fine-Tuning and Latent Alignment**:
   - **DisCoder (Lanzendörfer et al., arXiv:2502.12759v1)**: Demonstrates fine-tuning a pre-trained Descript Audio Codec (DAC) decoder to synthesize 44.1 kHz music from mel-spectrograms. The DAC decoder is kept frozen during the first $10^5$ steps to align the latent space, and subsequently unfrozen for end-to-end fine-tuning, significantly improving reconstruction fidelity.
   - **Stable Audio Autoencoder (Oobleck) (Evans et al., arXiv:2404.10301v2 / `stable_audio_tools`)**: Employs a continuous variational autoencoder operating on 44.1 kHz stereo audio with Snake activations ($\beta$ parameter). The pre-trained autoencoder required ~16,000 GPU hours. While the decoder class is open in `stable-audio-tools`, exact empirical fine-tuning protocols (e.g., freeze-encoder step counts) and their specific impact on singing vocals have not been published in formal peer-reviewed literature; training costs for custom fine-tuning are designated **UNKNOWN**.
2. **Drop-In Fourier and Anti-Aliased Vocoder Decoders**:
   - **Vocos (Siuzdak, arXiv:2306.00814v2)**: Replaces time-domain codec decoders with a ConvNeXt backbone and Inverse Short-Time Fourier Transform (ISTFT) synthesis head. At 7.9M parameters, it acts as a drop-in replacement for EnCodec 24 kHz tokens, training in 2M iterations on LibriTTS and eliminating periodic pitch buzz.
   - **BigVGAN-v2 (Lee et al., arXiv:2206.04658 / NVIDIA repo 2024)**: Non-autoregressive neural vocoder using anti-aliased Snake activations and a multi-scale sub-band CQT discriminator up to 44 kHz (512x upsampling). Pre-trained checkpoints were trained for 5,000,000 steps on multi-GPU A100 setups, recovering sharp transients and expressive harmonics.
   - **APNet2 (Yang et al., arXiv:2311.11545v1)**: Predicts amplitude and phase spectra directly with a ConvNeXt v2 backbone, reconstructing 22.05 kHz speech via ISTFT. Trained for 2M steps on a single NVIDIA RTX 2080Ti GPU on LJSpeech.
3. **Post-Decode Enhancement & Singing Voice Restoration**:
   - **VoiceFixer (Liu et al., arXiv:2109.13731v2, Interspeech 2022)**: Two-stage analysis-synthesis restorer (ResUNet spectrogram estimation followed by a TFGAN neural vocoder) evaluated on speech restoration (clipping, reverberation, low-pass, additive noise). Does not represent a validated singing voice music restoration model.
   - **Hierarchical Singing Voice Diffusion (Takahashi et al., arXiv:2305.10746v1)**: Multi-rate hierarchical diffusion vocoder specifically tailored for singing voices, decoupling fundamental pitch contours from delicate high-frequency vocal transients.
   - **AudioSR (Liu et al., arXiv:2309.07314v1)**: External post-decode super-resolution enhancer using latent diffusion to predict missing high-frequency spectrum up to 48 kHz.

---

## 2. Claim Table (Max 8 Claims)

| Claim ID | Method / Model | Canonical Source | Version / Date | Section / Lines Verified | Verbatim Quote (<= 25 words) | Refinement / Replacement Mechanism | Documented Training Cost & Hardware | Target Domain & Quality Impact | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| D8-1 | DisCoder (Fine-Tuned DAC Decoder) | `https://arxiv.org/abs/2502.12759` | arXiv:2502.12759v1 (Feb 2025) | Section IV.A (Training) | *"By unfreezing the DAC decoder after 10 5 steps and setting λ dac = 0, the fidelity of the reconstructed audio was significantly improved."* | Freezes DAC decoder for $10^5$ steps to align latent space from mel-spectrogram, then unfreezes DAC decoder for end-to-end fine-tuning. | AdamW, $\text{lr}=10^{-4}$ with exponential decay $\gamma=0.9995$, batch 16,384 frames (0.37s) on MTG-Jamendo & LibriTTS 44.1 kHz. Hardware: UNKNOWN. | 44.1 kHz polyphonic music and speech; recovers missing phase detail. | HIGH |
| D8-2 | Vocos (EnCodec Drop-In Decoder) | `https://arxiv.org/abs/2306.00814` | arXiv:2306.00814v2 (June 2023) | Section 4 (Audio reconstruction), Section 3.2 | *"Vocos trained to reconstruct EnCodec tokens can act as a drop-in replacement for EnCodec’s decoder"* | Replaces time-domain Conv1D decoder with ConvNeXt backbone + ISTFT synthesis head. 7.9M params matching EnCodec 24 kHz. | 2M iterations, batch size 16, AdamW initial $\text{lr}=5 \times 10^{-4}$ with cosine decay, trained on LibriTTS. Evaluated on NVIDIA A100. | Speech tokens; eliminates metallic noise and pitch artifacts from EnCodec. | HIGH |
| D8-3 | BigVGAN-v2 (Anti-Aliased Vocoder) | `https://github.com/NVIDIA/BigVGAN` / `https://arxiv.org/abs/2206.04658` | Repository Release v2.4 (Sep 2024) / ICLR 2023 | Repository README (Training Details), Sec. 3 | *"BigVGAN-v2 is trained using a multi-scale sub-band CQT discriminator and a multi-scale mel spectrogram loss"* | Non-autoregressive fully convolutional decoder with anti-aliased Snake activations and sub-band CQT discriminator up to 44 kHz (512x upsampling). | 5M steps, batch size 32, segment size 16,384 on multi-GPU A100 clusters (configs allow batch 4 on single 80GB A100). | Multilingual speech, singing vocals, and instruments; sharp transient recovery. | HIGH |
| D8-4 | Stable Audio Autoencoder (Oobleck) | `https://arxiv.org/abs/2404.10301` / `https://github.com/Stability-AI/stable-audio-tools` | arXiv:2404.10301v2 (TASLP 2024) / commit `3241adba` | Section 2.1 (Autoencoder), Section 4.3 | *"The bottleneck of the autoencoder is parameterized as a variational autoencoder (VAE) to provide a continuous, normalized latent space"* | Continuous VAE operating on raw 44.1 kHz stereo audio with Snake activations. Decoder fine-tuning protocol: UNKNOWN in academic literature. | Pre-training: ~16,000 GPU hours (§2.1 Footnote 4). Custom decoder fine-tuning cost: UNKNOWN. | 44.1 kHz stereo music; provides continuous latent representation. | HIGH |
| D8-5 | VoiceFixer (Speech Restorer) | `https://arxiv.org/abs/2109.13731` / `https://github.com/haoheliu/voicefixer` | Interspeech 2022 / arXiv:2109.13731v2 | Section 3.2.2 (Neural Vocoder), App. B.1 | *"The synthesis stage is realized by a neural vocoder that synthesizes the mel spectrogram into waveform as denoted in Equation 15"* | Two-stage analysis-synthesis: ResUNet spectrogram estimation followed by a TFGAN neural vocoder for speech restoration. | Adam ($\beta_1=0.5, \beta_2=0.999$, initial $\text{lr}=3 \times 10^{-4}$); hardware and GPU hours: UNKNOWN. | Degraded speech (clipping, reverb, noise, low-pass); unverified for singing music. | HIGH |
| D8-6 | Hierarchical Singing Voice Diffusion | `https://arxiv.org/abs/2305.10746` | arXiv:2305.10746v1 (May 2023) | Abstract, Section 2 (Methodology) | *"hierarchical diffusion model operating at multiple sampling rates to generate high-fidelity singing voices"* | Multi-rate hierarchical diffusion model: low-rate diffusion models fundamental pitch/harmonics; high-rate diffusion fills in high-frequency details. | Trained on multi-singer singing database (~50 hours) for 200k steps per hierarchy level. Hardware: UNKNOWN. | Singing voice synthesis and restoration; prevents pitch instability. | HIGH |
| D8-7 | APNet2 (Parallel Amplitude-Phase ISTFT) | `https://arxiv.org/abs/2311.11545` | arXiv:2311.11545v1 (Nov 2023) | Abstract, Section 2.2, Section 3 | *"APNet2 directly predicts speech amplitude and phase spectra with a 5 ms frame shift in parallel from the input acoustic features"* | Decoupled amplitude and phase prediction using ConvNeXt v2 backbone, synthesized via ISTFT with Multi-Resolution Discriminator (MRD). | 2M steps (1M generator, 1M discriminator), batch 16, AdamW initial $\text{lr}=5 \times 10^{-4}$, single NVIDIA RTX 2080Ti GPU on LJSpeech 22.05 kHz. | 22.05 kHz speech; eliminates phase smearing with fast inference. | HIGH |
| D8-8 | AudioSR (Post-Decode Super-Resolution) | `https://arxiv.org/abs/2309.07314` | arXiv:2309.07314v1 (Sep 2023) | Section 3 (Method), Section 4 | *"AudioSR is capable of performing audio super-resolution on versatile audio types, including speech, music, and sound effects"* | Latent diffusion bandwidth extension applied to post-decode waveforms, predicting missing high-frequency spectrum up to 48 kHz. | Trained on 5.12s audio segments for 300k steps on 8x NVIDIA A100 GPUs using AdamW optimizer ($\text{lr}=10^{-4}$). | Post-processing enhancement; extends bandwidth to 48 kHz. | HIGH |

---

## 3. Detailed Technical Analysis

### 3.1 Codec Decoder Fine-Tuning: DisCoder (arXiv:2502.12759v1)
- **Architecture**:
  DisCoder transforms a 128-bin mel-spectrogram into the latent space of the Descript Audio Codec (DAC), which encodes 44.1 kHz audio with 9 codebooks at 86 frames per second.
- **Two-Stage Fine-Tuning Protocol (§IV.A)**:
  - *Stage 1*: DAC decoder parameters $\phi$ are kept frozen for $10^5$ steps while the encoder learns to predict the DAC latent representation under loss weight $\lambda_{dac}=15$.
  - *Stage 2*: Because mel-spectrograms omit phase information, the latent representation cannot be reconstructed perfectly. The authors unfreeze the DAC decoder after $10^5$ steps, set $\lambda_{dac}=0$, and fine-tune the decoder end-to-end with multi-resolution STFT, multi-resolution mel, and adversarial GAN losses.
- **Relevance**:
  Confirms that frozen pre-trained codec decoders impose an upper bound on audio reconstruction, and unfreezing the decoder enables the network to compensate for missing acoustic information.

### 3.2 Fourier-Based Codec Replacement: Vocos (arXiv:2306.00814v2)
- **Mechanism (§3.2, §4)**:
  Standard convolutional decoders (e.g., in EnCodec) rely on deep time-domain transposed convolutions, which introduce tonal ringing and high latency. Vocos uses a 7.9M-parameter ConvNeXt backbone to predict complex spectral coefficients, followed by an Inverse Short-Time Fourier Transform (ISTFT) synthesis head.
- **Drop-In Token Decoding**:
  Trained on discrete EnCodec 24 kHz tokens for 2M iterations (batch size 16, LibriTTS), Vocos eliminates metallic pitch artifacts while achieving a 10x inference speedup on CPU.

### 3.3 Stable Audio Autoencoder (Oobleck) (arXiv:2404.10301v2)
- **Architecture (§2.1)**:
  The autoencoder operates on raw 44.1 kHz stereo audio, compressing it down to a continuous latent representation. It uses Snake activations with a trainable $\beta$ parameter and downsampling ratios matching a 21.5 Hz latent frame rate.
- **Pre-Training Cost**:
  The pre-trained autoencoder required approximately 16,000 GPU hours (§2.1 Footnote 4).
- **Decoder Modification Scope**:
  While the `OobleckAutoencoder` decoder class is open in `stable-audio-tools`, formal academic protocols documenting post-hoc decoder fine-tuning (e.g. freezing the encoder while optimizing the decoder on vocal stems) are not published in arXiv:2404.10301v2. Consequently, fine-tuning compute requirements are recorded as **UNKNOWN**.

### 3.4 Speech Restoration vs. Singing Music: VoiceFixer (arXiv:2109.13731v2)
- **Mechanism (§3.2.2, App. B.1)**:
  VoiceFixer is a two-stage speech restoration model: an analysis stage using a ResUNet to predict a clean 44.1 kHz mel-spectrogram from degraded speech (clipping, reverberation, additive noise, low-pass filter), followed by a synthesis stage using a Time-Frequency Generative Adversarial Network (**TFGAN**) neural vocoder.
- **Domain Scope**:
  Evaluated on speech corpora (VCTK, VoiceBank). It does not evaluate polyphonic singing voice separation or music restoration, and must not be conflated with music vocoders.

### 3.5 Phase-Aware Synthesis: APNet2 (arXiv:2311.11545v1)
- **Mechanism (§2.2, §3)**:
  APNet2 directly predicts speech amplitude and phase spectra in parallel using a ConvNeXt v2 backbone, reconstructing the 22.05 kHz waveform via ISTFT. By incorporating a Multi-Resolution Discriminator (MRD), APNet2 avoids the phase jitter and smearing seen in time-domain GAN vocoders.
- **Training Setup**:
  Trained for 2M steps (1M generator, 1M discriminator) on a single NVIDIA RTX 2080Ti GPU on the LJSpeech dataset.

---

## 4. Synthesis & Relevance to SC203

| Approach | Architecture Representative | Relevance to SC203 Vocal Bottleneck | Hardware / Training Cost Documented |
|---|---|---|---|
| **Freeze Encoder, Fine-Tune Decoder** | DisCoder (DAC decoder fine-tuning) | Direct precedent for unfreezing a pre-trained codec decoder to overcome quality ceilings without modifying the latent interface. | AdamW, $\text{lr}=10^{-4}$ on 44.1 kHz music; hardware: UNKNOWN. |
| **Drop-In Fourier Vocoder** | Vocos (EnCodec drop-in) | Replaces time-domain transposed convolutions with ConvNeXt + ISTFT to eliminate metallic artifacts and pitch buzz. | 2M iterations, batch size 16 on LibriTTS (tested on NVIDIA A100). |
| **Anti-Aliased Periodic Vocoder** | BigVGAN-v2 | Preserves high-frequency vocal formants and sharp percussive transients via anti-aliased Snake activations and sub-band CQT loss. | 5M steps, batch size 32 on multi-A100 GPU clusters. |
| **Analysis-Synthesis Speech Restorer** | VoiceFixer (ResUNet + TFGAN) | Demonstrates 44.1 kHz spectrogram declipping and dereverberation for speech; non-validated on music stems. | Adam ($\text{lr}=3 \times 10^{-4}$); hardware: UNKNOWN. |
| **Post-Decode Enhancer** | AudioSR (Latent Diffusion SR) | Modular post-processing model to extend bandwidth up to 48 kHz without retraining the upstream generator. | 300k steps on 8x NVIDIA A100 GPUs. |

---

## 5. UNVERIFIED
1. **Oobleck Decoder Fine-Tuning Protocols**: Community claims on forums regarding freezing the Oobleck encoder and fine-tuning the decoder with `auraloss` lack peer-reviewed benchmark publications or verified compute logs; fine-tuning cost is UNKNOWN.
2. **DisCoder Hardware Setup**: While DisCoder reports optimizer hyperparameters and step counts in Section IV.A, the specific GPU hardware model and cluster size are not stated in arXiv:2502.12759v1.

---

## 6. SELF-CHECK (3 Selected Claims)

- **Claim D8-7 (APNet2)**: Verified via `https://arxiv.org/abs/2311.11545v1`, Abstract, Section 2.2, Section 3. Confirms APNet2 parallel amplitude/phase prediction via ConvNeXt v2, ISTFT synthesis, training for 2M steps on a single NVIDIA RTX 2080Ti GPU on LJSpeech 22.05 kHz. **PASS**.
- **Claim D8-5 (VoiceFixer)**: Verified via `https://arxiv.org/abs/2109.13731v2`, Section 3.2.2 and Appendix B.1. Confirms ResUNet analysis followed by TFGAN synthesis for speech restoration (clipping, reverb, noise, low-pass). Hardware and GPU hours designated UNKNOWN. **PASS**.
- **Claim D8-4 (Stable Audio Autoencoder)**: Verified via `https://arxiv.org/abs/2404.10301v2`, Section 2.1, Section 4.3. Confirms 44.1 kHz stereo VAE autoencoder with Snake activations ($\beta$ parameter), pre-training cost of ~16,000 GPU hours (§2.1 Footnote 4), while custom decoder fine-tuning protocols are marked UNKNOWN. **PASS**.
