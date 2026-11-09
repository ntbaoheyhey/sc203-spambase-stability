# Fidelity budget of the reproduced baseline

Status: measured baseline analysis. No B1 result is included. We use the teammate's original per-sample evaluator records, preserving their original audio support, on 1,400 official-test samples from 200 sources. A source bootstrap draws 200 sources with replacement and retains all seven variants per sampled source; 1,000 replicates use seed 20261108. The intervals below are descriptive 95% percentile intervals, not causal confidence intervals or evidence of generalization to all music.

Let q denote mel-SSIM against the clean reference. We define codec change q(v)-q(x), restoration change q(s)-q(v), and total change q(s)-q(x). Their sum identity is exact for the chosen metric, but their labels do not identify independent causal mechanisms. SonicMaster may both repair the degradation and compensate codec artifacts. The x/v/s branches are not a factorial intervention on those effects.

| Samples | N sources/samples | q(x) | q(v) | q(s) | Codec change [95% CI] | Restoration change [95% CI] |
|---|---:|---:|---:|---:|---|---|
| All | 200/1,400 | 0.7793 | 0.5475 | 0.6114 | -0.2318 [-0.2407,-0.2235] | +0.0638 [+0.0598,+0.0681] |
| Single | 200/800 | 0.8427 | 0.5772 | 0.6276 | -0.2655 [-0.2762,-0.2555] | +0.0504 [+0.0463,+0.0553] |
| Double | 200/400 | 0.7308 | 0.5247 | 0.5992 | -0.2062 [-0.2177,-0.1961] | +0.0746 [+0.0679,+0.0812] |
| Triple | 200/200 | 0.6228 | 0.4743 | 0.5704 | -0.1485 [-0.1614,-0.1370] | +0.0961 [+0.0868,+0.1058] |

The roundtrip loses 0.2318 SSIM points on average. Restoration recovers 0.0638 relative to that roundtrip, while remaining below the input in this fidelity measure. This is evidence of a substantial codec-associated loss on this cohort. It is not evidence that bypassing the decoder preserves the restoration: simply copying the degraded input would also avoid codec loss. Independent quality and target-attribute guards are therefore essential.

The complete 23-row table (All, three degradation-count groups and all 19 explicit labels) is retained in `docs/v16/FIDELITY_BUDGET.md`; no label is omitted. Labels in mixed degradations overlap, so per-label rows cannot be added as mutually exclusive components. For example, the restoration change is +0.1222 [+0.1138,+0.1316] for the real-reverb label and +0.0170 [+0.0091,+0.0254] for stereo. These are cohort-conditional summaries, not parameters for routing a method on test.

The independent Step0 comparison gives mean mel-SSIM(s,v)=0.704738 and mel-SSIM(s,x)=0.558255, with paired difference +0.146483 [0.141654,0.151297]. Higher spectral similarity between the two decoded branches supports investigating shared reconstruction effects. It does not establish identical error, physical alignment, or multiplicative cancellation. Their original length discrepancy and the unresolved correlation-lag flags remain reported.

The main reproduction is run1400, with original All SSIM 0.6114 [0.6028,0.6202], PQ 7.6938 [7.6210,7.7620], and KL×1000 0.8868 [0.8247,0.9504]. R2-alt474 is a pipeline/device comparison, not a controlled isolation of the hardware: input quantization, support and inference settings can also differ. It remains separate from method selection.

FAD sample-size sensitivity does not justify replacing the measured score with an extrapolation. All FAD is 0.109114 versus paper 0.073; the fitted intercept 0.119921 does not close the gap. Source-clustered finite-cache sampling and rank-deficient repeated-source bootstrap distributions limit population inference. Clipping parity is established for the two team implementations on the same WAVs, but the paper's absolute clipping numbers remain unreproduced. Neither analysis is a method improvement.

The missing quantity is B1 recovery q(B)-q(s), together with its quality/edit-preservation costs. It remains absent until the full authorized fixed campaign and its analysis finish. The user-approved canonical-runtime comparison is active; the original external KL/PQ and lag failures remain disclosed. An incomplete run must not be described as B1 failing or passing the scientific win criteria.

Evidence: `outputs/v16_20261108T162135Z/baseline-reports/fidelity_budget.json`, `baseline-analysis/`, `step0-summary/result.json`; `docs/v16/FAD_SAMPLE_SIZE.md`, `CLIP_EVALUATOR_UNIFIED.md`, `OVERLAP_1400_vs_474.md`. The authorized common-support B1 comparison will be a separately labelled table rather than a replacement of these historical baseline values.
