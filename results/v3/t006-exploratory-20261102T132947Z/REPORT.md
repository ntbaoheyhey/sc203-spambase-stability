# Exploratory validation sensitivity and failure review

**Exploratory only.** Existing fixed pilot validation outputs; clip labels and source-clip proxy groups are not verified songs. No confirmatory claim, tuning, gate selection, new inference or test audio.

Five fixed standard-branch contrasts are reported for ALL, DT0, DT4 and DT6. Leave-one-clip-out recomputes the unweighted remaining-clip mean. The two bootstrap units are individual clip labels and existing unverified source-clip proxy groups, with equal weight per unit. Repeated conditions are dependent; neither bootstrap establishes independent-song uncertainty. Seeds 203/1203/2203 use 10,000 resamples each. Percentile intervals and bootstrap fractions are descriptive; no p-values or inference-seed replication is claimed.

Full-minus-base mean: -1.300534357 dB. Leave-one-clip-out mean range: -1.432397704 to -0.378302530 dB. Negative cases: 8/12; below -3 dB: 1. There are fewer than ten negative full-minus-base cases. All twelve cases are included below in ascending delta order, with four nonnegative comparisons explicitly labelled; no extra failures were invented.

[Summary CSV](summary.csv), [all paired deltas and source rows](paired_deltas.csv), [leave-one-clip-out CSV](leave_one_clip_out.csv), [seed sensitivity](seed_sensitivity.csv), [seed endpoint ranges](seed_endpoint_spread.csv), [failure table](failure_cases.csv).

| Rank | Clip label | Full-base dB | Classification | Evidence |
|---|---|---:|---|---|
| 1 | 215_DT0 | -11.445084453 | negative_delta | [case](cases/215_DT0.md) / [CSV](cases/215_DT0.csv) / [plot](cases/215_DT0.png) |
| 2 | 215_DT6 | -2.109951569 | negative_delta | [case](cases/215_DT6.md) / [CSV](cases/215_DT6.csv) / [plot](cases/215_DT6.png) |
| 3 | 223_DT6 | -1.103411203 | negative_delta | [case](cases/223_DT6.md) / [CSV](cases/223_DT6.csv) / [plot](cases/223_DT6.png) |
| 4 | 223_DT0 | -1.091552513 | negative_delta | [case](cases/223_DT0.md) / [CSV](cases/223_DT0.csv) / [plot](cases/223_DT0.png) |
| 5 | 65_DT6 | -0.059248515 | negative_delta | [case](cases/65_DT6.md) / [CSV](cases/65_DT6.csv) / [plot](cases/65_DT6.png) |
| 6 | 223_DT4 | -0.015987998 | negative_delta | [case](cases/223_DT4.md) / [CSV](cases/223_DT4.csv) / [plot](cases/223_DT4.png) |
| 7 | 169_DT6 | -0.014188876 | negative_delta | [case](cases/169_DT6.md) / [CSV](cases/169_DT6.csv) / [plot](cases/169_DT6.png) |
| 8 | 169_DT0 | -0.007786622 | negative_delta | [case](cases/169_DT0.md) / [CSV](cases/169_DT0.csv) / [plot](cases/169_DT0.png) |
| 9 | 169_DT4 | 0.002524592 | nonnegative_comparison_case | [case](cases/169_DT4.md) / [CSV](cases/169_DT4.csv) / [plot](cases/169_DT4.png) |
| 10 | 65_DT4 | 0.032437664 | nonnegative_comparison_case | [case](cases/65_DT4.md) / [CSV](cases/65_DT4.csv) / [plot](cases/65_DT4.png) |
| 11 | 215_DT4 | 0.055874751 | nonnegative_comparison_case | [case](cases/215_DT4.md) / [CSV](cases/215_DT4.csv) / [plot](cases/215_DT4.png) |
| 12 | 65_DT0 | 0.149962460 | nonnegative_comparison_case | [case](cases/65_DT0.md) / [CSV](cases/65_DT0.csv) / [plot](cases/65_DT0.png) |

The plots show recorded features, not new spectrograms. Saved WAVs were unavailable in this checkout and the checked local pilot locations. New audio feature extraction and listening were not run. [215_DT0](215_DT0_evidence.md) also has existing Welch spectra and fixed-band/projection diagnostics. These are descriptive evidence; causal and perceptual mechanisms remain untested.

Reproduce with the command in run.json and a fresh output directory. All source inputs are hashed. Runtime is measured by a monotonic clock; the folder name is only an identifier.
