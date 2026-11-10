# FGD novelty search — preparatory, incomplete

Searches executed during Phase R on 2026-11-10, under AUTHORIZATION.md:90. No adapter code or training was started. The audio-hash prerequisite stop interrupted the review. This document records leads and does **not** certify novelty or identify an identical method.

## Query log

1. audio restoration latent decoder degraded input conditioned VAE adapter skip connections 2024 2025 2026
2. site:arxiv.org audio variational decoder noisy input conditioning enhancement feature injection
3. site:ismir.net 2024 2025 audio restoration autoencoder decoder conditioning
4. ICASSP 2025 2026 speech enhancement frozen decoder input conditioned latent diffusion
5. site:isca-archive.org 2024 2025 2026 speech enhancement decoder skip
6. site:proceedings.neurips.cc 2024 2025 audio restoration latent decoder conditional
7. site:proceedings.mlr.press 2024 2025 2026 audio restoration decoder adapter
8. audio restoration frozen decoder adapter
9. speech enhancement VAE decoder degraded
10. audio restoration controllable feature wrapping OR conditional decoder

Search scope covers arXiv, ISMIR, ICASSP, Interspeech and NeurIPS/ICML. Query coverage is not proof of exhaustive literature coverage. Search snippets were used to find candidates; paper-specific claims below distinguish retrieved primary pages from unreviewed leads.

## Retrieved primary sources and provisional distinctions

| Source | Retrieved evidence | Relation to proposed FGD |
|---|---|---|
| [DiTSE, arXiv 2504.09381v2](https://arxiv.org/html/2504.09381v2) | Primary HTML retrieved; latent diffusion with robust speech conditioning | Must inspect decoder architecture in full before ruling out decoder-side conditioning; no identity verdict yet. |
| [PGSR, arXiv 2608.09133v2](https://arxiv.org/html/2608.09133v2) | Abstract explicitly describes multiscale pixel features injected into a frozen VAE decoder | Direct image-domain precedent; FGD must credit this architecture rather than claim generic decoder injection as new. Audio-specific gate, waveform features and evidence still need review. |
| [StableSR, arXiv 2305.07015v4](https://arxiv.org/html/2305.07015v4) | Primary HTML describes controllable feature wrapping and a scalar fidelity control | Image-domain precedent for the proposed strength parameter; exact module comparison remains pending. |
| [LatentFlowSR, arXiv 2604.09188v2](https://arxiv.org/html/2604.09188v2) | Primary HTML describes a noise-robust audio autoencoder and latent conditional flow matching; includes low-frequency replacement analysis | Relevant audio baseline. Full decoder and replacement equations still need inspection before asserting an exact difference. |
| [LOUDAR project](https://michalsvento.github.io/loudar/) | Primary project abstract describes per-input latent degradation-operator optimization under a diffusion prior | Different stated intervention from decoder feature injection. Reuse the existing full-text review in docs/v20/NOVELTY_M1.md; inspect its decoder before final novelty verdict. |

Other leads: [AudioVAE-MASR](https://www.mdpi.com/2076-3417/16/13/6760) (publisher fetch returned HTTP 429; search abstract describes masked latent recovery), [Audio Super-Resolution with Latent Bridge Models](https://proceedings.neurips.cc/paper_files/paper/2025/hash/4572bc2f514e627914cbe60d0398a2d1-Abstract-Conference.html), [conditional latent diffusion with dual context learning](https://arxiv.org/abs/2501.10052), [Music2Latent](https://ismir2024program.ismir.net/poster_172.html), and Pitch-Injected Residual Adapter (Interspeech 2026; primary paper not yet verified). These are candidates, not established matches.

After a new explicit continuation resolves the hash contract, inspect the exact point of conditioning in each closest method: latent generator, latent correction, waveform postprocessing, or multiscale frozen decoder blocks. Confirm whether the input is degraded audio, whether the decoder is frozen, zero initialization, and prompt/degradation gating. An identical prior method triggers the user's stop rule. Do not code the adapter before completing this comparison. Stable Audio Open arXiv 2407.14358 is required background; the existing v20 full-text verification can be reused with its receipt.

## Completed scoped comparison — 2026-11-10, section-5e continuation

The earlier incomplete status above is historical. The audio-provenance amendment and section 5e permit this preparation. Ten original queries are retained, with eight additional searches covering SAME, latent bridges, frozen audio-decoder adapters, AudioVAE-MASR, ISMIR, ICASSP/WASPAA/DAFx and ICML restoration. Opened primary links, access date, exact claim scope and evidence levels are recorded in RESEARCH_ALTERNATIVES.md; cached-byte hashes are in `outputs/v16_20261108T162135Z/v21/literature/2026-11-10T192924.099655+0000/primary-sources.json`. PIRA has its original PDF receipt. Publisher HTTP failures are preserved; AudioVAE-MASR methods were subsequently read through the web tool.

| Closest work | Verified conditioning location and difference from FGD |
|---|---|
| [StableSR](https://arxiv.org/html/2305.07015v4), full text §3.2 | Image encoder features modulate decoder features with adjustable strength. This is a direct architectural precedent, not a novel FGD ingredient. |
| [PGSR](https://arxiv.org/html/2608.09133v2), full text §3.2 | Raw-image multi-scale features enter frozen decoder stages through zero-init projections. FGD adapts this pattern to stereo audio and restoration-specific gating; generic decoder grounding is already prior art. |
| [PIRA](https://www.isca-archive.org/interspeech_2026/yang26g_interspeech.pdf), full text §2 | F0/voicing side information supplies gated residuals to quantized latents before a frozen decoder. It is audio and gated, but not independent degraded-waveform features injected into several decoder stages. |
| [Music2Latent](https://arxiv.org/html/2408.06500), full text §4.2 | A decoder upsamples the compressed latent to condition a jointly trained consistency network at every scale. This is not a second, uncompressed X pathway into a frozen restoration decoder. |
| [DiTSE](https://arxiv.org/html/2504.09381v2), full text §2 | VAE/SSL speech features and a conditioner guide the latent diffusion transformer; the reviewed method does not place FGD-style raw-input taps inside the waveform decoder. |
| [LatentFlowSR](https://arxiv.org/html/2604.09188v2), full text §II-B | Perturbed-latent autoencoder training addresses decoding mismatch; low-band replacement is a separate signal-domain baseline. No claimed FGD novelty for either mechanism. |
| [AudioLBM](https://arxiv.org/html/2509.17609), full text §3.1 | A bridge maps low-resolution to high-resolution latents; the pretrained decoder consumes the resulting latent. |
| [Dual-context cLDM](https://arxiv.org/html/2501.10052), full text §2 | Noisy latents and text condition the denoising network, while the VAE and vocoder remain fixed. |
| [AudioVAE-MASR](https://www.mdpi.com/2076-3417/16/13/6760), full text §3.1–3.2 | Degraded context guides masked clean-latent reconstruction; the frozen waveform decoder takes the restored latent only. Its transformer “decoder” must not be confused with the codec decoder. |

**Scoped verdict:** no identical audio method was found in the reviewed sources. This completes the requested literature-before-code check for preparatory implementation; it is not a proof of priority or a training authorization. The defensible candidate contribution is causal evidence plus controlled use of degraded audio at decoding, with prompt-family routing, exact off behavior and independent quality gates. A generic “first input-conditioned decoder” claim is unsupported. F0 remains closed until the full audited Phase R codec branch; if later literature establishes identity, park that branch and continue independent work under section 5e.
