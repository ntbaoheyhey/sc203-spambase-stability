# Seven-criterion report logic — synthetic checks only

The seven locked success criteria are now represented individually as PASS, FAIL or NOT_EVALUABLE. Missing CIs or unresolved guard denominators do not become zero or a favorable result. Every fixed method and registered group appears, and an empty group is marked NO_REGISTERED_SAMPLES. This module currently rejects official scope and cannot declare a scientific win or select a branch.

The implementation uses the existing thresholds unchanged: mel-SSIM CI lower bound strictly above zero; PQ delta at least −0.10; KL at most 1.05 times S; mean target worsening at most 0.02 and eligible per-attribute worsening at most 0.05. The same fidelity metric must show an improvement CI against both X and blend0.5 for criterion4. A positive SSIM point estimate alone is insufficient. MR-STFT and LSD improvements have negative upper CI bounds.

Criterion7 is reported as point dominance over residual λ=1: SSIM cannot decrease, target guard cannot increase, and at least one must improve strictly. Both available intervals are also displayed. The prompt does not specify a new inferential threshold for this criterion; this interpretation does not add one or hide uncertainty. A tie on both quantities fails. Better SSIM with a worse guard also fails.

The full 4,600-slot Holm family remains in the report. Criteria1/4 retain the locked percentile-CI rule; those intervals are explicitly unadjusted and must not be called simultaneous or Holm-adjusted. Each corresponding Holm result remains alongside its CI. Criterion5 requires the complete registered schema, including absent breakdowns, before the rule report is generated.

The literal partial-win diagnostic shows which registered types meet criteria1–4, with criteria6/7 still visible. It does not authorize routing from test results. The “every type” stop rule is NOT_EVALUABLE when any of the nineteen types is missing. No type is silently removed to trigger a direction change. No automatic training or direction selection is performed.

Twenty-five boundary and coverage checks passed on fabricated analysis records. They cover exact and next-representable values around PQ/KL/guard limits, zero and absent CIs, requiring both controls, residual/guard trade-offs, incomplete or duplicate tables, absent types, and refusal of an official verdict. These are tests of the decision code, not additional validation or test results for B1.

Evidence: `scripts/v16/b1_decision_rules.py`, `scripts/v16/test_b1_decision_rules.py`, and `outputs/v16_20261108T162135Z/b1-decision-rule-controls/`. The original preregistration and technical FAILs are unchanged.
