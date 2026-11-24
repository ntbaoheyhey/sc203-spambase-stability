# Canonical clipping evaluator audit

Verified: both implementations give identical results on the same WAVs after matching dtype and support. The full-cohort roughly14× discrepancy is not an implementation or ×1000 scaling mismatch. The cohorts have different source/variant/degradation composition; matched-pair results below are far closer.

## Canonical definition

Use the unchanged upstream function: STFT n_fft2048/hop512, squared magnitude input S, librosa.spectral_flatness(S=S) with default power2, mean over frames, absolute difference to clean, ×1000. Thus the flatness operation effectively acts on fourth-power magnitudes. Both code paths share this convention. This is a spectral proxy, not the fraction of clipped samples. No evidence here authorizes changing the paper metric.

Default upstream soundfile loading yields float64. A float32/float64 mismatch caused the first local audit to fail; that FAIL is retained. The subsequent dtype-matched audit scores all explicitly clip-labelled rows of both runs.

| Run | Branch | N samples/sources | Historical | Canonical original support | Canonical common support |
|---|---|---:|---:|---:|---:|
| R2-alt474 | input | 74/74 | 0.151848648 | 0.151673611 | 0.151848648 |
| R2-alt474 | sonicmaster | 74/74 | 0.142416450 | 0.142252537 | 0.142416450 |
| run1400 | input | 211/143 | 0.010770756 | 0.010770756 | 0.010781411 |
| run1400 | sonicmaster | 211/143 | 0.001393785 | 0.001393785 | 0.001395489 |
| run1400 | vae | 211/143 | 0.010298032 | 0.010298032 | 0.010299414 |

Matched source+variant pairs (Mac−GPU):

| Branch/support | N | Mean delta [95% source CI] | GPU mean | Mac mean |
|---|---:|---|---:|---:|
| input/canonical_original | 11 | +0 [+0, +0] | 0.0074203103 | 0.0074203103 |
| input/canonical_common | 11 | +0 [+0, +0] | 0.0074292722 | 0.0074292722 |
| sonicmaster/canonical_original | 11 | -1.54310295e-07 [-3.68108649e-07, -9.5785389e-09] | 0.0051594464 | 0.00515929209 |
| sonicmaster/canonical_common | 11 | -1.54310295e-07 [-3.68108649e-07, -9.5785389e-09] | 0.00516507957 | 0.00516492526 |

Max same-WAV implementation difference: 0. Residual matched-pair differences include PCM quantization, support and inference; this is not an isolated device experiment. Original values remain historical; the canonical columns supersede them for future comparable analysis. Matching the two team evaluators does not reproduce the much larger absolute clipping value reported by the paper.

Evidence: `outputs/v16_20261108T162135Z/baseline-reports/clipping_summary.json`, `canonical_clip_per_sample.csv`, `clip-audit-dtypefix/result.json`.
