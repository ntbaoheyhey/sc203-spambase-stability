# Validation coverage extension before any WS5 trial

The original 64 official-val samples have no fitting-only normalizer for at
least one held-out target label in every inner study. This would make all 150
trial slots structurally infeasible before a candidate is measured. The missing
normalizer rule and all guard thresholds remain unchanged.

Use 72 samples from the **same 64 official-val sources**, retaining every old
sample and every original outer/inner source-fold assignment. Eight additional
variants were selected using only pinned dataset metadata, before any WS5
candidate score. They cover existing labels only; no test source or result enters
this choice. The original prompt permits additional variants of these sources.

The reproducible greedy rule covers the fixed 12-label universe in all 25 fitting
partitions (20 inner, five outer). Each step maximizes the reduction in absent
fitting-label cells, with SHA256(`v16-val-coverage-extension` + sample ID) breaking
ties. It stops at zero missing cells; it does not claim global minimum size.
The resulting additions are three single and five double degradations. The
original 64 singles stay in place. All variants of a source stay together.

| Additional sample | Labels |
|---|---|
| 1446052_deg6 | comp, clarity |
| 1282930_deg3 | airy |
| 1811458_deg5 | punch, clarity |
| 2207238_deg4 | dark |
| 1440745_deg6 | comp, airy |
| 1247660_deg6 | warm, comp |
| 1322093_deg2 | airy |
| 1879522_deg6 | comp, vocal |

The first restricted searches could not close coverage using single degradations
alone. Their FAIL receipts are retained. The successful metadata plan is
`outputs/v16_20261108T162135Z/val-coverage-extension-plan-v4/plan.json`.
Metadata presence does not prove a numeric denominator exceeds 1e-6; that is
still checked on the fitting partition after baseline scoring.

Generate V and S for the eight additions on Mac MPS, with float32, VAE mode,
Euler 10 steps, guidance 1, seed 0 and the same pinned checkpoint. Keep the
existing 64 T4 outputs intact. The approved WS4 T4 allocation retains its full
1.0-hour reservation; this supplement spends zero additional T4 hours. This is
a budget-driven local continuation, not a new Kaggle H9 event. The previously
authorized process-local MPS positional-embedding implementation and its 8/8
control are reused. Record package and device differences explicitly: mixed
T4/MPS validation is not a device-equivalent cache, and the existing WS1 device
comparison cannot isolate every effect of this mixture.

The selection objective remains sample-weighted; report 72 samples/64 sources,
device counts and single/double coverage. The existing route rule sends mixed
or unsupported prompts to S. No threshold, sampling seed, trial count, search
space, test comparison or success criterion changes. Use the same five folds,
30 trials per seed, 150 total allocations, fitting-only normalization, fANOVA
and PED-ANOVA. Final selection and route fitting now use these 72 samples.
Freeze the selected configuration before its single test evaluation.

The original test campaign and its bound metadata/source files are unchanged.
This supplement supersedes only the original prospective selection document's
one-sample-per-source description. No real trial or frozen selection exists at
the time of this extension.
