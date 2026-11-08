# v16 full-text reading log — incomplete, G-R remains CLOSED

Only entries explicitly marked READ_FULL count as read. PDFs and hashes are archived in the v16 output literature fetch receipts. Literature is background evidence; no outside dataset is used for training or evaluation. This log is not the final novelty decision.

## 2407.14358v2 — READ_FULL

Zach Evans, Julian D. Parker, CJ Carr, Zack Zukowski, Josiah Taylor, Jordi Pons. *Stable Audio Open*. 2024. https://arxiv.org/abs/2407.14358

Read abstract, §§1–7, all tables, appendices A–C, including references, from the complete PDF text. §2.1: waveform VAE, five strided blocks, Snake, 64 latent channels; no decoder tanh because it introduced harmonic distortion. §4.1: perceptually weighted MR-STFT in M/S and L/R, L/R weight 0.5, adversarial feature matching, KL weight 1e-4. Encoder frozen after 183 h ×32 A100, decoder continued 273 h ×32 A100. §5.2/Tables3–4: explicit codec-only reconstruction evaluation; lower latent rate generally worsens fidelity. SAO uses21.5Hz continuous latents; instrumental music SI-SDR6.28, not directly comparable to SC203. AppendixB: exact chunk decoding requires16 latent overlap each side; decoder is memory bottleneck (14.5GB versus5.9GB DiT in their configuration).

Relevance: strong basis for measuring codec loss separately and considering decoder-only adaptation. Does not establish shared multiplicative error between V and S; no B1 ratio method. Pre-empts broad claims that codec reconstruction quality was previously unstudied, or that frozen-encoder decoder training is new. SonicMaster's exact checkpoint identity/rate must still be verified from its own pinned config, not inferred from this paper.

## 2509.14912v2 — READ_FULL

Kangdi Wang, Zhiyue Wu, Dinghao Zhou, Rui Lin, Junyu Dai, Tao Jiang. *Back to Ear: Perceptually Driven High Fidelity Music Reconstruction*. 2025, v2 dated6Nov2025. https://arxiv.org/abs/2509.14912

Read abstract, §§1–6, Table1, figure captions, complete reference list. §3: SAO-inspired continuous VAE; asymmetric decoder has two RoPE transformer layers; MR-STFT discriminator, no MPD. K-weighting, correlation loss, wrapped IF/GD derivative losses; magnitudes supervised in M/S/L/R, phases only L/R. §4.3: 1024× compression,128 latent channels,43Hz,141M params,8A100,2M steps. Table1: SAO21.5Hz versus proposed43Hz is a rate/capacity confound, not proof a loss change alone gives every reported gain. §4.5: stereo spatial cues can be damaged by poorly chosen phase supervision. No ground-truth-free lag correction protocol is supplied.

Relevance: input phase retention in B1-0 is plausible but insufficient for tasks requiring phase correction; independent L/R delay alignment could alter stereo cues and must not be hidden as a harmless repair. B2 must discuss phase/spatial losses and frozen latent compatibility. Pre-empts generic novelty claims about asymmetric audio decoders, phase-aware music VAE training, and improving SAO reconstruction. Does not propose quotient S/V applied to X or demonstrate edit-preserving restoration under a frozen SonicMaster latent distribution.

## 2309.07314v1 — READ_FULL, reused/background, NOT counted new

Haohe Liu, Ke Chen, Qiao Tian, Wenwu Wang, Mark D. Plumbley. *AudioSR: Versatile Audio Super-resolution at Scale*. 2023. https://arxiv.org/abs/2309.07314

Read abstract, §§1–8, equations, tables, captions and references. The previously unverified low-band replacement is VERIFIED in §3.2 and Figure2: both generated mel features and vocoder-output STFT components below a0.99 roll-off cutoff are replaced with input components. §3.2 also applies an order8 Chebyshev low-pass at evaluation to reduce distribution mismatch. Latent diffusion predicts higher-band mel; HiFiGAN reconstructs audio. §5 contrasts LSD with listening: ESC50 NVSR-DNN wins LSD1.64 yet has worse subjective quality2.84 than AudioSR4.01. This directly supports multi-objective evaluation and listening, not equating fidelity with perception.

Relevance/novelty: clear precedent for bypassing generative reconstruction in reliable input bands. B1 cannot claim being first to retain input detail or to repair a generative output by spectral postprocessing. Difference to test: all-band edit quotient S/V without a known untouched low band. Replacing input bands verbatim would undo EQ/gain changes within them. Datasets cited by AudioSR are literature context only; SC203 keeps original SonicMaster data exclusively.

## 2306.04632v1 — READ_FULL

Zixin Zhu, Xuelu Feng, Dongdong Chen, Jianmin Bao, Le Wang, Yinpeng Chen, Lu Yuan, Gang Hua. *Designing a Better Asymmetric VQGAN for StableDiffusion*. 2023. https://arxiv.org/abs/2306.04632

Read abstract, §§1–5 (including repeated4.3/4.4 text in this version), references, appendices A–D, all10tables and captions; separately read the truncated§4.1 passage from archived layout text. §3.1 explicitly covers information loss both in quantized and KL-regularized autoencoders. §3.2 conditions decoder on a multiscale encoder of unmasked source and performs mask-guided feature addition/concatenation; heavier decoder, encoder and diffusion fixed. Alternates50% random and full masks to prevent ignoring latent code. AppendixB freezes the VAE encoder and omits KL while training the new decoder. Reported base training8V100×5days is cheap relative to diffusion retraining, NOT comparable to an SC2032T4-hour pilot. §4.1 plain pixel blending harms harmonization; fixed samples sent to competing decoders avoid sampling confound. Table2 conditional branch lowers unedited-region error substantially, whereas larger decoder without condition yields modest gains.

Closest direct precedent for B2. A decoder conditioned on original input with multiscale skips is already established, including for a continuous VAE. Defensible audio contribution needs an edit-aware mechanism when degradations affect every region, no known binary intact mask, stereo/phase handling, frozen latent compatibility, and measured target-correction preservation. Does not establish B1's multiplicative codec-error cancellation or guarantee image masks transfer to music effects.

## 2402.04825v3 — READ_FULL

Zach Evans, CJ Carr, Josiah Taylor, Scott H. Hawley, Jordi Pons. *Fast Timing-Conditioned Latent Audio Diffusion*. ICML 2024, PMLR235; arXiv v3,13May2024. https://arxiv.org/abs/2402.04825

Read abstract, §§1–7, impact statement, references, appendices A–F, all4 tables/captions (complete14-page archived text, including sequential rereads of initially truncated sections). §3.1 uses133M fully convolutional DAC-inspired VAE with Snake, no quantizer,64 channels,1024× temporal reduction (not SonicMaster's2048×). §4.2 freezes encoder after460k and trains decoder another640k steps; A-weighted M/S MR-STFT, stereo discriminator, feature matching and KL. §6.1 explicitly measures codec fidelity via real/autoencoded training audio FAD against test references. Tables1/2 warn comparisons at different duration are not direct. AppendicesA/C show step/duration tradeoffs, not a time-alignment repair. §5 adapts OpenL3 to stereo by concatenating L/R embeddings, unlike mono CLAP; metric bandwidth/representation matters.

Relevance/novelty: pre-empts general codec-bottleneck analysis and decoder-only fidelity fine-tuning as new ideas. Supports isolating reconstruction and accounting for stereo. Does not estimate S/V edits or retain the input waveform after generation. No audio-restoration win is implied by generation benchmark results.

## 2409.11145v2 — READ_FULL

Tushar Dhyani, Florian Lux, Michele Mancusi, Giorgio Fabbro, Fritz Hohl, Ngoc Thang Vu. *High-Resolution Speech Restoration with Latent Diffusion Model*. 2025 version of2024 preprint (v2,10Feb2025). https://arxiv.org/abs/2409.11145

Read abstract, §§I–V, TablesI–III, all figure captions, complete references; explicitly reread §II-B where the first output was truncated. Recovery is normalization to−20LUFS and discriminative16kHz NCSN++; restoration upsamples to48kHz, uses AudioMAE latent conditioning, a U-Net and HiFi-GAN. §III-B says intrusive metrics are sensitive to sample misalignment; uses intelligibility, WER, speaker similarity and20-expert listening. §IV shows eSTOI may fall after regeneration despite quality gains; iterative refinement does not improve quality across five rounds. Their wording that SSIM is perceptual is not adopted as a guarantee of human preference.

Relevance: B1 must preserve content and avoid phoneme artifacts while maintaining edits. Pre-empts generic two-stage discriminative/generative restoration and high-frequency fidelity claims. Does not supply codec-error quotient cancellation, phase-preserving alignment, or a music result. 48kHz mono speech evidence cannot establish44.1kHz stereo music gains.

## 2409.05116v2 — READ_FULL

Siyi Wang, Siyi Liu, Andrew Harper, Paul Kendrick, Mathieu Salzmann, Milos Cernak. *Diffusion-based Speech Enhancement with Schrödinger Bridge and Symmetric Noise Schedule*. 2024, v2,13Sep2024. https://arxiv.org/abs/2409.05116

Read abstract, §§I–V, TableI, figures1–2, and full references. §III-A predicts a magnitude ratio mask with supervised clean/noisy gain MSE. §III-B concatenates that mask as conditioning to a complex-STFT Schrödinger-bridge generator starting from noisy speech, with symmetric noise schedule. This is **predictive mask → generator conditioning**, not a generative output converted into a mask applied to the original input. Five steps,167h training speech,16kHz;19-listener MUSHRA. The model still sometimes hallucinates phonetically plausible but meaningless sounds in extreme noise.

Relevance: useful for directionD and B1-learned inputs; pre-empts generic claims that ratio masks and diffusion have never been combined. It does not pre-empt the exact frozen-codec S/V quotient or establish its efficacy. Must not cite this source as evidence of the opposite mask/generator order.

## 2601.21940v1 — READ_FULL

Yihui Fu, Tim Fingscheidt. *DisContSE: Single-Step Diffusion Speech Enhancement Based on Joint Discrete and Continuous Embeddings*. 2026,29Jan2026. https://arxiv.org/abs/2601.21940

Read abstract, §§1–8, Tables1–2, equations1–3, figure captions and complete references. Uses frozen16kHz DAC/WavLM, continuous enhancement, semantic enhancement and MaskGIT discrete token prediction. Quantization-error mask initialization masks the largest token quantization errors; T=0.1 selected on validation allows one generation step. This is a token replacement mask, not an STFT gain mask.81.4M trainable parameters,4H100×3.5days, far beyond this pilot. Table1 includes clean-DAC as codec ceiling; clean-DAC speaker similarity0.77 despite near-clean MOS illustrates representation-driven fidelity differences. Speaker similarity of proposed output0.60 is not uniformly superior. Listening50 utterances×8 listeners; small MOS gaps are not asserted as significant here.

Relevance: pre-empts broad joint discrete/continuous enhancement and error-informed selective generation novelty. Supports codec controls and content/perception multi-metric reporting, but not an architecture-compatible replacement for SonicMaster's continuous VAE. B1's exact spectral quotient is different; any learned mask claim needs comparisons to these selective-reconstruction approaches.

## 2507.07867v2 — READ_FULL

Dimitrios Bralios, Jonah Casebeer, Paris Smaragdis. *Re-Bottleneck: Latent Re-Structuring for Neural Audio Autoencoders*. IEEE MLSP 2025; arXiv v2, 8 September 2025. https://arxiv.org/abs/2507.07867

Read abstract, §§1–6, equations1–11, Tables1–3 and all figure captions/references; reread the initially truncated §2.3–§4.2 text. Frozen SAO encoder/decoder surround a19.1M ConvNeXt-V2 inner autoencoder trained with latent reconstruction, adversarial/feature-matching and task losses. Ordered dropout, semantic alignment, and filter-equivariance are separate variants. §3.1:64-channel21.5Hz SAO latents; training <48L40S-hours per variant is not a2T4-hour budget. §4.3 distinguishes STFT low-pass filtering of a waveform from an imposed mel-shaped transformation of latent channels. Its chirp-removal toy experiment improves SI-SDR from−1.3 to1.3dB. Table1 shows a reconstruction cost (e.g. SAO6.5 versus semantic ReBot6.2dB SI-SDR), and §4.4 requires retraining downstream diffusion100k steps; semantic T5/ordered variants do not improve generation.

Relevance: an additional candidate F is latent restructuring/equivariance. It has precedent and frozen-latent distribution compatibility risk: inserting it into the existing SonicMaster flow is not automatically plug-compatible. It does not bypass the decoder's information bottleneck or demonstrate restoring detail absent from its latents. Pre-empts broad claims of cheap post-hoc audio latent adaptation and latent-domain filtering. B1 remains a different, unverified waveform-detail path.

## 2408.04773v1 — READ_FULL

Muhammad Salman Khan, Moreno La Quatra, Kuo-Hsuan Hung, Szu-Wei Fu, Sabato Marco Siniscalchi, Yu Tsao. *Exploiting Consistency-Preserving Loss and Perceptual Contrast Stretching to Boost SSL-based Speech Enhancement*. 2024. https://arxiv.org/abs/2408.04773

Read abstract, §§I–V, TablesI–II, Figure1, and complete references; reread §II-C after output truncation. WavLM features plus compressed noisy STFT predict a sigmoid magnitude mask; reconstruction retains noisy phase. This is a discriminative mask head, not a sampled generative output converted into a gain. Consistency-preserving loss passes predictions and targets through iSTFT/STFT, acknowledging that arbitrary masked spectra need not be realizable STFTs. PCS changes both input and target during training; removing it from one side hurts scores. TableI PESQ3.54 accompanies CBAK3.54, below CS-WavLM3.80: quality dimensions can move in different directions.16kHz speech, oneA100,50epochs; no evidence of music mastering performance.

Relevance: B1's desired magnitude need not equal the magnitude after iSTFT/reanalysis. B1-learned should supervise the rendered waveform and preserve edit-specific guards. Masking and input-phase preservation are established; neither is a defensible standalone novelty claim. This paper does not verify exact S/V quotient cancellation.

## 2310.11781v2 — READ_FULL

Côme Peladeau, Geoffroy Peeters. *Blind Estimation of Audio Effects Using an Auto-Encoder Approach and Differentiable Digital Signal Processing*. ICASSP2024; arXiv v2,9February2024 (initial2023). https://arxiv.org/abs/2310.11781

Read abstract, §§1–5, all equations, Tables1–5, Figure1, footnotes and full references. A network sees wet audio and predicts effect parameters; differentiable effects apply those parameters to the dry training signal. Dry/wet pairs are required during training even though inference is blind. EQ, compressor and clipper form an ordered chain. §2.1.2's neural compressor predicts gain applied to the input; a hybrid uses proxy training and actual DSP at evaluation. Tables2–5 distinguish audio reconstruction from parameter accuracy: audio-loss training helps the full chain and EQ, but parameter-loss training is better for compression/clipping in their setup. Signals are peak-normalized before each effect; evaluation RMS-normalizes each output independently. These conventions remove the absolute-level problem central to SonicMaster's volume attribute. No subjective listening result is provided.

Relevance: close C precedent; differentiable inverse effects and input-preserving gain models are established. Correct effect parameters need not minimize waveform/spectral error, and known parameters cannot invert information destroyed by clipping or mono collapse. The SC203 oracle must use the actual generator and reversal order, document quantization/normalization losses, and retain level-sensitive metrics. Their use of another dataset is background literature only; SC203 still uses SonicMaster exclusively.
