# Baseline profile of the original lag flags

Post-hoc descriptive analysis of existing run1400 baseline scores. No waveform was read, no metric was recomputed, and no B1 configuration or subset was chosen. The original 387/1400 flags and the failed gate remain unchanged.

Flags reuse the original any-pair/any-channel absolute correlation lag above one sample or silent/edge rule. They do not identify physical delay. Degradation types overlap; source, variant and effect composition differ between strata. These contrasts cannot establish a causal timing penalty.

| Group | Samples / sources | Flagged samples / sources | Flagged % |
|---|---:|---:|---:|
| All | 1400 / 200 | 387 / 157 | 27.64 |
| Single | 800 / 200 | 171 / 113 | 21.38 |
| Double | 400 / 200 | 135 / 98 | 33.75 |
| Triple | 200 / 200 | 81 / 81 | 40.50 |
| type:airy | 44 / 39 | 2 / 2 | 4.55 |
| type:big | 75 / 66 | 10 / 10 | 13.33 |
| type:boom | 56 / 48 | 21 / 19 | 37.50 |
| type:bright | 77 / 67 | 9 / 9 | 11.69 |
| type:clarity | 74 / 66 | 40 / 34 | 54.05 |
| type:clip | 211 / 143 | 47 / 39 | 22.27 |
| type:comp | 247 / 144 | 52 / 46 | 21.05 |
| type:dark | 77 / 65 | 7 / 6 | 9.09 |
| type:mic | 109 / 79 | 35 / 30 | 32.11 |
| type:mix | 143 / 110 | 23 / 21 | 16.08 |
| type:mud | 86 / 72 | 34 / 27 | 39.53 |
| type:punch | 85 / 76 | 18 / 18 | 21.18 |
| type:real | 223 / 140 | 140 / 97 | 62.78 |
| type:small | 80 / 66 | 16 / 16 | 20.00 |
| type:stereo | 201 / 116 | 50 / 43 | 24.88 |
| type:vocal | 76 / 60 | 56 / 45 | 73.68 |
| type:volume | 92 / 75 | 24 / 24 | 26.09 |
| type:warm | 77 / 63 | 32 / 26 | 41.56 |
| type:xband | 167 / 119 | 68 / 54 | 40.72 |

| All: stratum | Contrast | Mean [95% source CI] | Samples / sources |
|---|---|---|---:|
| unflagged | ssim_V_minus_X | -0.249125 [-0.258510, -0.240343] | 1013 / 200 |
| unflagged | ssim_S_minus_V | +0.051550 [+0.047775, +0.055864] | 1013 / 200 |
| unflagged | ssim_S_minus_X | -0.197575 [-0.209420, -0.185849] | 1013 / 200 |
| unflagged | pq_S_minus_X | +0.616087 [+0.545371, +0.686601] | 1013 / 200 |
| unflagged | kl_x1000_S_minus_X | -3.371529 [-3.745549, -3.020655] | 1013 / 200 |
| flagged | ssim_V_minus_X | -0.186460 [-0.197854, -0.176683] | 387 / 157 |
| flagged | ssim_S_minus_V | +0.096041 [+0.086947, +0.104103] | 387 / 157 |
| flagged | ssim_S_minus_X | -0.090420 [-0.106687, -0.075581] | 387 / 157 |
| flagged | pq_S_minus_X | +0.819152 [+0.709793, +0.927409] | 387 / 157 |
| flagged | kl_x1000_S_minus_X | -6.752887 [-7.580486, -6.023167] | 387 / 157 |

All 23 groups × two strata × five contrasts are retained in the CSV, including empty strata. Intervals use 1,000 source-cluster resamples with seed 20261108 and are descriptive, without multiplicity-adjusted significance claims. The original branch support/metric recipes are retained; this is not the proposed common-support canonical-runtime B1 comparison.

A higher or lower baseline gain within a flagged stratum does not validate alignment, decide a route, or show that B1 helps. No test-derived threshold, exclusion, correction or method choice follows from this diagnostic.

Evidence: `outputs/v16_20261108T162135Z/lag-baseline-profile/result.json`, `coverage.csv`, `stratified_baseline_deltas.csv`, `per_sample.csv`.
