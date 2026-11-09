# Validation of the parameter-selection procedure

**Scope.** These results evaluate five fold-specific choices on held-out
official-validation sources. They do not establish the performance of one
final B1 configuration on official test. The final fixed-union comparison,
configuration freeze and selected-test experiment remain unfinished.

We used 72 examples from 64 distinct official-validation sources, with 64 T4
examples and eight additional MPS variants. The set covers 12 EQ/Dynamics
labels; seven registered degradation labels are absent. The sources had been
used in earlier project pilots and therefore are not untouched external
validation. All variants of a source remained in the same outer fold.

The five outer folds each received 30 Optuna allocations, for 150 in total.
The two original failed allocations remained failures and counted toward this
limit; 148 completed. Inner source folds selected each outer fold's candidate,
with routes and normalization fitted only on fitting sources. Five seeds were
assigned to five outer folds, so variation across folds does not isolate seed
effects. The complete outer predictions cover every validation sample once.

| Metric | Pooled outer choices | SonicMaster | Difference |
|---|---:|---:|---:|
| mel-SSIM | 0.841656 | 0.633687 | +0.207969 |
| Audiobox PQ | 7.822814 | 7.806809 | +0.016005 |
| KL ×1000 | 0.578269 | 0.608125 | −0.029856 |

Pooled means weight samples. Across the five folds, the unweighted mean
mel-SSIM difference was 0.209055 with sample SD 0.101826; the corresponding
PQ difference was 0.014054 with SD 0.047592. These SDs describe fold variation,
not confidence intervals. The pooled differences have no confidence interval
claimed here; overlapping fitting sets and adaptive selection limit a simple
independent-sample interpretation.

Despite the fidelity improvement, the procedure failed its pooled target
preservation guard. Mean normalized worsening across observed attributes was
0.015312, below 0.02, but compression worsening was 0.084533, above the
individual-attribute limit 0.05. Compression had 28 examples from 27 sources
and was the only attribute with sufficient support for the individual guard.
Three of five outer folds were feasible; folds 0 and 3 violated their KL and
mean-guard limits. Thus the fidelity/PQ gains do not constitute an overall
validation success under the locked criteria.

An exploratory accounting of the completed predictions localizes positive
signed compression change to fold 3. Its four compression examples contributed
+0.133432 to the pooled signed mean, offset by negative contributions from
the other folds. This does not identify a causal parameter effect because the
folds differ in sources, selected configurations and fitting denominators.
No fold or sample was excluded. The original guard takes the positive part
after the signed within-attribute mean; it does not average per-sample positive
parts. All 19 label groups are reported, including absent groups. Counts
overlap: five samples carry two labels, giving 77 memberships for 72 samples.
The small clarity and punch groups also have mean PQ losses larger than 0.10
(three and nine sources, respectively), illustrating limitations of an All mean.

Both fANOVA and PED-ANOVA were computed for each completed-trial study using
the recorded inner-CV mel-SSIM objective, including infeasible completed trials.
Alpha had the largest mean importance in both estimators: 0.530664 and 0.626947.
Transfer choice had mean fANOVA importance 0.360969 and PED-ANOVA importance
0.121811. These values concern objective variation, not the probability of
satisfying quality or target-preservation constraints. Thirty allocations per
fold and adaptive sampling limit ranking stability; the findings did not change
the search space, routing policy, trial limit or final-selection rule.

The validation evidence supports further evaluation of fidelity recovery while
showing that restoration preservation remains unresolved. It neither authorizes
a method-win claim nor substitutes for a committed validation selection followed
by its single test pass. The incomplete fixed B1 test comparison is reported
separately and supplies no parameter choice to this analysis.

Evidence: `docs/v16/WS5_COMPLETED_TRIAL_ANALYSIS.md`,
`docs/v16/WS5_OUTER_BREAKDOWNS.md`, and
`outputs/v16_20261108T162135Z/completed-validation-analysis/` plus
`outer-validation-diagnostic/` under the same output root. The latter retains
the failed initial disjoint-label review assumption and corrected source review;
no numerical result changed in that correction.
