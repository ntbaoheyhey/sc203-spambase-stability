# Prospective B1 statistical implementation

This records analysis details before any B1 metric. It does not open the alignment/parity gates, change the formulas or the seven success criteria, authorize selection on test, or replace the committed preregistration.

## Paired scalar estimates

Join branches by unique sample ID and verify identical source IDs before computing a difference. A missing branch is incomplete evaluation, not permission to discard that sample. Preserve the sample-weighted mean used in the upstream tables. Within each registered group, draw its contributing sources with replacement, retaining every sample/variant of each selected source. Use 1,000 draws and seed 20261108. Calculate each replicate as total sampled difference divided by total sampled sample count; do not average source means when sources contribute different numbers of variants. Report the percentile 95% interval, sample and source counts, means, signed B-minus-comparator difference, and the direction of improvement.

For significance and Holm adjustment, use a cluster-robust paired t approximation, reported separately from the bootstrap CI. For source i with difference sum D_i and sample count n_i, delta = sum(D_i)/sum(n_i), residual e_i = D_i - n_i delta, and

    SE = sqrt(m/(m-1) sum_i e_i^2) / sum_i n_i,
    t = improvement_direction * delta / SE, df = m-1.

Report the one-sided survival probability under Student t. This is an approximation that relies on independent sources and adequate source count; it is not an exact randomization test. Small groups are explicitly labelled. The bootstrap interval and t test need not agree. A zero estimated SE is reported as degenerate, without manufacturing a finite significance result; the multiplicity calculation reserves that comparison with p=1. A single-source group has no inferential p-value or CI.

The 1,000 bootstrap draws are used for interval estimation, not for assigning a zero tail p-value. With a large registered family, an empirical zero from 1,000 draws would not establish an arbitrarily small significance level. The t approximation makes this choice and its assumptions explicit before outcomes are available.

## Multiplicity and outcome reporting

Apply Holm once to the complete pre-registered family of B1-0/B1-C versus S, X, blend0.5 and residual1, for all registered metrics and groups where the contrast is defined. Reserve non-estimable registered comparisons at p=1, rather than shrinking the family after seeing results. Do not create a separate favorable family for each plot or degradation. FAD is a distribution-level metric and needs its own source-resampling contrast estimator; the scalar t function must never be applied to per-file pseudo-FAD values. Aggregate and target-guard hypotheses must be explicitly enumerated before scoring and combined with the family if they are reported as preregistered tests.

Report raw and adjusted p-values, unadjusted 95% bootstrap intervals, and whether each supports improvement. The seven locked criteria remain copied unchanged in the preregistration. Their pass/fail assessment must be accompanied by multiplicity results and must not describe an unadjusted interval as a simultaneous confidence interval. All, Single, Double, Triple and all 19 degradation labels are retained; any additional timing-flag strata, if the pending amendment is approved, are labelled diagnostic and cannot select the method.

Tests of this implementation use synthetic clustered examples only. They check source duplication, unequal group counts, sample-ID joins, sign conventions, missing/degenerate groups and a known Holm calculation. Passing them validates code behavior, not a B1 result.
