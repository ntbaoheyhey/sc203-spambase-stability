# Fixed B1 confirmatory report — v19 third-attempt stop

S1 has 1400/1400 stored scores. The sole authorized v19 S2 attempt (0002) stopped at the missing Step 0 ready_for_B1 field after collection verification and numerical imports, before any group computation. There is no confirmatory B1 verdict. A fourth S2 attempt is not authorized. See V19_S2_STOP_DIAGNOSIS.md.

| Criterion | B1-0 | B1-C |
|---|---|---|
| 1: SSIM lower CI > 0 versus S | NA | NA |
| 2: PQ delta >= -0.10 | NA | NA |
| 3: KL <= 1.05 × S | NA | NA |
| 4: One fidelity metric beats X and blend 0.5 with CI | NA | NA |
| 5: Complete group reporting | NA | NA |
| 6: Mean/per-attribute target guard | NA | NA |
| 7: SSIM/guard dominance over residual lambda=1 | NA | NA |

| Registered group | B1-0 C1–C7 | B1-C C1–C7 |
|---|---|---|
| All | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| Single | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| Double | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| Triple | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:small | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:big | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:mix | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:real | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:volume | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:stereo | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:clip | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:airy | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:boom | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:bright | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:clarity | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:comp | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:dark | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:mic | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:mud | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:punch | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:vocal | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:warm | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |
| attribute:xband | NA/NA/NA/NA/NA/NA/NA | NA/NA/NA/NA/NA/NA/NA |

No strongest/weakest type, CI, Holm decision, residual comparison or blend comparison is available. No figure review can be performed because S2 generated no figure. All 23 groups, 1000 source resamples, seed 20261108, 4600 Holm slots, seven criteria and approved KL/PQ/lag amendment remain unchanged. The descriptive frame-RMS note will be attached from its separate authorized diagnostic receipt; it cannot replace any criterion.

C* remains separately frozen and EXPLORATORY. U2 authorizes its one pass only after this documented Part A stop.

## Descriptive compression versus level

All 23 groups and X/V/S/B1-0/B1-C/C are in [RMS_LEVEL_NOTE_v19.md](RMS_LEVEL_NOTE_v19.md). In the comp stratum (247 samples, 144 sources), mean frame RMS / compression absolute error is S 0.185166070 / 0.019327093, B1-0 0.183069840 / 0.021390687, B1-C 0.170030214 / 0.020501131; clean RMS is 0.169176586. These are descriptive values from the canonical runtime, not seven-criterion decisions. The scientific verdict and every CI remain NA after the S2 stop.
