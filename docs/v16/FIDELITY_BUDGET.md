# Fidelity budget — original run1400 baselines

Verified: original per-sample metrics, 200 official-test sources ×7 variants; no baseline metric recomputation. 1000 source bootstrap resamples, seed20261108. The two deltas telescope numerically but do not identify independent causal components.

B1 recovery awaits the complete fixed campaign and its reviewed analysis. The user-approved KL/PQ/lag amendment permits the ongoing canonical-runtime comparison; the original external parity and lag checks remain FAIL. All predefined types are reported below, including types with less evidence. The baseline values and their original support are unchanged; the B1 column is pending complete-cohort analysis, not evidence that no partial score has been computed. Current execution: `HANDOFF_v16.md`; authorization: `GATE_AMENDMENT_AUTHORIZED.md`.

| Group | N samples/sources | X | V | S | Codec V−X [95% CI] | Restoration S−V [95% CI] | B1 recovery |
|---|---:|---:|---:|---:|---|---|---|
| All | 1400/200 | 0.7793 | 0.5475 | 0.6114 | -0.2318 [-0.2407, -0.2235] | +0.0638 [+0.0598, +0.0681] | NOT SCORED |
| Single | 800/200 | 0.8427 | 0.5772 | 0.6276 | -0.2655 [-0.2762, -0.2555] | +0.0504 [+0.0463, +0.0553] | NOT SCORED |
| Double | 400/200 | 0.7308 | 0.5247 | 0.5992 | -0.2062 [-0.2177, -0.1961] | +0.0746 [+0.0679, +0.0812] | NOT SCORED |
| Triple | 200/200 | 0.6228 | 0.4743 | 0.5704 | -0.1485 [-0.1614, -0.1370] | +0.0961 [+0.0868, +0.1058] | NOT SCORED |
| type:airy | 44/39 | 0.8249 | 0.5786 | 0.6376 | -0.2463 [-0.2740, -0.2160] | +0.0591 [+0.0452, +0.0767] | NOT SCORED |
| type:big | 75/66 | 0.6010 | 0.4801 | 0.5765 | -0.1209 [-0.1366, -0.1076] | +0.0964 [+0.0809, +0.1124] | NOT SCORED |
| type:boom | 56/48 | 0.8761 | 0.6062 | 0.6440 | -0.2699 [-0.2961, -0.2434] | +0.0379 [+0.0209, +0.0560] | NOT SCORED |
| type:bright | 77/67 | 0.8149 | 0.5673 | 0.6337 | -0.2476 [-0.2693, -0.2268] | +0.0663 [+0.0568, +0.0763] | NOT SCORED |
| type:clarity | 74/66 | 0.6961 | 0.4832 | 0.5978 | -0.2129 [-0.2333, -0.1941] | +0.1147 [+0.1018, +0.1267] | NOT SCORED |
| type:clip | 211/143 | 0.7469 | 0.5324 | 0.6086 | -0.2146 [-0.2286, -0.2006] | +0.0762 [+0.0679, +0.0842] | NOT SCORED |
| type:comp | 247/144 | 0.8101 | 0.5569 | 0.6232 | -0.2532 [-0.2683, -0.2379] | +0.0663 [+0.0582, +0.0753] | NOT SCORED |
| type:dark | 77/65 | 0.8588 | 0.5955 | 0.6304 | -0.2633 [-0.2867, -0.2388] | +0.0348 [+0.0255, +0.0444] | NOT SCORED |
| type:mic | 109/79 | 0.7646 | 0.5340 | 0.5999 | -0.2306 [-0.2498, -0.2114] | +0.0659 [+0.0562, +0.0767] | NOT SCORED |
| type:mix | 143/110 | 0.6473 | 0.5085 | 0.5869 | -0.1388 [-0.1465, -0.1307] | +0.0784 [+0.0679, +0.0890] | NOT SCORED |
| type:mud | 86/72 | 0.7630 | 0.5173 | 0.5991 | -0.2457 [-0.2691, -0.2219] | +0.0818 [+0.0689, +0.0974] | NOT SCORED |
| type:punch | 85/76 | 0.7963 | 0.5619 | 0.6171 | -0.2344 [-0.2544, -0.2163] | +0.0552 [+0.0446, +0.0659] | NOT SCORED |
| type:real | 223/140 | 0.5159 | 0.4131 | 0.5353 | -0.1027 [-0.1107, -0.0947] | +0.1222 [+0.1138, +0.1316] | NOT SCORED |
| type:small | 80/66 | 0.7010 | 0.5377 | 0.6008 | -0.1633 [-0.1759, -0.1509] | +0.0631 [+0.0525, +0.0737] | NOT SCORED |
| type:stereo | 201/116 | 0.8262 | 0.5987 | 0.6157 | -0.2275 [-0.2404, -0.2131] | +0.0170 [+0.0091, +0.0254] | NOT SCORED |
| type:vocal | 76/60 | 0.7174 | 0.4834 | 0.5723 | -0.2340 [-0.2562, -0.2105] | +0.0889 [+0.0749, +0.1050] | NOT SCORED |
| type:volume | 92/75 | 0.7548 | 0.5005 | 0.6060 | -0.2543 [-0.2802, -0.2281] | +0.1055 [+0.0878, +0.1233] | NOT SCORED |
| type:warm | 77/63 | 0.8252 | 0.5893 | 0.6323 | -0.2359 [-0.2608, -0.2114] | +0.0430 [+0.0306, +0.0565] | NOT SCORED |
| type:xband | 167/119 | 0.7789 | 0.5312 | 0.5993 | -0.2477 [-0.2664, -0.2295] | +0.0681 [+0.0586, +0.0776] | NOT SCORED |

Evidence: `outputs/v16_20261108T162135Z/baseline-reports/fidelity_budget.json`. Original branch lengths differ; these reproduce the original baseline support, not an aligned/common-support B1 comparison.
