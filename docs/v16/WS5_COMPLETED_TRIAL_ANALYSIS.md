# Completed validation trials: importance and outer-fold procedure

Verified on 2026-11-09. All 150 original allocations are resolved: 148 complete, two original failures, 30 slots in each of five source folds. All five outer evaluations are complete. The fixed-union final candidate comparison remains active; no final selection, freeze or selected-test result is reported here.

The outer selection procedure improves pooled mel-SSIM and PQ, but **fails the pooled validation target guard for compression**. Three of five outer folds satisfy all validation feasibility constraints. This is an evaluation of five fold-specific choices, not one fixed B1 method or a test-set win.

## Source-held-out results

| Fold / seed | Sources / samples | Choice from inner CV | Delta mel-SSIM | Delta PQ | KL x1000 | Mean target worsening | Feasible |
|---|---:|---|---:|---:|---:|---:|---|
| 0 / 20261108 | 13 / 14 | B1-0; alpha 0.898635; time/frequency 3/3; clamp 20 | +0.290324 | -0.031833 | 0.684257 | 0.033474 | NO |
| 1 / 20261109 | 13 / 13 | B1-0; alpha 0.805433; time/frequency 3/3; clamp 30 | +0.284386 | +0.000214 | 0.352039 | 0.007348 | YES |
| 2 / 20261110 | 13 / 14 | route; alpha 0.772926; time/frequency 3/3; clamp 30 | +0.119150 | +0.024060 | 0.460047 | 0.000000 | YES |
| 3 / 20261111 | 13 / 15 | route; alpha 0.993334; time/frequency 9/9; clamp 10 | +0.078528 | -0.013175 | 0.812509 | 0.133432 | NO |
| 4 / 20261112 | 12 / 16 | B1-0; alpha 0.833638; time/frequency 3/5; clamp 30 | +0.272887 | +0.091003 | 0.553187 | 0.010871 | YES |

Pooled 72 samples from 64 sources: mel-SSIM 0.841656 versus S 0.633687 (delta +0.207969); PQ 7.822814 versus 7.806809 (delta +0.016005); KL x1000 0.578269 versus 0.608125.

Mean normalized target worsening is 0.015312 (limit 0.02), but compression is 0.084533 (limit 0.05; 28 samples, 27 sources). Folds 0 and 3 also violate their KL and mean target-guard limits. Small attribute groups remain reported even when below the per-attribute eligibility threshold.

| Across five folds | Unweighted mean | Sample variance | Sample SD |
|---|---:|---:|---:|
| ssim | 0.841996574 | 0.0117848663 | 0.108558124 |
| delta_ssim | 0.209055148 | 0.0103685552 | 0.101826103 |
| pq | 7.817249799 | 0.0101675378 | 0.100834210 |
| delta_pq | 0.014053657 | 0.0022649619 | 0.047591616 |
| kl | 0.000572408 | 3.29289424e-08 | 0.000181463 |

Pooled results weight samples; the table above weights the five folds equally. SD is descriptive fold variation, not a confidence interval. Seed and outer fold are confounded by the preregistered assignment; this does not isolate seed effects.

## Hyperparameter importance (TA2)

Both estimators computed successfully in all five studies. Each uses all completed trials, including infeasible trials, and the recorded inner-CV mel-SSIM objective. These importances do not measure importance for satisfying PQ/KL/target guards. Feasible completed-trial counts by fold are 18/28, 20/30, 20/30, 19/30 and 20/30. Raw importances and Optuna ExperimentalWarning categories remain in the evidence.

| Parameter | fANOVA mean +/- fold SD | PED-ANOVA mean +/- fold SD |
|---|---:|---:|
| alpha | 0.530664 +/- 0.228514 | 0.626947 +/- 0.216746 |
| transfer | 0.360969 +/- 0.166054 | 0.121811 +/- 0.166103 |
| time_width | 0.029371 +/- 0.035210 | 0.058147 +/- 0.027015 |
| frequency_width | 0.048289 +/- 0.067233 | 0.061081 +/- 0.035146 |
| clamp_factor | 0.030708 +/- 0.034838 | 0.132013 +/- 0.071650 |

Alpha has the largest mean importance in both estimators. The transfer choice has substantial fANOVA importance; PED-ANOVA gives a different ranking among the remaining knobs. Thirty allocations per fold and adaptive sampling limit ranking stability. No search range, trial, candidate or final rule is changed in response to this analysis.

![Validation hyperparameter importance](figures/validation_importance.png)

## Coverage and provenance

Selection uses only official-val: 72 examples from 64 source-disjoint sources, 12 EQ/Dynamics labels, 64 T4 examples plus eight MPS variants. These sources were used by earlier project pilots, so they are not untouched external validation. Seven degradation labels are absent. Only compression meets the pooled per-attribute support threshold; all 12 observed labels are shown below.

| Attribute | Samples / sources | Normalized worsening | Eligible for individual limit |
|---|---:|---:|---|
| clarity | 3 / 3 | 0.000000 | NO |
| boom | 3 / 3 | 0.000000 | NO |
| airy | 4 / 4 | 0.043485 | NO |
| bright | 4 / 4 | 0.050311 | NO |
| dark | 4 / 4 | 0.000013 | NO |
| mud | 4 / 4 | 0.004960 | NO |
| warm | 5 / 5 | 0.000000 | NO |
| vocal | 4 / 4 | 0.000000 | NO |
| mic | 3 / 3 | 0.000000 | NO |
| xband | 6 / 6 | 0.000438 | NO |
| comp | 28 / 27 | 0.084533 | YES |
| punch | 9 / 9 | 0.000000 | NO |

Absent: small, big, mix, real, volume, stereo, clip.

The analysis cloned the complete hash-verified journal and its final snapshot into a separate local directory. The original journal constructor audited its chain, runtime, Optuna states and results; the unchanged importance module then ran on that copy. It acquired no live study lock and made zero suggestions or metric calls. All outer summaries reproduced exactly from their existing predictions; the complete original journal and evidence hashes stayed unchanged.

The analysis environment matches the controller snapshot (Python 3.11.17, NumPy 2.1.3, Optuna 4.5.0). Audio metrics remain from the canonical scoring worker (NumPy 1.26.4); no audio was rescored. These supplemental files do not replace the official controller output required by the future freeze. When final comparison completes, compare its official importance to this snapshot before claiming the same study analysis.

Evidence: `outputs/v16_20261108T162135Z/completed-validation-analysis/` (intent, result, importance, outer-procedure) and `completed-validation-report/` under the same output root. Full fixed B1 test statistics, final validation selection and any frozen test remain separate unfinished work.
