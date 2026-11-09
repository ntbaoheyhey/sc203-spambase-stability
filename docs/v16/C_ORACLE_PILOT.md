# C-oracle: partial inversion of known EQ on official validation

All 21 predeclared stable-EQ examples were scored. This is a diagnostic using true degradation parameters, not a deployable method, a selected B1 variant or an official-test result. The other 43 original validation examples remain excluded for the previously recorded operator/metadata limitations.

The inverse uses the unchanged upstream SOS coefficients in reverse order, zero initial state, and the observed input only. No gain, lag, DC or coefficient is fitted to clean audio. Audio is evaluated on the fixed 1,320,960-frame prefix at 44.1 kHz; the exact float oracle and its clamped PCM16 export are retained. X is copy-input, S is SonicMaster, O is the partial oracle.

The generator can remove DC and apply an unrecorded random peak-normalization factor. That normalization branch was triggered for 12 of these 21 examples; its scale is not inverted. Quantization and possible clipping remain. The earlier 42/42 synthetic inverse-identity controls test the operator implementation; the tables below are actual dataset measurements.

Each group reports all eligible sources. Paired O−S intervals are 95% pointwise exploratory source-bootstrap intervals (10,000 resamples, seed 20261109), with no CI for singleton groups. They are not multiplicity-adjusted tests of the seven locked B1 criteria. Higher mel-SSIM/PQ and lower KL/MR-STFT/LSD are better.

| Group | Sources | mel-SSIM X / S / O | O−S [95% CI] | PQ X / S / O | O−S [95% CI] |
|---|---:|---|---|---|---|
| All eligible EQ | 21 | 0.94848 / 0.64174 / 0.99989 | +0.35815 [+0.33620, +0.38013] | 7.89461 / 7.91674 / 7.99537 | +0.07863 [+0.02290, +0.13531] |
| airy | 1 | 0.96655 / 0.71489 / 1.00000 | +0.28511; CI not estimated (one source) | 8.45767 / 8.39810 / 8.45964 | +0.06154; CI not estimated (one source) |
| boom | 3 | 0.98618 / 0.59949 / 1.00000 | +0.40051 [+0.34947, +0.45711] | 7.59875 / 7.71692 / 7.80856 | +0.09164 [-0.05884, +0.32084] |
| bright | 4 | 0.95711 / 0.66512 / 0.99995 | +0.33483 [+0.28071, +0.39134] | 8.11124 / 8.10835 / 8.12150 | +0.01315 [-0.13926, +0.17402] |
| dark | 3 | 0.96005 / 0.64109 / 1.00000 | +0.35891 [+0.32492, +0.37622] | 7.91063 / 7.82253 / 7.89055 | +0.06802 [+0.05438, +0.09259] |
| warm | 4 | 0.94173 / 0.67071 / 0.99997 | +0.32926 [+0.29746, +0.36106] | 7.90629 / 7.84727 / 8.05825 | +0.21098 [+0.13688, +0.28508] |
| xband | 6 | 0.91957 / 0.61610 / 0.99965 | +0.38355 [+0.34369, +0.42064] | 7.78850 / 7.90209 / 7.93780 | +0.03571 [-0.04910, +0.13151] |
| Missing normalization: no | 9 | 0.94589 / 0.64243 / 0.99976 | +0.35732 [+0.33269, +0.38082] | 8.01126 / 7.95910 / 8.04149 | +0.08239 [-0.01257, +0.18136] |
| Missing normalization: yes | 12 | 0.95041 / 0.64122 / 0.99998 | +0.35876 [+0.32504, +0.39371] | 7.80713 / 7.88497 / 7.96078 | +0.07581 [+0.01002, +0.14432] |

Level-sensitive and spectral error checks (KL is unscaled):

| Group | Metric | X | S | O | O−S [95% CI] |
|---|---|---:|---:|---:|---|
| All eligible EQ | kl | 0.00306 | 0.00064 | 0.00002 | -0.00062 [-0.00085, -0.00044] |
| All eligible EQ | mr_stft | 0.46748 | 0.82608 | 0.31503 | -0.51105 [-0.60596, -0.40846] |
| All eligible EQ | lsd | 5.97566 | 13.87337 | 5.79946 | -8.07391 [-9.20593, -6.97049] |
| airy | kl | 0.00039 | 0.00020 | 0.00000 | -0.00020; CI not estimated (one source) |
| airy | mr_stft | 0.34137 | 0.80483 | 0.31363 | -0.49120; CI not estimated (one source) |
| airy | lsd | 6.33919 | 15.62199 | 7.24096 | -8.38102; CI not estimated (one source) |
| boom | kl | 0.00176 | 0.00041 | -0.00000 | -0.00041 [-0.00050, -0.00024] |
| boom | mr_stft | 0.45343 | 0.84784 | 0.32523 | -0.52261 [-0.66427, -0.33051] |
| boom | lsd | 4.66844 | 13.26554 | 4.88573 | -8.37982 [-10.49491, -6.33892] |
| bright | kl | 0.00091 | 0.00038 | 0.00000 | -0.00038 [-0.00043, -0.00032] |
| bright | mr_stft | 0.35835 | 0.70407 | 0.24606 | -0.45801 [-0.50148, -0.40305] |
| bright | lsd | 6.44239 | 12.92676 | 6.36677 | -6.55999 [-7.82815, -5.87196] |
| dark | kl | 0.00114 | 0.00048 | -0.00000 | -0.00048 [-0.00070, -0.00033] |
| dark | mr_stft | 0.42436 | 0.76955 | 0.39675 | -0.37280 [-0.65881, +0.01664] |
| dark | lsd | 6.24004 | 13.38929 | 6.49431 | -6.89498 [-9.24413, -5.69986] |
| warm | kl | 0.00641 | 0.00049 | 0.00000 | -0.00049 [-0.00072, -0.00027] |
| warm | mr_stft | 0.47395 | 0.91062 | 0.19929 | -0.71133 [-0.87830, -0.48577] |
| warm | lsd | 4.50923 | 14.54377 | 4.75296 | -9.79081 [-12.17353, -7.30595] |
| xband | kl | 0.00431 | 0.00119 | 0.00007 | -0.00111 [-0.00165, -0.00066] |
| xband | mr_stft | 0.58551 | 0.87198 | 0.39244 | -0.47954 [-0.67052, -0.24567] |
| xband | lsd | 7.10297 | 14.31204 | 5.98811 | -8.32393 [-11.03792, -5.57316] |
| Missing normalization: no | kl | 0.00244 | 0.00076 | 0.00005 | -0.00071 [-0.00116, -0.00042] |
| Missing normalization: no | mr_stft | 0.36999 | 0.82507 | 0.15934 | -0.66573 [-0.76520, -0.57114] |
| Missing normalization: no | lsd | 5.09056 | 13.55779 | 4.95377 | -8.60402 [-10.44583, -6.87408] |
| Missing normalization: yes | kl | 0.00352 | 0.00056 | 0.00000 | -0.00056 [-0.00076, -0.00037] |
| Missing normalization: yes | mr_stft | 0.54059 | 0.82683 | 0.43179 | -0.39504 [-0.50990, -0.26819] |
| Missing normalization: yes | lsd | 6.63949 | 14.11006 | 6.43373 | -7.67633 [-9.11150, -6.30387] |

Target-attribute errors retain the canonical evaluator units. Different attribute units are not pooled. Smaller is better; these are raw errors, not the normalized B1 target guard.

| Attribute | Sources | X | S | O | O−S [95% CI] |
|---|---:|---:|---:|---:|---|
| airy | 1 | 0.00470741 | 0.00400111 | 2.50853e-08 | -0.00400; CI not estimated (one source) |
| boom | 3 | 0.253252 | 0.0631751 | 5.44938e-08 | -0.06318 [-0.11011, -0.02490] |
| bright | 4 | 0.00966873 | 0.00540106 | 5.06858e-08 | -0.00540 [-0.00921, -0.00159] |
| dark | 3 | 0.0669045 | 0.00601144 | 2.19426e-08 | -0.00601 [-0.01013, -0.00026] |
| warm | 4 | 0.499427 | 0.097028 | 0.000870323 | -0.09616 [-0.16536, -0.02695] |
| xband | 6 | 0.145585 | 0.0176502 | 6.59525e-05 | -0.01758 [-0.03047, -0.00771] |

Pre-clamp oracle diagnostics (the scored export is always clamped PCM16):

| Group | Maximum peak | Mean out-of-range fraction | Sources with out-of-range samples |
|---|---:|---:|---:|
| All eligible EQ | 1.015910 | 0.00000092 | 2 |
| airy | 0.885338 | 0.00000000 | 0 |
| boom | 0.974665 | 0.00000000 | 0 |
| bright | 0.916767 | 0.00000000 | 0 |
| dark | 0.871022 | 0.00000000 | 0 |
| warm | 1.015910 | 0.00000483 | 2 |
| xband | 0.944623 | 0.00000000 | 0 |
| Missing normalization: no | 1.015910 | 0.00000214 | 2 |
| Missing normalization: yes | 0.963324 | 0.00000000 | 0 |

Interpretation must remain restricted to known reversible EQ on these 21 validation sources. A positive result establishes headroom when the true filter is supplied; it does not demonstrate blind parameter estimation or recovery of volume, compression, stereo collapse, reverb, clipping, or multi-effect chains. Per-label groups are small. The missing-normalization flags describe the forward generator and never select parameters or omit a score.

The same canonical CPU scalar/PQ runtime is used for X, S and O. Exact cached X/S scalar/PQ receipts are reused after identity checks; MR-STFT/LSD are measured on the same PCM support. The independent baseline entry-point repeat passed. The original external audit discrepancies (139 KL and 4 PQ mismatches) and 387 test lag flags remain disclosed under the approved protocol amendment; the audio timing and success criteria are unchanged.

Execution calls: {"controls": 1, "new_scalar_pq": 29, "reused_scalar_pq": 34, "supplementary": 63}. No CLAP/FAD, training, new GPU hours, B1 trial or official-test score was introduced. The first dispatch failed before any metric because it used the controller environment without PyTorch; that failure is preserved. The separate diagnosed repair uses the existing pinned model environment.

Follow-up diagnostic: [why near-one mel-SSIM does not establish waveform recovery](C_ORACLE_FIDELITY_DIAGNOSTIC.md). On the same 21 sources, the 12 flagged for missing normalization have mean direct SNR 13.300 dB and mean level error -3.677 dB. Upstream mel normalization makes this compatible with near-one mel-SSIM. This post-result analysis changes no audio, metric or success criterion and fits no gain or delay.

Evidence: `docs/v16/C_PARTIAL_ORACLE_PROTOCOL.md`; `outputs/v16_20261108T162135Z/c-partial-oracle-plan/`; `outputs/v16_20261108T162135Z/c-partial-oracle-runtime-repair/`; `outputs/v16_20261108T162135Z/c-partial-oracle-analysis/summary.json`. The earlier operator-only report is preserved in the analysis directory.
