# Fixed B1 test report — second-failure stop

The fixed scoring campaign has 1,400/1,400 stored sample receipts, but **no confirmatory fixed-B1 verdict is available**. S2 failed twice; the one permitted v18 rerun is exhausted. This is an execution failure, not evidence that B1 fails the seven scientific criteria.

The original attempt 0000 rejected three content-addressed VAE cache aliases because their paths differed. After the committed check repair and seven passing generated-content controls, attempt 0001 refused the changed checker hash in the immutable analysis binding. The wrapper records exit code 3 and `Immutable controller document differs`. The refusal happened before collection verification and statistical imports; no group analysis, figures, CIs or decisions were generated. The inner failure receipt is absent because the binding write precedes its try/finally; the durable outer receipt is retained.

| Locked criterion | B1-0 | B1-C |
|---|---|---|
| 1: mel-SSIM lower CI > 0 versus S | NA | NA |
| 2: PQ delta >= -0.10 | NA | NA |
| 3: KL <= 1.05 times S | NA | NA |
| 4: one fidelity metric improves over X and blend 0.5 with CI | NA | NA |
| 5: every registered group retained and reported | NA | NA |
| 6: mean/per-attribute target guard | NA | NA |
| 7: SSIM/guard point dominance over residual lambda=1 | NA | NA |

All, Single/Double/Triple and all 19 types remain NOT EVALUABLE. Strongest/weakest types, source-clustered CIs, Holm results, B1 versus residual lambda=1, and B1 versus the 0.5 blend cannot be reported. No partial or validation number substitutes for a fixed-test result. Figure/group review is NA because no S2 output exists.

The original 23 groups, 1,000 source resamples, 4,600 Holm slots, seven criteria, approved KL/PQ/lag amendment and 1e-6 tolerances are unchanged. External parity and lag failures remain disclosed in GATE_AMENDMENT_AUTHORIZED.md. No score, metric call, trial or GPU work was added by S2.

C* is separately frozen as EXPLORATORY after validation; its test scoring is still unauthorized and absent. No third S2 attempt is allowed by v18. The old binding and both attempt intents remain untouched.

Evidence: `outputs/v16_20261108T162135Z/v18/s2-second-failure.json`, `v18/s2-execution/`, `b1-official-analysis/attempts/0001/intent.json`, and `docs/v16/V18_S2_DIAGNOSIS.md`.
