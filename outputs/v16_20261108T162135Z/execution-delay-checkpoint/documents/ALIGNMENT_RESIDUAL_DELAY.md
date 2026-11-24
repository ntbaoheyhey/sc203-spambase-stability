# Residual delay model after known EQ phase

This follows the phase-reference diagnostics on all 29 validation sources whose filters were identified from the pinned generator: 21 shelf/xband operators and eight clarity/mud/vocal filters. It reads V/S only. All sources and three fixed windows (1–9, 10–18 and 20–28 seconds) are retained. It neither reads dataset clean audio nor changes a waveform, B1 formula, selection rule or gate.

The new hypothesis is narrower than “the audio is aligned”: if the discrepancy remaining after expected inverse-filter phase is a fixed shared delay, one delay should describe L/R and the three windows consistently. A circular cosine loss fits a shared delay on the predeclared grid −64 to +64 samples in steps of 0.125. It averages normalized channel contributions, fits no arbitrary phase intercept or polarity, and uses the earlier fixed coherence/power/frequency thresholds. Spectral zeros are excluded only where transfer phase is undefined under the prior fixed magnitude floor. This is a diagnostic model fit, not an audio correction.

Before reading the real V/S pairs, 87 controls applied the 29 forward filters to generated noise/tones and used a known restored-signal delay of −8, 0 or +8 samples. All 87 recovered that delay exactly on the grid. This checks sign and estimator behavior for those known operators; it does not prove that SonicMaster applies their exact inverse.

| Original Step0 flag | Sources / windows | Phase reference | Median absolute fitted shared delay (samples) | Windows with absolute fit >1 | Sources with three-window fit span >1 |
|---|---:|---|---:|---:|---:|
| No | 19 / 57 | Raw | 0.5000 | 20/57 | 6/19 |
| No | 19 / 57 | Inverse filter | 0.3750 | 17/57 | 2/19 |
| Yes | 10 / 30 | Raw | 4.8125 | 28/30 | 8/10 |
| Yes | 10 / 30 | Inverse filter | 0.5625 | 12/30 | 5/10 |

All 87 real windows have coherent bins and none hits the delay-search boundary. For the ten originally flagged sources, the median three-window span falls from 3.625 to 1.125 samples after the inverse-phase reference. The reduced fitted delay supports a substantial filter-phase contribution. However, 12 of their 30 windows still exceed one sample, and five sources have a fitted-delay span over one sample. The residual is not established to be one constant physical delay. The raw phase-based fit also differs from the original cross-correlation argmax; these counts cannot replace the registered timing count.

These data support keeping expected effect phase distinct from export delay when interpreting Step0. A best-fit phase slope can absorb imperfect restoration, a different filter, codec artifacts or spectrum-dependent phase; it is not automatically a causal estimate of latency. Microphone and nonlinear cases remain outside this known-filter diagnostic. The original 387/1,400 flags and gate FAIL stay authoritative, with no shifted channels, removed examples or new method scores.

Evidence: `outputs/v16_20261108T162135Z/alignment-residual-delay-val/{intent,synthetic-controls,records,result}.json`; source `scripts/v16/alignment_residual_delay_val.py`. The parameters and input hashes were written before the controls and real-audio read.
