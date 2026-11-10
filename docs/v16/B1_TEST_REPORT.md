# Fixed B1 confirmatory report — S2-lite v20c

Both fixed methods FAIL the locked seven-criterion conjunction. Authorized S2-lite completed once on stored canonical Mac scores: 1,400 samples / 200 sources, all 23 groups, 1,000 source resamples, seed 20261108, 4,600 Holm slots. No render or metric request was repeated. Earlier S2 failures remain historical evidence; the independent implementation and its FAD-only reproduction amendment are recorded in docs/v20/S2_LITE_AMENDMENT.md.

| Criterion (All) | B1-0 | B1-C |
|---|---|---|
| 1: SSIM lower CI > 0 vs S | PASS | PASS |
| 2: PQ delta >= -0.10 | FAIL | FAIL |
| 3: KL <= 1.05 times S | FAIL | FAIL |
| 4: One fidelity metric beats X and blend with CI | FAIL | PASS |
| 5: Complete group reporting | PASS | PASS |
| 6: Mean/per-attribute target guard | FAIL | FAIL |
| 7: SSIM/guard dominance over residual lambda=1 | PASS | PASS |

| Group | B1-0 C1–C7 | B1-C C1–C7 |
|---|---|---|
| All | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| Single | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| Double | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| Triple | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:clarity | PASS/FAIL/FAIL/PASS/PASS/FAIL/FAIL | PASS/FAIL/FAIL/FAIL/PASS/FAIL/FAIL |
| attribute:boom | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:airy | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| attribute:bright | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| attribute:dark | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:mud | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:warm | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:vocal | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:mic | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/PASS/PASS |
| attribute:xband | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| attribute:comp | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |
| attribute:punch | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:small | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:big | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:mix | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:real | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS |
| attribute:volume | PASS/FAIL/FAIL/PASS/PASS/FAIL/FAIL | PASS/FAIL/FAIL/FAIL/PASS/FAIL/FAIL |
| attribute:stereo | PASS/FAIL/FAIL/FAIL/PASS/FAIL/PASS | PASS/FAIL/FAIL/FAIL/PASS/FAIL/FAIL |
| attribute:clip | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS | PASS/FAIL/FAIL/PASS/PASS/FAIL/PASS |

| All contrast | Delta [95% source CI] | Holm adjusted p |
|---|---|---|
| B1-0 − sonicmaster, ssim | +0.138513 [+0.130864, +0.146017] | 5.91104e-88 |
| B1-0 − sonicmaster, pq | -0.554105 [-0.604087, -0.505908] | 1 |
| B1-0 − sonicmaster, kl_x1000 | +0.803058 [+0.691321, +0.922227] | 1 |
| B1-0 − input, ssim | -0.029444 [-0.035489, -0.023408] | 1 |
| B1-0 − input, pq | +0.123529 [+0.080440, +0.164625] | 8.23896e-05 |
| B1-0 − input, kl_x1000 | -3.502252 [-3.836799, -3.208028] | 1.73194e-51 |
| B1-0 − blend_0p5, ssim | +0.051591 [+0.045628, +0.058053] | 4.10807e-37 |
| B1-0 − blend_0p5, pq | -0.315110 [-0.354978, -0.276380] | 1 |
| B1-0 − blend_0p5, kl_x1000 | +0.200238 [+0.075190, +0.329681] | 1 |
| B1-0 − vrg_residual_1, ssim | +0.073020 [+0.068140, +0.078478] | 6.22899e-70 |
| B1-0 − vrg_residual_1, pq | -0.117334 [-0.168040, -0.070776] | 1 |
| B1-0 − vrg_residual_1, kl_x1000 | -0.236850 [-0.412359, -0.063318] | 1 |
| B1-C − sonicmaster, ssim | +0.113043 [+0.106409, +0.119694] | 1.93582e-84 |
| B1-C − sonicmaster, pq | -0.586945 [-0.637105, -0.540554] | 1 |
| B1-C − sonicmaster, kl_x1000 | +0.620145 [+0.510000, +0.733157] | 1 |
| B1-C − input, ssim | -0.054915 [-0.062824, -0.047640] | 1 |
| B1-C − input, pq | +0.090688 [+0.042899, +0.137038] | 0.461994 |
| B1-C − input, kl_x1000 | -3.685164 [-4.006002, -3.403693] | 1.17892e-55 |
| B1-C − blend_0p5, ssim | +0.026121 [+0.021034, +0.031967] | 8.95346e-16 |
| B1-C − blend_0p5, pq | -0.347950 [-0.389286, -0.308644] | 1 |
| B1-C − blend_0p5, kl_x1000 | +0.017326 [-0.103001, +0.142962] | 1 |
| B1-C − vrg_residual_1, ssim | +0.047550 [+0.043346, +0.051931] | 2.79356e-50 |
| B1-C − vrg_residual_1, pq | -0.150175 [-0.202742, -0.098575] | 1 |
| B1-C − vrg_residual_1, kl_x1000 | -0.419763 [-0.590049, -0.248228] | 0.0100814 |

All-group target deterioration averages: B1-0 0.204575, B1-C 0.089580. The locked mean limit is 0.02 and eligible-attribute limit 0.05. All per-group contrasts, guards, raw/adjusted p-values and FAD intervals are in the sealed result; percentile CIs are not simultaneous intervals. FAD and guard CIs retain descriptive status and reserved Holm slots.

RMS interpretation: see RMS_LEVEL_NOTE_v19.md. The fixed ratio clamp limits volume restoration; smoothing can reduce some spectral error while compromising dynamics and PQ. The compression attribute dynamic_range_std is level-sensitive. These observations do not alter any criterion and do not select M1 from official-test values.

Evidence: `outputs/v16_20261108T162135Z/v20c/s2-lite/fixed/result.json` (SHA256 `1d90c1d2ac1c66949af02150f046549680184b777d3520a2da6c4c56d0dc2327`).
