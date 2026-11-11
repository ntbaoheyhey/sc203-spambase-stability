# Alternatives to test against FGD

Review accessed 2026-11-10 UTC. This is a prospective research ranking, not a selection from test outcomes. Phase R, F0 and F1 gates remain binding; no main-direction switch is made. Source receipts: `outputs/v16_20261108T162135Z/v21/literature/2026-11-10T192924.099655+0000/primary-sources.json` and the earlier PIRA retrieval receipt. The literature search is scoped, not exhaustive.

## Evidence and ranking

The sealed 24-source train dev-2 descriptive result is `outputs/v16_20261108T162135Z/v20b/codec-score-dev-2/collected/codec/result.json`. Rounded Mel-SSIM is X 0.780, V 0.534, S 0.607, Cv 0.644; PQ is Cv 7.782 versus clean 7.789. These motivate separating faithful reconstruction from perceived quality. They do not establish the registered forty-source branch or a universal bound on D(z). Full-support ViSQOL and sensitivity interpretation waits for all eight ablation owners and their audit.

All gain ranges and T4-hour ranges below are **assumptions for pilot planning**, not results reported by the cited papers or measured SC203 timings. They exclude the common pinned CPU metric pipeline and require a timed fit/memory dry-run before reservation. A pilot is capped at four T4-hours, uses only verified official-train data and cannot delay Phase R/F0. A range beyond four hours describes later work, not current pilot authority. Negative gain is possible for every learned candidate.

| Priority | Candidate and closest prior | Expected response to this bottleneck (assumption) | T4-hour plan (assumption) | Main risk / distinguishing experiment |
|---|---|---|---|---|
| 1, mandatory diagnostic | Evaluation-validity analysis, with codec controls [S1,S5,S8,S11] | No new waveform gain; determine whether the roughly 0.36 clean-codec Mel-SSIM loss represents audible damage or metric sensitivity | 0 new GPU; stored-score analysis | ViSQOL is itself an objective proxy. Report R0/R2 paired changes, correlation, timing/gain/EQ sensitivity; do not equate correlation with listening validity. |
| 2, main gated bet | FGD on frozen Oobleck [S2,S3,S4] | Pilot target +0.05 over Cv is the user's F0 gate, not a forecast. External X features could recover information absent from latent codes | <=4 F0; later F1 unknown until profiling | Copying degradation from X; generic feature injection already exists. Compare no gate, X=C, matched-RMS noise and w=0. |
| 3, cheap competitor | M1 DSP-edit transfer [S12] | Potentially preserves X's approximately 0.78 structure while transferring S's mastering edits; net gain unknown, especially for non-invertible types | 0 GPU for existing CPU fit; learned metrics CPU | EQ/dynamics estimation is prior art; undoing restoration is possible. Fit V→S, apply to X, retain registered fallbacks. No claim that X is a clean target. |
| 4, cheap competitor | Low-band / band-wise residual fusion [S5,S6] | Test a +0.00 to +0.05 Mel-SSIM planning range on appropriate degradations; no generic clean low-band assumption | 0 GPU for DSP pilot | Bass/noise/reverb may already be corrupted. Lock cutoff on fgd-select only; disclose degradation-specific failures. |
| 5 | Decoder adaptation on restored/noisy latents, without X [S5,S18] | Test +0.00 to +0.04 over S; decoder adaptation may exceed the observed Cv value because that value is not a mathematical ceiling | <=4 pilot, 4–12 follow-up | Can only exploit information present in z; training shift and perceptual collapse. Match capacity/loss/budget against FGD and distinguish noisy E(C) from real predicted z. |
| 6 | Latent refinement / inverse optimization against X [S13,S6] | Test +0.00 to +0.03 with preservation constraints, while allowing negative perceptual changes | <=4 small pilot; per-clip cost grows with iterations | Optimizing to degraded X can reproduce the corruption. Require an identified degradation model and fixed stopping rule; no latent tuning to clean dev targets. |
| 7 | Better codec: SAME-L, epsilon-ar-VAE, GenAE [S7,S8,S9] | Existing SAME-L/DAC/EnCodec descriptive rows can test whether the codec deficit changes. Replacement gains in SonicMaster are unknown | 0 added generation for existing comparison; <=4 compatibility pilot only | A new latent basis is not plug-compatible with the trained DiT even at equal dimensionality. Full replacement needs mapping/retraining and a new budget; reconstruction superiority alone is insufficient. |
| 8 | Consistency / one-step fidelity model [S10,S5] | Speed may improve; no demonstrated remedy for information already lost at the bottleneck | <=4 feasibility pilot; full distillation likely >12 | Teacher bias can be distilled too. Music2Latent is a different jointly trained representation, not a drop-in Oobleck decoder. Separate speed and fidelity claims. |

No candidate currently has verified SC203 evidence of dominating FGD. Therefore there is no evidence-backed direction-switch proposal. If later train results favor an alternative, write DIRECTION_PROPOSAL with paired results, cost and scope; continue only the already-open branches until the user chooses.

## Opened primary-source ledger

All links below were opened on **2026-11-10 UTC**. “Verified (full text)” applies to the specific architecture/method claim listed, not independent replication of the paper's efficacy. Project/abstract sources support only their stated scope. This ledger contains 19 distinct works, including 15 from 2025–2026; dates are publication/version dates, not search-engine crawl dates.

| ID | Work / date / evidence level | Claim used here |
|---|---|---|
| S1 | [SonicMaster, 2025 preprint / 2026 revision](https://arxiv.org/html/2508.03448), verified (full text, architecture) | Text/audio-conditioned latent flow restoration is the fixed backbone being studied. |
| S2 | [StableSR, 2023 / 2024 revision](https://arxiv.org/html/2305.07015v4), verified (full text, §3.2) | Encoder/decoder feature wrapping with adjustable strength precedes FGD. |
| S3 | [PGSR, 2026](https://arxiv.org/html/2608.09133v2), verified (full text, §3.2 and appendix) | Multi-scale raw-image features enter a frozen VAE decoder through zero-initialized projections. This is the closest architectural precedent. |
| S4 | [PIRA, Interspeech 2026](https://www.isca-archive.org/interspeech_2026/yang26g_interspeech.pdf), verified (full text, §2) | Pitch/voicing side information creates a gated correction to codec latents; the decoder is frozen. |
| S5 | [LatentFlowSR, 2026](https://arxiv.org/html/2604.09188v2), verified (full text, §II-B and IV-E) | Noise-robust autoencoder training and low-frequency replacement are relevant baselines. |
| S6 | [AudioLBM, NeurIPS 2025](https://arxiv.org/html/2509.17609), verified (full text, §3.1 and compression appendix) | The restoration bridge maps degraded to target latents; a pretrained decoder renders the result. |
| S7 | [epsilon-ar-VAE, 2025](https://arxiv.org/html/2509.14912v2), verified (full text, generator) | A music reconstruction codec with an asymmetric decoder and perceptually motivated training; latent compatibility is not established. |
| S8 | [SAME, 2026](https://arxiv.org/html/2605.18613), verified (full text, architecture/objectives) | Transformer resampling and semantic/phase-related objectives offer an alternative representation, not an Oobleck weight replacement. |
| S9 | [GenAE, 2026](https://arxiv.org/html/2602.15749v2), verified (full text, §2) | Architecture and training optimize compression, speed and reconstruction for generative use. |
| S10 | [Music2Latent, ISMIR 2024](https://arxiv.org/html/2408.06500), verified (full text, §4.2) | Upsampled compressed latent features condition a consistency network at multiple scales. There is no independent degraded-waveform path into a frozen Oobleck decoder. |
| S11 | [Stable Audio Open, 2024](https://arxiv.org/html/2407.14358v2), verified (full text, §2.1) | The 64-channel variational waveform autoencoder uses a convolutional decoder. |
| S12 | [ITO-Master, 2025](https://arxiv.org/html/2506.16889), verified (full text; prior review in NOVELTY_M1) | Inference-time optimization of mastering style/effects limits M1's novelty claims. |
| S13 | [LOUDAR, 2026](https://arxiv.org/html/2608.01972v1), verified (full text; prior review in NOVELTY_M1) | Clean-latent inference alternates with fitting a latent degradation operator under a diffusion prior. |
| S14 | [DiTSE, 2025](https://arxiv.org/html/2504.09381v2), verified (full text, §2.2–2.4) | Degraded speech features condition latent generation; this differs from multiscale decoder adaptation. |
| S15 | [Dual-context cLDM, 2025](https://arxiv.org/html/2501.10052), verified (full text, §2) | Noisy latents and text condition the denoising network; VAE/vocoder stay fixed. |
| S16 | [DAC, NeurIPS 2023](https://arxiv.org/html/2306.06546), verified (full text, model) | Quantized audio codec comparator already included in Phase R; no new duplicate scoring is needed. |
| S17 | [A2SB, 2025](https://research.nvidia.com/labs/adlr/A2SB/), abstract/project only | Music bandwidth extension/inpainting with bridges motivates a different generative formulation; no detailed decoder identity claim. |
| S18 | [Self-Guidance, ICML 2026](https://proceedings.mlr.press/v306/li26jy.html), abstract only | Training aligns decoder features for continuous versus quantized inputs without inference-time changes; not evidence for FGD gains. |
| S19 | [AudioVAE-MASR, 2026](https://www.mdpi.com/2076-3417/16/13/6760), verified (full text, §3.1–3.2 through web retrieval) | A masked latent restoration model feeds a frozen AudioVAE; its transformer decoder is not an adapted waveform decoder. |

Additional lead: [TF-Restormer, ICML 2026](https://proceedings.mlr.press/v306/shin26c.html), abstract only, opened the same date; rate-decoupled query synthesis is not assumed to share FGD's architecture. Publisher fetch errors for AudioVAE-MASR remain in the original receipts; successful later web access resolved the reading gap without rewriting those receipts.

## 2026-11-11T01:09:23.131875+00:00 — sealed forty-source evidence update

Verified local evidence: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json` (SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`), accessed 2026-11-11; original 40-source audit PASS. The completed initial cohort supersedes the earlier pending-result wording; the registered 100-source extension remains unfinished. No test result, new metric request, or repeated statistical analysis was used.

The forty-source results strengthen the priority of evaluation-validity analysis and the conditional decoder experiment, without proving that FGD will improve restoration. X=0.761023, V=0.532584, S=0.609379, Cv=0.652537. The stored clean-codec minus S gap is 0.043158; it is a descriptive reference gap, not a bound or a forecast.

Original clean-codec comparison means (Mel-SSIM / ViSQOL) are DAC-44k 0.764138 / 4.200419; EnCodec-48k 0.780886 / 4.384190; SAME-L 0.717813 / 4.080818. These support better reconstruction as an alternative worth studying, but not replacement compatibility with SonicMaster. Keep the existing prospective ranking and no-X/M1 controls; do not switch the main direction from descriptive codec results. No cheap alternative pilot is launched while the registered extension needs resources.
