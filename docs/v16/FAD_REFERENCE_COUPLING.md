# FAD reference pairing and extrapolation sensitivity

This follow-up uses only the original run1400 CLAP embeddings. No audio metric, CLAP inference or new method score is computed. Original reported FAD values and the earlier paired-source analysis remain unchanged.

For each of the earlier 30 candidate-source subsets, retain exactly the same processed audio embeddings and choose a clean reference subset independently from the same finite pool of 200 sources. Both sides contain all seven variants/repetitions per source. Five fixed seeds are used at each size. Independent subsets can overlap; this is not an external reference population. All 15 full-pool branch/seed checks reproduce the original FAD within 1e-6.

| SonicMaster sources / samples | Paired reference FAD | Independent reference FAD | Clean-to-clean composition FAD |
|---|---:|---:|---:|
| 14 / 98 | 0.300158 | 0.595908 | 0.570264 |
| 29 / 203 | 0.239643 | 0.436347 | 0.38091 |
| 57 / 399 | 0.191326 | 0.275078 | 0.216037 |
| 100 / 700 | 0.152414 | 0.186767 | 0.102596 |
| 143 / 1001 | 0.125572 | 0.143935 | 0.045731 |
| 200 / 1400 | 0.109114 | 0.109114 | -8.66197e-08 |

The clean-to-clean column measures composition mismatch between the two chosen reference source sets, not restoration error. Its full-pool value of about -8.66e-8 is eigendecomposition roundoff around zero and is retained without clipping. Independent reference sampling raises the small-subset FAD here. Pairing therefore affects the size curve, but changing reference draws does not remove the paper gap: at the full pool both designs remain SonicMaster FAD 0.109114, versus the received paper value 0.073.

| Branch | Paired 1/n intercept | Independent-reference 1/n intercept |
|---|---:|---:|
| input | 0.164626 | 0.160732 |
| sonicmaster | 0.119921 | 0.115714 |
| vae | 0.263645 | 0.261998 |

The all-size independent-reference SonicMaster intercept is 0.115714, still above the finite-pool point. A positive 1/n slope is compatible with finite-sample bias, but a fitted intercept above the actual largest-sample value also exposes model-fit limitations. It is not a corrected population score.

A post-analysis fit-range sensitivity check retains every listed lower cutoff rather than selecting a favorable extrapolation. These fits reuse the same data and are descriptive, not independent tests.

| Minimum sources in fit | Distinct sizes | SonicMaster paired intercept | Independent-reference intercept |
|---|---:|---:|---:|
| 14 | 6 | 0.119921 | 0.115714 |
| 29 | 5 | 0.100344 | 0.069346 |
| 57 | 4 | 0.080761 | 0.050462 |
| 100 | 3 | 0.065390 | 0.033507 |

Five-seed ranges are not confidence intervals. Subsets overlap; repeated clean embeddings, covariance rank and only 200 source identities limit population inference. This control identifies reference-composition sensitivity without attributing the whole paper gap to it. It provides no basis to replace the original FAD values or relax any B1 success criterion.

Figure: `outputs/v16_20261108T162135Z/fad-reference-coupling-report-v2/fad_reference_sensitivity.png`. Raw draws/subset identities: `outputs/v16_20261108T162135Z/fad-reference-coupling/comparison.csv` and `source_subsets.json`. All branch/cutoff fits: `outputs/v16_20261108T162135Z/fad-reference-coupling-report-v2/fit_sensitivity.json`.
