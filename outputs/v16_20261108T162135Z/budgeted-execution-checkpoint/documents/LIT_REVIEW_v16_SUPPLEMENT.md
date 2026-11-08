# Supplement: latent arithmetic precedent

Hendrik Vincent Koops, Hao Hao Tan, Elio Quinton. *On the Geometry of Music Bandwidth Extension in Latent Spaces of Audio Codecs*. ISMIR 2026; arXiv:2608.03721v1, 4 August 2026. [Primary full text](https://arxiv.org/html/2608.03721v1).

Read abstract, sections 1–6, four tables, four figure captions and all references. Figure images were not visually inspected. The original fifteen-source reading gate is unchanged.

The method estimates a global clean-minus-degraded latent displacement from training pairs, then decodes shifted test latents. “Zero parameters” therefore does not mean no fitted training statistic. It probes four codecs, including Stable Audio Open. Its results are task-dependent; bandwidth-extension behavior does not generalize uniformly to clipping or reverberation. Some displayed baseline rows duplicate each other; their numerical provenance is unresolved here, so no performance figure is adopted.

This pre-empts broad novelty for inexpensive codec-based arithmetic restoration. It does not establish B1's paired S/V waveform-detail transfer.

| Additional option | Expected gain | PQ risk | Novelty | New T4 cost | Main risk | A/A* scope |
|---|---|---|---|---|---|---|
| G: train-estimated latent mean shift | Unmeasured on SonicMaster tasks | Unmeasured | Direct precedent | Unestimated | Decoder remains; task dependence | Comparator, insufficient alone |

Decision unchanged: B1 first, original rubric 14/21, no new experiment authorized or launched. Archive: `outputs/v16_20261108T162135Z/geometry-literature-supplement/result.json`.

The construction in §3.2 is T = mean(E(C_train) − E(X_train)), estimated from up
to 8,192 paired 1.5-second chunks; inference uses D(E(X_test) + T). In contrast,
fixed B1 uses the current sample's S and V to estimate a waveform-STFT edit and
applies it to X. It needs no fitted global latent displacement, but its S still
requires the existing SonicMaster inference. Thus B1 is not a computational
replacement for that model, and no parameter-free label should hide the cost
of producing S. The latent-shift method's output still passes through a decoder;
the present B1 hypothesis concerns retaining observed waveform detail after
decoding. Neither construction alone proves a fidelity or perceptual advantage.

The paper's §3.1 evaluates other music datasets. They are literature context
only; none is downloaded or used for SC203. Its BWE metrics and published
comparison rows are not substituted for SonicMaster's locked test criteria.
