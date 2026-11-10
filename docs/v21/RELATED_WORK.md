# Related work — claim map for the prospective paper

The underlying sources were opened on 2026-11-10, with access receipts and 19-work coverage in RESEARCH_ALTERNATIVES.md. This document reuses that completed review; it does not claim new retrievals or independent replications. Every SC203 gain/cost forecast remains an assumption.

| Topic | Opened source and evidence level | Supported distinction |
|---|---|---|
| Fixed backbone | [SonicMaster](https://arxiv.org/html/2508.03448), full text | Latent flow music restoration is the reproduced system, not the new contribution. |
| Frozen waveform codec | [Stable Audio Open](https://arxiv.org/html/2407.14358v2), full text §2.1 | The Oobleck representation motivates separating decoder reconstruction from latent generation. |
| Controllable decoder features | [StableSR](https://arxiv.org/html/2305.07015v4), full text §3.2 | Feature wrapping and adjustable fidelity control precede the proposed adapter. |
| Closest image architecture | [PGSR](https://arxiv.org/html/2608.09133v2), full text §3.2 | Multiscale raw-input decoder conditioning with zero initialization is already established in images. |
| Audio gated residuals | [PIRA](https://www.isca-archive.org/interspeech_2026/yang26g_interspeech.pdf), full text §2 | Pitch/voicing-conditioned latent correction is an audio adapter precedent; it is not the same independent waveform-to-decoder path. |
| Multiscale consistency decoding | [Music2Latent](https://arxiv.org/html/2408.06500), full text §4.2 | Latent-derived features condition a jointly trained consistency network; generic multiscale conditioning is not novel. |
| Noisy-latent training and signal fusion | [LatentFlowSR](https://arxiv.org/html/2604.09188v2), full text §II-B/IV-E | Both autoencoder robustness and low-frequency replacement must be credited and compared. |
| Latent enhancement conditioning | [DiTSE](https://arxiv.org/html/2504.09381v2), full text §2; [AudioLBM](https://arxiv.org/html/2509.17609), full text §3.1 | Conditioning latent restoration differs from modifying the frozen waveform decoder, but remains close task prior art. |
| Alternative music representations | [epsilon-ar-VAE](https://arxiv.org/html/2509.14912v2), [SAME](https://arxiv.org/html/2605.18613), [GenAE](https://arxiv.org/html/2602.15749v2), full text | Better reconstruction does not establish drop-in compatibility with the fixed SonicMaster latent space. |
| Codec comparator | [DAC](https://arxiv.org/html/2306.06546), full text | A released audio codec supplies a descriptive control, not an alternative restored-latent system. |
| Effect transfer and latent optimization | [ITO-Master](https://arxiv.org/html/2506.16889v1), [LOUDAR](https://arxiv.org/html/2608.01972v1), full text, prior NOVELTY_M1 review | Effect fitting and inference-time restoration are established; limit M1 novelty to its tested composition. |
| Adjacent leads | [A2SB](https://research.nvidia.com/labs/adlr/A2SB/), project/abstract; [Self-Guidance](https://proceedings.mlr.press/v306/li26jy.html), abstract | Motivation only; do not infer unexamined implementation details or reported SC203 gains. |

Potential contribution: evidence that a particular restoration bottleneck exists under a controlled protocol, and an audio-specific intervention evaluated against strong controls. The scoped review found no identical method, but does not prove priority. Mel-SSIM/ViSQOL disagreement is a validity question, not a demonstration of human preference. No main-direction switch is inferred from these sources.
