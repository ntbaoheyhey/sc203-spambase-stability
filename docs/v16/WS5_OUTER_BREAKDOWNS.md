# Outer-validation breakdowns — post-result diagnostic

This report uses all 72 completed outer predictions from 64 official-val
sources. It reads no test scores and makes no new model calls, trial allocations,
routes, normalizers or selection decisions. The full pooled summary reproduces
the earlier completed-validation report exactly. This is an exploratory
diagnosis of a five-fold selection procedure, not a fixed-method test result.

All 19 degradation labels are listed, including the seven absent labels.
Each sample retains its original fitting-only denominator. Signed normalized
error change can be negative; the locked guard takes the positive part only
after averaging within an attribute. Small groups do not establish reliable
generalization. Point estimates below have no new inferential significance claim.

| Label | Samples/sources | Δmel-SSIM | ΔPQ | KL ×1000: choice / S | Signed normalized error change | Locked attribute guard | Individual guard eligible |
|---|---:|---:|---:|---|---:|---:|---|
| clarity | 3/3 | +0.132777 | -0.161887 | 0.427569 / 0.773300 | -1.128168 | 0.000000 | NO: sparse |
| boom | 3/3 | +0.229456 | -0.072671 | 1.399384 / 0.407700 | -0.013838 | 0.000000 | NO: sparse |
| airy | 4/4 | +0.140140 | +0.062991 | 0.131483 / 0.211518 | +0.043485 | 0.043485 | NO: sparse |
| bright | 4/4 | +0.144801 | +0.061057 | 0.304561 / 0.378138 | +0.050311 | 0.050311 | NO: sparse |
| dark | 4/4 | +0.061340 | +0.018509 | 0.308896 / 0.445570 | +0.000013 | 0.000013 | NO: sparse |
| mud | 4/4 | +0.226519 | -0.038772 | 0.587596 / 0.677454 | +0.004960 | 0.004960 | NO: sparse |
| warm | 5/5 | +0.207276 | +0.071372 | 0.588061 / 0.447475 | -0.088878 | 0.000000 | NO: sparse |
| vocal | 4/4 | +0.119805 | -0.011832 | 1.487436 / 1.492479 | -0.075141 | 0.000000 | NO: sparse |
| mic | 3/3 | +0.176821 | +0.152806 | 0.727619 / 0.687701 | -0.045645 | 0.000000 | NO: sparse |
| xband | 6/6 | +0.144257 | +0.042821 | 1.294384 / 1.185499 | +0.000438 | 0.000438 | NO: sparse |
| comp | 28/27 | +0.272762 | +0.070527 | 0.439852 / 0.578156 | +0.084533 | 0.084533 | YES |
| punch | 9/9 | +0.191972 | -0.256945 | 0.258274 / 0.406864 | -0.208260 | 0.000000 | NO: sparse |
| small | 0/0 | — | — | — | — | — | NO: absent |
| big | 0/0 | — | — | — | — | — | NO: absent |
| mix | 0/0 | — | — | — | — | — | NO: absent |
| real | 0/0 | — | — | — | — | — | NO: absent |
| volume | 0/0 | — | — | — | — | — | NO: absent |
| stereo | 0/0 | — | — | — | — | — | NO: absent |
| clip | 0/0 | — | — | — | — | — | NO: absent |

## Compression accounting across every outer fold

The five signed contributions add to the pooled compression change. A negative
contribution offsets positive change under the original definition; the guard
is not the mean of per-sample or per-fold positive parts. No fold is removed.
These groups contain different sources and fold-specific choices, so this is
accounting, not causal evidence about alpha, smoothing or routing.

| Fold | Samples/sources | Choice branches | Mean target error: choice / S | Fitting denominator | Signed mean | Contribution to pooled mean | Worse/better/equal samples |
|---|---:|---|---|---:|---:|---:|---|
| 0 | 5/5 | {'B1-0': 5} | 0.020245 / 0.022483 | 0.036495 | -0.061323 | -0.010950 | 2/3/0 |
| 1 | 5/5 | {'B1-0': 5} | 0.006997 / 0.010768 | 0.040866 | -0.092278 | -0.016478 | 0/5/0 |
| 2 | 7/7 | {'B1-0': 6, 'S': 1} | 0.025340 / 0.028022 | 0.040975 | -0.065458 | -0.016364 | 1/5/1 |
| 3 | 4/4 | {'B1-0': 3, 'S': 1} | 0.040588 / 0.009477 | 0.033309 | +0.934022 | +0.133432 | 3/0/1 |
| 4 | 7/6 | {'B1-0': 7} | 0.008384 / 0.009170 | 0.038493 | -0.020423 | -0.005106 | 3/4/0 |

The original pooled procedure still fails the compression guard, 0.084533 >
0.05, despite passing its mean guard and having positive fidelity/PQ deltas.
The final fixed-union validation comparison remains the only route to a final
configuration. This diagnostic neither overrides it nor authorizes a freeze.

Evidence: `outputs/v16_20261108T162135Z/outer-validation-diagnostic/` and
`WS5_COMPLETED_TRIAL_ANALYSIS.md`. All source hashes were checked before and
after calculation; the original controllers and journal were untouched.
