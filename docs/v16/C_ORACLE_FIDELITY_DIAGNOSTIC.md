# Why near-one mel-SSIM does not establish waveform recovery

This is a post-result diagnostic of the same 21 predeclared official-validation EQ sources. It changes no audio, filter, metric, B1 trial, sample membership, threshold or test protocol. No gain, DC or delay correction is fitted. The original oracle report and all original scores remain unchanged. These descriptive measurements are not additional confirmatory tests of a method win.

## Scale sensitivity in the actual evaluator

The upstream `get_log_mel` uses `librosa.power_to_db(mel, ref=np.max)` separately for each signal. Multiplication of a nonsilent signal by a positive constant therefore cancels in the log spectrum wherever the absolute numerical floor is inactive. `compute_ssim` then independently maps each log-mel array to its own [0,1] range. The local canonical wrapper preserves these formulas and averages stereo to mono before the mel transform. A high score cannot establish correct absolute level, stereo detail or samplewise waveform equality. This is a property of the inspected implementation, not a proposed change to the reproduction metric.

Four synthetic gain controls use the unchanged upstream functions, a fixed generated stereo signal and no clipping. A level change of about −12 dB still produces SSIM within 1e-7 of one. Tiny values beyond the ideal [0,1] SSIM range or below zero KL are retained as floating-point outcomes; no score clipping was introduced.

| Synthetic gain | Level difference (dB) | mel-SSIM | KL, unscaled |
|---:|---:|---:|---:|
| 0.25 | -12.0412 | 0.9999999119 | 1.99e-09 |
| 0.50 | -6.0206 | 1.0000000058 | 1.26e-08 |
| 1.00 | +0.0000 | 1.0000000000 | 0 |
| 2.00 | +6.0206 | 1.0000000144 | -2.17e-08 |

## Observed waveform and level errors

For each source, direct SNR is `10 log10(mean(C²) / mean((O−C)²))`; RMSE is `sqrt(mean((O−C)²))`. Both channels and every sample of the registered common prefix are included, with no alignment, centering or gain fitting. Level difference is `10 log10(mean(O²)/mean(C²))`. Tables report arithmetic means of per-source values, including the dB values; a mean SNR is not a pooled waveform-energy ratio. Every eligible label and both existing normalization flags are shown.

| Group | Sources | Mean RMSE | Mean direct SNR (dB) | Mean level difference (dB) | SNR range (dB) |
|---|---:|---:|---:|---:|---|
| All | 21 | 0.047726 | 31.729 | -2.114 | [2.575, 79.857] |
| airy | 1 | 0.031966 | 18.793 | -1.060 | [18.793, 18.793] |
| boom | 3 | 0.089325 | 33.046 | -2.542 | [6.869, 79.857] |
| bright | 4 | 0.018073 | 32.522 | -0.746 | [16.632, 71.187] |
| dark | 3 | 0.066835 | 42.254 | -3.939 | [2.575, 67.262] |
| warm | 4 | 0.022425 | 32.863 | -0.711 | [12.030, 66.333] |
| xband | 6 | 0.056635 | 26.681 | -3.012 | [4.152, 64.976] |
| normalization_False | 9 | 0.002619 | 56.303 | -0.030 | [12.414, 79.857] |
| normalization_True | 12 | 0.081556 | 13.300 | -3.677 | [2.575, 28.697] |

The 12 sources flagged for missing normalization have mean level error −3.677 dB and mean direct SNR 13.300 dB despite their original mean mel-SSIM 0.99998. The flag was computed from the forward generator before scoring; it is not chosen from these errors. This supports the limitation already recorded: a shape inverse need not restore the original level. The nine unflagged sources also do not all reconstruct perfectly: direct SNR ranges from 12.414 to 79.857 dB. Removed DC, initial conditions, quantization and any other residual mechanism are not individually identified by this table.

## Decomposing the unchanged spectral loss

The registered MR-STFT averages `(spectral convergence + mean absolute natural-log magnitude error)/2` over FFT sizes 512/1024/2048 and both channels, with a magnitude floor of 1e-7. The decomposition below reproduces all 21 stored MR-STFT values to absolute tolerance 1e-10. A diagnostic low-energy bin means reference magnitude below −60 dB relative to the maximum in that channel/resolution. This post-result threshold only partitions an existing error sum; no bins are discarded from any metric. The low-bin share is first computed within each source and then averaged.

| Group | Convergence | Log component | MR-STFT | Low reference bins (%) | Log error in low bins (%) |
|---|---:|---:|---:|---:|---:|
| All | 0.185236 | 0.444821 | 0.315028 | 63.26 | 84.50 |
| airy | 0.114914 | 0.512344 | 0.313629 | 63.78 | 91.36 |
| boom | 0.231033 | 0.419432 | 0.325233 | 53.89 | 72.44 |
| bright | 0.080849 | 0.411269 | 0.246059 | 63.72 | 93.85 |
| dark | 0.248538 | 0.544956 | 0.396747 | 61.20 | 81.36 |
| warm | 0.088798 | 0.309781 | 0.199289 | 62.78 | 91.65 |
| xband | 0.276290 | 0.508588 | 0.392439 | 68.88 | 79.94 |
| normalization_False | 0.030271 | 0.288411 | 0.159341 | 68.13 | 99.70 |
| normalization_True | 0.301460 | 0.562128 | 0.431794 | 59.60 | 73.09 |

For the nine unflagged sources, 99.70% of the log-magnitude error lies in those low-energy bins on average. This localizes the measured log error; it does not prove that quantization alone caused it, that it is inaudible, or that the canonical metric should be replaced. LSD also uses an absolute spectral floor and remains reported unchanged in the original pilot. Different magnitude scaling, phase, signal floors and samplewise errors are distinct properties.

Mean float-to-clamped-PCM16 export RMSE is 0.000019 across all 21 sources, versus direct oracle-to-clean RMSE 0.047726. The export operation is not the same quantity as upstream input quantization; this comparison cannot isolate all quantization error. Every per-source value, raw pre-clamp RMSE and channel DC error is retained in the diagnostic JSON.

## Consequence for the project

The partial oracle demonstrates recovery of known EQ spectral shape on these validation samples. It does not demonstrate full waveform/level recovery or blind effect estimation. Keep mel-SSIM/KL for paper reproduction and retain the independent level-sensitive spectral checks, target guard, PQ and human listening required by the protocol. No threshold, search space or B1 success criterion changes as a result of this diagnostic.

Evidence: `outputs/v16_20261108T162135Z/oracle-fidelity-diagnostic/{intent,summary,result}.json`, `samples/`, and `synthetic-controls.json`; implementation `scripts/v16/diagnose_oracle_fidelity.py`. Source formulas: `vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py` (`get_log_mel`, `compute_ssim`), `scripts/v16/upstream_runtime.py` (`logmel`), and `src/sonic_panel/metrics.py` (`paired_metrics`). No learned evaluator call, official-test score or GPU hour was added.
