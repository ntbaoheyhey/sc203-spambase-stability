# v18 compression guard diagnosis — validation only

Verdict: **NO MEASUREMENT BUG FOUND; REAL EFFECT UNDER THE LOCKED METRIC**.
The outer-CV compression guard remains 0.084532643, above 0.05.
No scientific metric, threshold, score, route, normalizer or selection procedure was changed.
Under v18 section 3c, any C* selected by this procedure is **exploratory**.
This is a software/measurement audit and descriptive mechanism analysis, not proof
that this amplitude-sensitive proxy captures every perceptual property of compression.

## 3a — measurement and identity

The unchanged upstream function `dynamic_range_std` frames mono audio into 2048
samples with hop 1024, computes linear-amplitude RMS per frame, then its population
standard deviation. `evaluate_sample` reports `abs_error_after = abs(d(C)-d(Y))`.
The canonical `upstream_runtime.attributes` calls that exact upstream function and
selects its absolute error, with **no comp scaling**. Only clip is multiplied by
1000; this is unrelated to comp. Clean C is the reference, not X or S. Larger
absolute error is worse; the guard compares candidate error minus S error.

The independent controls use an explicitly specified hard-knee synthetic compressor,
identity, and gains 0.5 and 2. Independent frame arithmetic, upstream evaluator and
wrapper agree within 1e-12 in every control. These checks require no observed guard
to pass. PCM file/in-memory exports are byte-identical, including out-of-range
samples; asymmetric stereo controls retain channel order. A synthetic test verifies
the fitting-only normalizer and positive-part-after-mean ordering.

| Synthetic case | Independent answer | Upstream | Wrapper |
|---|---:|---:|---:|
| identity | 0.000000000000 | 0.000000000000 | 0.000000000000 |
| compressor | 0.034784929872 | 0.034784929872 | 0.034784929872 |
| gain_half | 0.031316297040 | 0.031316297040 | 0.031316297040 |
| gain_double | 0.062632594079 | 0.062632594079 | 0.062632594079 |

The preregistration defines mean absolute-error deterioration divided by input X
error, with positive part after attribute averaging. The prospective selection
protocol further requires fitting-only denominators. Crossfit uses each held-out
sample's own training-fold mean X error: `max(0, mean((eY-eS)/D_train))`.
This is dimensionless, sample-weighted, without a percentage or x1000 multiplier.
The same-cohort diagnostic ratio need not equal this crossfit guard. Denominator
floor stays 1e-6; mean limit 0.02; supported-attribute limit 0.05. No relative error
with respect to clean C, per-sample positive-part or held-out normalization was substituted.

All 28 compression samples (27 sources) are official validation. Their four input
files were checked against pinned SHA256 hashes, sample/variant-specific paths,
44100 Hz, stereo L/R, PCM16 and original lengths. Every diagnostic uses the first
1,320,960 frames, without resampling, alignment or channel reordering. X/C original
files contain 1,323,000 frames; V/S contain 1,320,960. The complete final-union audit
checks 8288 unique persisted compression-sample
metric receipts across all 147 available configurations, their clean references,
input/PCM/render identities, runtime and bundle scores. Three unavailable configurations
are explicitly retained without imputation or repetition. The reconstructed outer
output PCM and NPY hashes match all 26 applicable stored receipts;
the other two predictions use S directly. Independent X/S/outer feature arithmetic
matches their cached compression errors within 1e-12 for all 28 samples.

The metric **is level-sensitive by its upstream definition**: d(gY)=|g|d(Y).
Level changes are therefore part of its measured error; gain-normalizing outputs
would change the registered metric and is not a justified fix. Mean RMS across
these 28 samples is C=0.176394, S=0.196717, and outer
choice=0.169674. B1 and S use the same clip-to-[-1,1] followed by
libsndfile PCM16 export; the fact that some B1 floats exceed that range is an
algorithmic outcome, not unequal export. No level matching was added.

## 3b — descriptive mechanism, no new selection

All evaluated configurations' per-sample comp errors and associations with alpha,
time/frequency width, clamp and transfer are in `comp-audit-v2/ledger.json`.
Fixed B1-0/B1-C below mean alpha=1, widths=1, clamp=30; these validation-only
diagnostic reconstructions are outside the sampled search and never feed selection.
Only independent features were computed; no official scorer, PQ model, score-cache
write or new trial was invoked. Outer selected audio is reconstructed only after
matching its retained identities. Real-data feature arithmetic is not used to
replace any cached scientific score.

| Branch | Mean comp error | Mean RMS | Mean crest dB | Mean envelope correlation with C |
|---|---:|---:|---:|---:|
| X | 0.037924592 | 0.064206 | 24.4820 | 0.347190 |
| V | 0.037645085 | 0.067457 | 23.5870 | 0.356236 |
| S | 0.016589470 | 0.196717 | 14.1859 | 0.840851 |
| B1-0 | 0.016143189 | 0.193357 | 14.8401 | 0.826131 |
| B1-C | 0.015307716 | 0.184283 | 15.0809 | 0.838310 |
| outer | 0.019093881 | 0.169674 | 15.5382 | 0.828020 |

All 28 samples are retained:

| Sample | X | V | S | Fixed B1-0 | Fixed B1-C | Outer choice |
|---|---:|---:|---:|---:|---:|---:|
| 1936136_deg1 | 0.0000226 | 0.0024599 | 0.0090918 | 0.0071630 | 0.0063699 | 0.0060277 |
| 632410_deg4 | 0.0694182 | 0.0683720 | 0.0023427 | 0.0075575 | 0.0033633 | 0.0038313 |
| 1606051_deg4 | 0.0307767 | 0.0305513 | 0.0060005 | 0.0124496 | 0.0044563 | 0.0036220 |
| 1155340_deg2 | 0.0401783 | 0.0394719 | 0.0138375 | 0.0086682 | 0.0087258 | 0.0094302 |
| 1528570_deg1 | 0.0075969 | 0.0068738 | 0.0154978 | 0.0157318 | 0.0131256 | 0.0123693 |
| 1689841_deg2 | 0.0286864 | 0.0279945 | 0.0675842 | 0.0523512 | 0.0531719 | 0.0526178 |
| 1070672_deg2 | 0.0602380 | 0.0596156 | 0.0150441 | 0.0041555 | 0.0053408 | 0.0084567 |
| 1640100_deg4 | 0.0559922 | 0.0552938 | 0.0038904 | 0.0082952 | 0.0091422 | 0.0095544 |
| 1689626_deg2 | 0.0229670 | 0.0241361 | 0.0048698 | 0.0042291 | 0.0041516 | 0.0040336 |
| 1559122_deg3 | 0.0936073 | 0.0930194 | 0.0273975 | 0.0342619 | 0.0351629 | 0.0351283 |
| 1361099_deg1 | 0.0742128 | 0.0735795 | 0.0008870 | 0.0081467 | 0.0091807 | 0.0082452 |
| 1507582_deg3 | 0.0359524 | 0.0353300 | 0.0041303 | 0.0056491 | 0.0063419 | 0.0065106 |
| 2067814_deg3 | 0.0005473 | 0.0018635 | 0.0431173 | 0.0434532 | 0.0411926 | 0.0401282 |
| 1879522_deg3 | 0.0227480 | 0.0251768 | 0.0001600 | 0.0004945 | 0.0006165 | 0.0011502 |
| 1745750_deg4 | 0.1236648 | 0.1230968 | 0.0235239 | 0.0291063 | 0.0315555 | 0.0829439 |
| 1558414_deg2 | 0.0480173 | 0.0479832 | 0.0107959 | 0.0059037 | 0.0041618 | 0.0045242 |
| 1282930_deg4 | 0.0352176 | 0.0342343 | 0.0098798 | 0.0043413 | 0.0042724 | 0.0051508 |
| 1806770_deg3 | 0.0600753 | 0.0607388 | 0.0104704 | 0.0192120 | 0.0171530 | 0.0472141 |
| 131448_deg1 | 0.0221621 | 0.0209387 | 0.0105912 | 0.0059607 | 0.0058970 | 0.0061014 |
| 1329630_deg4 | 0.0270983 | 0.0241087 | 0.0695829 | 0.0640381 | 0.0624941 | 0.0642440 |
| 1857331_deg3 | 0.0600353 | 0.0592741 | 0.0009787 | 0.0010512 | 0.0043977 | 0.0292617 |
| 1843852_deg1 | 0.0539772 | 0.0532078 | 0.0410913 | 0.0371452 | 0.0359197 | 0.0356874 |
| 1717201_deg3 | 0.0072019 | 0.0068572 | 0.0202379 | 0.0179741 | 0.0180583 | 0.0175891 |
| 1222343_deg1 | 0.0040234 | 0.0042807 | 0.0031178 | 0.0028872 | 0.0026793 | 0.0025601 |
| 1446052_deg6 | 0.0006261 | 0.0001441 | 0.0183172 | 0.0171731 | 0.0162347 | 0.0183172 |
| 1440745_deg6 | 0.0186890 | 0.0185660 | 0.0029337 | 0.0042284 | 0.0025748 | 0.0029337 |
| 1247660_deg6 | 0.0525345 | 0.0516896 | 0.0074175 | 0.0030600 | 0.0014040 | 0.0007794 |
| 1879522_deg6 | 0.0056218 | 0.0052041 | 0.0217158 | 0.0273212 | 0.0214721 | 0.0162161 |

Parameter associations (Spearman with signed crossfit comp deterioration; no causal or significance claim):

| Transfer subset | n | alpha | time width | frequency width | clamp |
|---|---:|---:|---:|---:|---:|
| ALL | 147 | +0.33672 | +0.13638 | +0.32649 | -0.79050 |
| B1-0 | 69 | +0.27680 | +0.26223 | +0.25665 | -0.83621 |
| B1-C | 23 | +0.50593 | +0.16515 | +0.05203 | -0.57934 |
| route | 55 | +0.48203 | +0.10684 | +0.59882 | -0.74899 |

These associations use the fixed sampled union, including infeasible evaluations.
Parameter values, routes and fold choices are confounded; they do not establish
the effect of changing one knob. No configuration was added or retuned for this audit.

The three worst cases are ranked by signed normalized outer error deterioration;
the three median cases are ascending ranks 13–15 of 28 (deterministic sample-ID
tie-break). This descriptive choice was fixed in the audit script before rendering.
Both channels' numeric envelopes/gain records are retained; gain figures show L.

![RMS envelopes](figures/v18/comp_envelopes.png)

![Transfer gain](figures/v18/comp_gain.png)

| Case | Stratum | Outer crest dB | Outer envelope corr C | Raw gain / target corr L | Clamped / target corr L | Smoothed / target corr L | High-clamped bins L |
|---|---|---:|---:|---:|---:|---:|---:|
| 1606051_deg4 | median | 14.8076 | 0.813981 | 0.868071 | 0.867821 | 0.868530 | 5.4429% |
| 2067814_deg3 | median | 12.8456 | 0.796393 | 0.753626 | 0.753613 | 0.752525 | 3.0983% |
| 1745750_deg4 | worst | 20.4844 | 0.841321 | 0.974138 | 0.903639 | 0.913567 | 23.5277% |
| 1806770_deg3 | worst | 21.4926 | 0.690398 | 0.849397 | 0.368796 | 0.414267 | 86.3350% |
| 1857331_deg3 | worst | 14.4747 | 0.818537 | 0.703941 | 0.332459 | 0.426559 | 67.3853% |
| 1717201_deg3 | median | 12.8126 | 0.813722 | 0.837062 | 0.837057 | 0.833222 | 0.8745% |

The S/V magnitude ratio carries time-varying gain correction: its energy-weighted
gain follows the clean/input gain in the inspected cases. The three worst cases
share the already-selected high-alpha route, widths 9x9 and clamp 10. Clamping
removes large required gains; smoothing further reduces gain variation. For the
median cases, the original larger clamp leaves most correction intact. Thus the
retained evidence supports attenuation of dynamics correction as a mechanism,
without claiming an isolated causal effect of smoothing versus clamp or a universal
failure of fixed B1. Level changes and waveform blending also contribute; the
amplitude-sensitive metric intentionally counts them. PCM clipping can contribute
but is applied identically, so it is not a measurement-code repair.

## 3c — locked outcome

Keep every original score and the failed outer compression guard. No guard
recomputation, outer refit or selection rerun is justified. C*, if selected, is
exploratory; any later test pass must remain an exploratory pass. Test scores
have not been accessed for this audit. No GPU work was performed.

Evidence: `outputs/v16_20261108T162135Z/v18/comp-audit-v2/` (controls, mechanism,
ledger and execution receipts); unchanged `upstream_runtime.py`, upstream
`evaluate_control_multiple_degs_mass.py`, `target_guard.py`, `b1_selection_cv.py`,
`PREREG_v16_B1.md`, and `WS5_PROSPECTIVE_SELECTION.md`. The diagnostic NPY-hash
check failure and single corrected rerun are disclosed in OPERATIONAL_DEVIATIONS;
they did not alter the scientific measurement.
