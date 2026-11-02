# Literature reading log

Reviewed 2026-11-02. This is a scoped reading log, not a claim of full-text review. 
ArXiv entries use the submission year in the archived metadata. Numbers reported by other authors are not our experiment results.

## Corrections and exclusions

- Exclude arXiv 1909.08496 (ReRAM), 2206.00312 (waveguides), and 1805.04755 (variable importance): wrong mappings in the inherited fetch script.
- Rename the former `spleeter` key to `demucs_waveform`: arXiv 1911.13254 is a Demucs paper. No Spleeter citation is claimed.
- Open-Unmix is JOSS DOI 10.21105/joss.01667; DeepFilterNet2 is arXiv 2205.05474.
- NARA institutional page timed out, but the university PDF and official documentation subsequently opened successfully. Holm PDF returned HTTP 403 and both JSTOR fetches returned 420; Holm is not counted below.
- Retain original JSON records unchanged. Successful HTTP access alone does not validate subject relevance.

## `msr` — Music Source Restoration

Source: https://arxiv.org/abs/2505.21827
Read: **abstract**. Archive: `results/v3/literature-20261102/msr.json` (SHA256 `e6e56d9cbfed60fc245692bda2257825a70f780e75867c89153f377af7a20922`).
Finding: Defines recovery of unprocessed stems and describes RawStems and U-Former.
Relevance: Distinguish raw-target MSR from separation against processed stems.

## `xlance` — The SJTU X-LANCE Lab System for MSR Challenge 2025

Source: https://arxiv.org/abs/2602.09042
Read: **abstract**. Archive: `results/v3/literature-20261102/xlance.json` (SHA256 `197b20f77d36c39f2bec8321df6418a75b5ed71c70af488840ce672d378fa3a9`).
Finding: Describes sequential BS-RoFormer separation, denoise and dereverb modules.
Relevance: Motivates the inherited modular pipeline; system ranking is not evidence for every ablation.

## `restoreseparate` — Restore, Separate, Restore: A Modular Framework for Music Source Restoration

Source: https://arxiv.org/abs/2610.08284
Read: **abstract**. Archive: `results/v3/literature-20261102/restoreseparate.json` (SHA256 `0dfe2905d3d0025e59a737ad88e99e28fec2e4c15b912bab6f6476c3e720b479`).
Finding: Describes mixture restoration, multi-stem separation and stem-specific restoration experts.
Relevance: Directly overlaps restoration ordering; do not claim that pre/post modular restoration itself is novel.

## `msrbench` — MSRBench: A Benchmarking Dataset for Music Source Restoration

Source: https://arxiv.org/abs/2510.10995
Read: **abstract**. Archive: `results/v3/literature-20261102/msrbench.json` (SHA256 `3bbb4429c901cb70dcd07b3f5f1deaf4fd349647e26c40c12d3472ee464c4fd7`).
Finding: Describes professionally mixed raw/processed pairs and real-world degradation augmentations.
Relevance: Provides appropriate raw targets, but its abstract does not establish independent song identities for our pilot.

## `challenge` — Summary of The Inaugural Music Source Restoration Challenge

Source: https://arxiv.org/abs/2601.04343
Read: **abstract**. Archive: `results/v3/literature-20261102/challenge.json` (SHA256 `8b9c6e4849474e8eae810e54c2f896162183793e830407a833de658875b52cb7`).
Finding: Summarizes objective and subjective evaluations of MSR systems.
Relevance: Challenge metrics and listener results cannot be attributed to this pilot.

## `sisdr` — SDR - half-baked or well done?

Source: https://arxiv.org/abs/1811.02508
Read: **abstract**. Archive: `results/v3/literature-20261102/sisdr.json` (SHA256 `00de80eb1e6eef3420d6a269cd671ce0e500121141c5cd414cb6876192d8bed1`).
Finding: Argues that BSS_eval SDR can be misleading and proposes SI-SDR.
Relevance: Motivates a fixed projection metric and caution about perceptual interpretation.

## `bsroformer` — Music Source Separation with Band-Split RoPE Transformer

Source: https://arxiv.org/abs/2309.02612
Read: **abstract**. Archive: `results/v3/literature-20261102/bsroformer.json` (SHA256 `220647358245fb4efbf480b82bf1ba313589e167128bb12c9519166a4cc95fcc`).
Finding: Uses band-split complex spectrogram representations and rotary-position transformers.
Relevance: Backbone context; extra training data is a contamination and comparison concern.

## `htdemucs` — Hybrid Transformers for Music Source Separation

Source: https://arxiv.org/abs/2211.08553
Read: **abstract**. Archive: `results/v3/literature-20261102/htdemucs.json` (SHA256 `7233f3cb92f71028206e07c867dee6a10a97460a3bdfa904f1ce10d1986283a6`).
Finding: Combines temporal/spectral U-Nets with cross-domain attention.
Relevance: Alternative separator family; its abstract distinguishes training with extra songs.

## `moisesdb` — Moisesdb: A dataset for source separation beyond 4-stems

Source: https://arxiv.org/abs/2307.15913
Read: **abstract**. Archive: `results/v3/literature-20261102/moisesdb.json` (SHA256 `2fcb0e399a51d96c7d9ba053dc21b9e1cb6bfe9c6a44109a1ae406d5674e4565`).
Finding: Introduces hierarchically organized sources beyond four stems.
Relevance: Candidate song metadata and target taxonomy; processed stems do not establish dry references.

## `demucs` — Demucs: Deep Extractor for Music Sources with extra unlabeled data remixed

Source: https://arxiv.org/abs/1909.01174
Read: **abstract**. Archive: `results/v3/literature-20261102/demucs.json` (SHA256 `6a016ca06f7eb4b02cfd491c637b8d7a27e8e9a9eb24c310bd6ed4d58699ca8a`).
Finding: Proposes waveform extraction and weakly supervised remixing of unlabeled data.
Relevance: Early Demucs context; overlaps the later waveform paper, not independent evidence for our claim.

## `hybrid` — Hybrid Spectrogram and Waveform Source Separation

Source: https://arxiv.org/abs/2111.03600
Read: **abstract**. Archive: `results/v3/literature-20261102/hybrid.json` (SHA256 `bee3550985286276038fb5163b5c1875eacb578ce50033dda4da114ec38b0f5e`).
Finding: Combines waveform and spectrogram separation domains.
Relevance: Separating architecture from training data is necessary in comparisons.

## `bsrnn` — Music Source Separation with Band-split RNN

Source: https://arxiv.org/abs/2209.15174
Read: **abstract**. Archive: `results/v3/literature-20261102/bsrnn.json` (SHA256 `bcdcedf5e8c34c23afec675ecdb8da884e34821ba541e05da808c1d9a9cb1129`).
Finding: Splits spectrograms into bands and models band/time sequences.
Relevance: Explains frequency-specific separator processing without predicting a restoration benefit.

## `demucs_waveform` — Music Source Separation in the Waveform Domain

Source: https://arxiv.org/abs/1911.13254
Read: **abstract**. Archive: `results/v3/literature-20261102/spleeter.json` (SHA256 `2558a8a6803b7699f65215ff47ad695ebb8dff256d3425b578c40694941bc433`).
Finding: Compares Conv-TasNet and Demucs and reports artifacts and source bleeding.
Relevance: Naturalness and interference can disagree with a single objective score.

## `dfnet` — DeepFilterNet: A Low Complexity Speech Enhancement Framework for Full-Band Audio based on Deep Filtering

Source: https://arxiv.org/abs/2110.05588
Read: **abstract**. Archive: `results/v3/literature-20261102/dfnet.json` (SHA256 `6c0837ea0756a6ad1a82dc6c92265f766a55c700e05ed2cac4312067f65010ba`).
Finding: Combines ERB gains and complex deep filtering for low-complexity speech enhancement.
Relevance: Speech priors are an explicit domain-transfer risk for music restoration.

## `speechdemucs` — Real Time Speech Enhancement in the Waveform Domain

Source: https://arxiv.org/abs/2006.12847
Read: **abstract**. Archive: `results/v3/literature-20261102/speechdemucs.json` (SHA256 `ec8cb1b9841fbd0cd5ebe4f4662c27bdc2b333645ebe914e6087c90ad3059f82`).
Finding: Presents causal waveform speech enhancement with time/frequency objectives.
Relevance: Enhancement architectures are relevant, but speech benchmark performance is not music evidence.

## `nisqa` — NISQA: A Deep CNN-Self-Attention Model for Multidimensional Speech Quality Prediction with Crowdsourced Datasets

Source: https://arxiv.org/abs/2104.09494
Read: **abstract**. Archive: `results/v3/literature-20261102/nisqa.json` (SHA256 `ff9721642f98c1c0fd289cd1a051d410a7bc88b3030ec8bea54bd5d8768e2cf7`).
Finding: Predicts multidimensional speech quality, including noisiness and coloration.
Relevance: Speech-only quality predictions must not be presented as validated music listener scores.

## `cdpam` — CDPAM: Contrastive learning for perceptual audio similarity

Source: https://arxiv.org/abs/2102.05109
Read: **abstract**. Archive: `results/v3/literature-20261102/cdpam.json` (SHA256 `9ad9edff4f8dfa0de1df1e1c82e9dccc723410b2374dd6e74632e5b9f9be0692`).
Finding: Learns perceptual similarity through contrastive representations and human triplets.
Relevance: Potential diagnostic metric; requires domain and checkpoint qualification before use.

## `visqol` — ViSQOL v3: An Open Source Production Ready Objective Speech and Audio Metric

Source: https://arxiv.org/abs/2004.09584
Read: **abstract**. Archive: `results/v3/literature-20261102/visqol.json` (SHA256 `32aa16baa44cf3d3c668e64c1a125d7e414f2640dcfb51429818b1ddb2550a39`).
Finding: Describes an open source speech/audio quality tool and its limitations.
Relevance: Preferred candidate objective perceptual metric in audio mode; no ViSQOL result has been run here.

## `dnsmos` — DNSMOS: A Non-Intrusive Perceptual Objective Speech Quality metric to evaluate Noise Suppressors

Source: https://arxiv.org/abs/2010.15258
Read: **abstract**. Archive: `results/v3/literature-20261102/dnsmos.json` (SHA256 `50bb1dbe59b819c95b94998142a52c7cb4bb7f3cc7bc996c0f4b73e6bd321a1e`).
Finding: Introduces a non-intrusive perceptual metric for speech noise suppressors.
Relevance: Not a substitute for music listening tests.

## `scnet` — SCNet: Sparse Compression Network for Music Source Separation

Source: https://arxiv.org/abs/2401.13276
Read: **abstract**. Archive: `results/v3/literature-20261102/scnet.json` (SHA256 `49a09f13a1718139484de3bfcd0c84ca63e9b7bcbf44219bbfb5af1c78818d5c`).
Finding: Uses frequency-dependent sparse compression for efficient separation.
Relevance: Shows that band treatment and compute cost vary across separator architectures.

## `bss_eval` — Performance measurement in blind audio source separation

Source: https://api.crossref.org/works/10.1109/TSA.2005.858005
Read: **publisher metadata only**. Archive: `results/v3/literature-20261102/bss_eval.json` (SHA256 `7907f475f6a81012e7494849ea2f3186a37bb2440cc54a177ca95dcd538bd613`).
Finding: Verified title, authors, DOI and publication year only.
Relevance: Background evaluation reference; no claim of having read the method from Crossref metadata.

## `efron` — Bootstrap Methods: Another Look at the Jackknife

Source: https://api.crossref.org/works/10.1214/aos/1176344552
Read: **publisher metadata and abstract**. Archive: `results/v3/literature-20261102/efron.json` (SHA256 `16ffb77fb279f9a45199ab8ee3747ae697b227cbfcb3bf02294c297d1a30981f`).
Finding: Abstract introduces resampling to estimate sampling distributions.
Relevance: Resample independent songs, not augmented clips; cluster design is our protocol choice.

## `wilcoxon` — Individual Comparisons by Ranking Methods

Source: https://api.crossref.org/works/10.2307/3001968
Read: **publisher metadata only**. Archive: `results/v3/literature-20261102/wilcoxon.json` (SHA256 `1167c257b42e288bccc87f8edcd70464f3cfe86b2a2eb844cfa6082ee25a4d40`).
Finding: Verified title, author, DOI and publication year only.
Relevance: Historical rank-test reference; distributional assumptions must be stated separately.

## `musdb` — MUSDB18-HQ - an uncompressed version of MUSDB18

Source: https://zenodo.org/api/records/3338373
Read: **dataset description and license**. Archive: `results/v3/literature-20261102/musdb.json` (SHA256 `69453fda0aebecc2ea71b8421157decf2c6ffe4beef811df928d9c84d627c056`).
Finding: Read the release description, folder/signal specification and component license terms.
Relevance: Candidate named-song roster; research permission is source-specific and targets are processed.

## `mushra` — BS.1534 : Method for the subjective assessment of intermediate quality level of audio systems

Source: https://www.itu.int/rec/R-REC-BS.1534/en
Read: **landing-page description**. Archive: `results/v3/literature-20261102/mushra.json` (SHA256 `6ef8c3f37a8cc0f16ea1d45af7471b06a9c619a82763128e022aa3baeffb590f`).
Finding: Read the ITU recommendation landing page and version/status information.
Relevance: Listening protocol context; no listener data or MUSHRA compliance claim.

## `openunmix` — Open-Unmix - A Reference Implementation for Music Source Separation

Source: https://joss.theoj.org/papers/10.21105/joss.01667
Read: **JOSS landing page and Crossref metadata only**. Archive: `results/v3/literature-corrections-20261102T0621/openunmix_metadata.json` (SHA256 `ef03a68ad7180ca33c4bf4b619e4324752a594cefb3174161ad3183691017acf`).
Finding: Read the JOSS landing page, bibliographic metadata and links to the reference implementation.
Relevance: Reproducible separator software reference; not a full-method reading.

## `dfnettwo` — DeepFilterNet2: Towards Real-Time Speech Enhancement on Embedded Devices for Full-Band Audio

Source: https://arxiv.org/abs/2205.05474
Read: **abstract and bibliographic metadata**. Archive: `results/v3/literature-corrections-20261102T0621/dfnettwo.json` (SHA256 `3be3af66dce437bc6f85b63726398d910e1088e0c81ed9f8463e5f3548319464`).
Finding: Abstract describes more efficient full-band speech enhancement for embedded devices.
Relevance: Corrected reference for speech enhancement; does not establish music suitability.

## `nara` — NARA-WPE: A Python package for weighted prediction error dereverberation in Numpy and Tensorflow for online and offline processing

Source: https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf
Read: **paper abstract, introduction, scenario and offline WPE equations (sections 1-4.1); documentation and citation metadata; not a full experimental-method audit**. Archive: `results/v3/literature-methods-20261102T0626/nara_paper.pdf` (SHA256 `e1ce1fdb16323d6dd295c238570166e9007798e54f26d7dffe475c516a9996c7`).
Finding: Selected paper sections describe delayed multichannel prediction of late reverberation and iterative estimation of variance and filters.
Relevance: MIT implementation offers an independent restoration toolkit; early-speech targets and assumptions do not automatically transfer to music.
