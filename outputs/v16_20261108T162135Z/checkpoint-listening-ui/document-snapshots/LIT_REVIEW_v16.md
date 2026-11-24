# Literature review v16 — completed research gate

## Verified scope

Fifteen new primary sources were read in full, including **11 first posted in 2024–2026** (12 if the 2024 ICASSP publication of Peladeau–Peeters is counted by venue year). Newness was checked against the v12, v14 and v15 review catalogues. AudioSR and Gui et al. are reused background and do not count toward fifteen. Full text, section-level notes and SHA256 receipts are preserved; downloaded but unread sources remain **UNVERIFIED**. No outside data is used in an SC203 experiment.

| Required topic | Full-text evidence |
|---|---|
| (a) Latent audio restoration and codec errors | Stable Audio Open; Fast Timing-Conditioned Latent Audio Diffusion; High-Resolution Speech Restoration; DisContSE; Re-Bottleneck |
| (b) Decoder detail preservation and fine-tuning | Asymmetric VQGAN; Back to Ear; Stable Audio Open; Fast Timing-Conditioned Latent Audio Diffusion |
| (c) Generative estimates as masks/input preservation | Bando et al. VAE/NMF Wiener mask; consistency-preserving mask training; AudioSR input-band replacement (reused) |
| (d) Perception–distortion and audio Pareto evaluation | Regularized Schrödinger Bridge; Investigating Training Objectives; Blau–Michaeli foundational result (reused prior review) |
| (e) Parametric/generative inverse effects | Peladeau–Peeters blind DDSP estimation; Moliner et al. nonlinear effects; prior v14 Diff-MST/Diff2Mix/ITO-Master |
| (f) Sample-size bias and audio/CLAP FAD∞ | Chong–Forsyth; Gui et al. audio/CLAP adaptation (reused) |

## SonicMaster's actual autoencoder

Verified from the pinned run1400 inference source, checked config and deterministic-encoding receipt: `diffusers.AutoencoderOobleck`, VAE of `stabilityai/stable-audio-open-1.0`, revision `f21265c1e2710b3bd2386596943f0007f55f802e`. Stereo 44.1 kHz, encoder strides [2,4,4,8,8], product 2048, 64 continuous channels, rate 44100/2048 = **21.533203125 latent frames/s**. A 1,323,000-frame input produced 645 latent frames and 1,320,960 decoded frames. The shortening is consistent with the architecture's stride product; common-support handling was committed before B1 metrics.

Both run1400's V and SonicMaster conditioning call `latent_dist.mode()`, i.e. the Gaussian mean, not `sample()`. The posterior remains stochastic if sampled. On one official-val file on MPS, seeds 0/0/1 give identical mode latents and decodes, whereas samples change with seed. This does not establish bitwise identity across devices. Evidence: `outputs/v16_20261108T162135Z/vae-mode-check/result.json`, its pinned config, `run1400-code` source receipt and `val64-verification/run_lock.json`.

## What the literature permits us to claim

The narrow hypothesis is **transfer the edit estimated by a restored/roundtrip pair through one frozen music codec to the original waveform**, then test whether it preserves intended edits and detail under independent quality constraints. None of the fifteen read sources establishes this exact SonicMaster quotient as effective. That absence in a finite review is not proof of first invention. Generative masks, input-phase retention, spectral replacement, conditional decoders, decoder-only fine-tuning, inverse-effect hybrids and FAD∞ already exist.

Yochai Blau and Tomer Michaeli, *The Perception-Distortion Tradeoff*, CVPR 2018, pp. 6228–6237, https://arxiv.org/abs/1711.06077, is reused through `docs/v12/LIT_REVIEW_v12.md`, Q6. Author names and publication metadata were checked against the primary arXiv record on 2026-11-08. The prior record documents selective reading, so **full-reading status is UNVERIFIED and it is not counted new**. The result concerns expected distortion and output distributions; it is not a theorem that a finite mel-SSIM/PQ plot is an optimal frontier. Recent audio evidence is read in full below.

Downloaded but not counted/read in full: EDNet (2506.16231), Rethinking Training Targets (2603.02641), StableSR (2305.07015). They remain UNVERIFIED and supply no decision claim here.

## Full citations, sections read, relevance and novelty limits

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

## 1710.11439v4 — READ_FULL

Yoshiaki Bando, Masato Mimura, Katsutoshi Itoyama, Kazuyoshi Yoshii, Tatsuya Kawahara. *Statistical Speech Enhancement Based on Probabilistic Integration of Variational Autoencoder and Non-negative Matrix Factorization*. ICASSP 2018; arXiv v4, 19 March 2018. https://arxiv.org/abs/1710.11439

Read abstract, §§1–6, equations1–26, both result tables, figure captions and references in the complete archived text (`bando2018.txt`). §3.5 Eq26 is direct generative-prior-to-mask precedent: a VAE models speech power, NMF models noise, posterior parameters form a Wiener gain applied to the observed complex STFT. It preserves observed phase instead of synthesizing the final waveform from the generative decoder. MCMC alternates speech latent and noise parameters; this is not a diffusion output ratio. Results are16kHz mono noise suppression and improve unseen-noise SDR but do not uniformly beat the supervised model on matched noise. Background conversational speech can be enhanced incorrectly.

Novelty: pre-empts any claim that using a generative model only to estimate a spectral mask is new. B1's specific comparison is a quotient between restored and roundtrip outputs of the same frozen music codec; whether that cancels codec error and preserves mastering edits remains an empirical hypothesis. Wiener gain is bounded by1 and models additive noise; mastering gain can exceed1 and includes phase/noninvertible effects. This distinction must be tested, not claimed as automatic superiority.

## 1911.07023v3 — READ_FULL

Min Jin Chong, David Forsyth. *Effectively Unbiased FID and Inception Score and where to find them*. CVPR 2020; arXiv v3,15June2020. https://arxiv.org/abs/1911.07023

Read abstract, §§1–7, all tables/captions/references, Appendix Algorithm1 and PyTorch listing. §3 derives model-dependent O(1/N) bias; matching sample counts does not remove it. §4.3 tests extrapolation from50k to100k images, using at least5k observations per FID; uniformly spaced N outperforms uniformly spaced1/N in that setting. FID∞ remains an estimate, with possible higher-order bias. QMC controls latent generation; it is not retroactively available for a fixed audio cache. The pseudocode shuffles a finite activation pool without replacement while prose discusses sampling with replacement; these are different resampling protocols and must be specified.

Relevance/novelty: pre-empts general infinite-sample Fréchet extrapolation novelty. SC203's source-clustered subsets with only200 sources and1400 correlated variants are a small-data sensitivity analysis, not a guaranteed unbiased recovery of the paper score. Audio/CLAP application must cite the separate FAD adaptation source. Extrapolation does not fix reference/crop/checkpoint mismatch or prove perceptual quality.

## 2504.04751v2 — READ_FULL

Eloi Moliner, Michal Švento, Alec Wright, Lauri Juvela, Pavel Rajmic, Vesa Välimäki. *Unsupervised Estimation of Nonlinear Audio Effects: Comparing Diffusion-Based and Adversarial Approaches*. DAFx25, Ancona,2–5September2025; arXiv v2,24September2025. https://arxiv.org/abs/2504.04751

Read abstract, §§1–8, all equations and figures, references, and appended Algorithms1–2 (all9pages). §§3.1/4.2 alternate diffusion posterior clean estimates and effect-operator optimization; Wiener–Hammerstein model combines STFT EQ, a41-control-point spline and another EQ. It optimizes phase as well as magnitude. §5:101reverse/EMsteps with20operator updates each; quoted runtime is H200, not T4. Score model needs clean-data training;70minutes fine-tuning excludes pretraining. Diffusion is more stable on scant data; adversarial wins some heavy-distortion/log-spectral metrics. §6 explicitly says clean reconstruction quality was not evaluated. Effect emulation success does not demonstrate restoration success.

Relevance/novelty: close prior work for C and D; a generative prior plus differentiable inverse-effect estimation is established. B1 is a cheaper frozen-model edit-transfer hypothesis, not the first generative/DSP hybrid. True parameters cannot invert many-to-one distortion, and model-family accuracy matters. SC203 C-oracle can establish a ceiling for reversible dataset effects only, with clipping/stereo loss and quantization reported. No outside dataset is used here.

## 2511.11686v4 — READ_FULL

Qing Yao, Lijian Gao, Qirong Mao, Ming Dong. *Regularized Schrödinger Bridge via Distortion-Perception Perturbation for High-Fidelity Speech Enhancement*. IEEE/ACM Transactions on Audio, Speech, and Language Processing, 2026, DOI 10.1109/TASLPRO.2026.3717234; arXiv v4, 1 August 2026. https://arxiv.org/abs/2511.11686

Read abstract, §§I–VI, all eight tables, Algorithm 1, figure captions and references across the complete 15-page text; reread the initially truncated §§V-C–V-H. §§III-C/IV-D: a predictive network approximates a posterior mean, cached for training; both training states and targets interpolate between that estimate and clean speech with fixed weight t². The predictor is absent at inference. On VoiceBank+DEMAND, Table II reports SI-SDR 17.8→18.8 dB versus SB with PESQ unchanged at 3.04; DNSMOS 3.57→3.56. The denoising fidelity score remains below some discriminative models. Twelve listeners rate ten samples; mean MUSHRA 80.81 versus SB 74.78, not a universal power justification. Two networks each need about 40 A100-hours on the larger tasks; no evidence this fits a two-T4-hour pilot. The paper acknowledges missing deep theoretical analysis of prediction drift. Its reference list dates Blau–Michaeli incorrectly as 2017 CVPR; cite that source's own publication metadata instead.

Relevance/novelty: directly pre-empts generic fidelity-preserving guidance, posterior-mean interpolation, and training/inference mismatch mitigation as new contributions for D or B1-learned. It does not use SonicMaster's VAE or an S/V edit quotient. The ideal-latent training proposal must test mismatch with real S explicitly; supplying only ideal outputs during training is not equivalent to this paper's joint perturbation. Improvements in two empirical metrics do not prove the theoretical Pareto frontier was reached.

## 2409.10753v2 — READ_FULL

Julius Richter, Danilo de Oliveira, Timo Gerkmann. *Investigating Training Objectives for Generative Speech Enhancement*. ICASSP 2025, DOI 10.1109/ICASSP49660.2025.10887784; arXiv v2, 18 January 2025, initial preprint 2024. https://arxiv.org/abs/2409.10753

Read abstract, §§I–V, both tables, all equations and Figure 1, plus complete references in the five-page archived text. §II-B adds differentiable PESQ to complex-spectrogram prediction and waveform L1 loss. Table II: SB M5 has PESQ 2.91/SI-SDR 19.4 dB; increasing the PESQ-loss weight to 1e-3 produces PESQ 3.70 but SI-SDR 8.3 dB and DNSMOS 3.44 versus 3.59. Smaller weights partially trade the metrics back. The PESQetarian comparator scores PESQ 3.82 yet POLQA 1.46 and SI-SDR −19.8 dB. §IV's prose says M7/M8 have higher ESTOI than M5, but the table gives 0.87 versus 0.88; the table does not support that statement. Uses two RTX A6000 GPUs; no music result or listening study in this paper.

Relevance/novelty: strong recent evidence for keeping independent metrics and listening, and for refusing to call a predictor-optimized score a quality win. Pre-empts general perceptual-loss augmentation of generative enhancement. Supports Section 7's independent target guard and comparators; does not justify tuning PQ/KL thresholds to achieve a win. A B1-learned loss must not be evaluated only with the objective it directly optimizes.

## 2311.01616v2 — READ_FULL, reused/background, NOT counted new

Azalea Gui, Hannes Gamper, Sebastian Braun, Dimitra Emmanouilidou. *Adapting Frechet Audio Distance for Generative Music Evaluation*. ICASSP 2024; arXiv v2, 5 March 2024. https://arxiv.org/abs/2311.01616

Read abstract, §§1–6, all tables and figure captions and complete references. §3.3 already applies FID∞-style extrapolation to audio embedding frames: sample with replacement at different sizes, fit a line in 1/N and extrapolate. Table 1/§3.2 include Microsoft CLAP and LAION CLAP; this is not a new CLAP application for SC203. §4.4 uses 300 excerpts, ten internal listeners, separate acoustic/musical quality ratings, and correlations within each source set. Reference composition changes rankings and genre bias. Per-song FAD uses multiple temporal embeddings; this does not validate computing a covariance from one pooled embedding per song. Figure 1 includes very poor linear fit for one test set (AudioLDM R²=0.00).

Relevance: WS1 is a source-clustered finite-cache sensitivity analysis, with an explicit departure from frame-wise sampling with replacement. The extrapolation is neither a corrected reproduction score nor evidence that all paper gaps are sample-size bias. Broad novelty for FAD∞, CLAP-FAD, or reference sensitivity is pre-empted. Outside datasets in this source are literature context only.
