# Phase A complete — v20c

Verified: single stored-score S2-lite run COMPLETE; fixed B1 confirmatory and C* EXPLORATORY each cover 1,400 samples, 200 sources and 23 groups. Zero new audio/metric/model calls. Synthetic controls and amended reproduction receipts passed before the official launch.

| Method | Label | Verdict | SSIM delta vs S [95% CI] | PQ delta vs S [95% CI] |
|---|---|---|---|---|
| B1-0 | CONFIRMATORY_FIXED_AMENDED_PROTOCOL | FAIL | +0.138513 [+0.130864, +0.146017] | -0.554105 [-0.604087, -0.505908] |
| B1-C | CONFIRMATORY_FIXED_AMENDED_PROTOCOL | FAIL | +0.113043 [+0.106409, +0.119694] | -0.586945 [-0.637105, -0.540554] |
| B1-selected | EXPLORATORY | FAIL | +0.189386 [+0.182432, +0.196774] | -0.259262 [-0.296736, -0.223311] |

C* all-group criteria: PASS/FAIL/FAIL/PASS/PASS/NA/NA. Its PQ and KL criteria fail. C6/C7 remain NA because the frozen official-validation normalizers omit seven types; no normalization is imputed.

| C* group | C1–C7 | SSIM delta vs S [95% CI] | PQ delta vs S [95% CI] |
|---|---|---|---|
| All | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.189386 [+0.182432, +0.196774] | -0.259262 [-0.296736, -0.223311] |
| Single | PASS/FAIL/PASS/PASS/PASS/NA/NA | +0.223722 [+0.214785, +0.232991] | -0.115761 [-0.154614, -0.075689] |
| Double | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.162143 [+0.152087, +0.172500] | -0.363453 [-0.423986, -0.302223] |
| Triple | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.106527 [+0.095826, +0.117677] | -0.624885 [-0.714830, -0.537769] |
| attribute:clarity | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.183265 [+0.160283, +0.206905] | -0.252785 [-0.409387, -0.120173] |
| attribute:boom | PASS/PASS/PASS/PASS/PASS/NA/NA | +0.227634 [+0.201716, +0.252877] | -0.057546 [-0.154148, +0.023388] |
| attribute:airy | PASS/FAIL/PASS/PASS/PASS/NA/NA | +0.212288 [+0.179727, +0.241684] | -0.139662 [-0.271480, -0.024316] |
| attribute:bright | PASS/FAIL/PASS/PASS/PASS/NA/NA | +0.220360 [+0.198821, +0.241423] | -0.198882 [-0.305872, -0.096881] |
| attribute:dark | PASS/FAIL/PASS/PASS/PASS/NA/NA | +0.228328 [+0.205131, +0.251876] | -0.106668 [-0.208050, -0.013336] |
| attribute:mud | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.187013 [+0.166534, +0.207185] | -0.268821 [-0.380675, -0.169566] |
| attribute:warm | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.199804 [+0.179745, +0.222453] | -0.118162 [-0.182403, -0.059335] |
| attribute:vocal | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.200130 [+0.177899, +0.222069] | -0.250870 [-0.409065, -0.104317] |
| attribute:mic | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.190706 [+0.173121, +0.207767] | -0.281123 [-0.396749, -0.168450] |
| attribute:xband | PASS/FAIL/PASS/PASS/PASS/NA/NA | +0.211153 [+0.196001, +0.226110] | -0.164731 [-0.255273, -0.089029] |
| attribute:comp | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.212294 [+0.198706, +0.226332] | -0.133343 [-0.200953, -0.080109] |
| attribute:punch | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.203046 [+0.184708, +0.222960] | -0.355325 [-0.471429, -0.253849] |
| attribute:small | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.122060 [+0.111843, +0.132273] | -0.626109 [-0.755353, -0.490532] |
| attribute:big | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.078896 [+0.068272, +0.091281] | -0.617392 [-0.739154, -0.492051] |
| attribute:mix | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.100059 [+0.092521, +0.107389] | -0.642668 [-0.735955, -0.552799] |
| attribute:real | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.069605 [+0.062134, +0.077735] | -0.849636 [-0.952457, -0.751094] |
| attribute:volume | PASS/FAIL/FAIL/FAIL/PASS/NA/NA | +0.103620 [+0.084677, +0.121379] | -0.103626 [-0.182703, -0.032198] |
| attribute:stereo | PASS/FAIL/FAIL/PASS/PASS/NA/NA | +0.190189 [+0.176651, +0.202763] | -0.324500 [-0.408757, -0.250593] |
| attribute:clip | PASS/FAIL/PASS/PASS/PASS/NA/NA | +0.173999 [+0.162104, +0.186755] | -0.386755 [-0.474007, -0.304951] |

Validation-absent stratum: small, big, mix, real, volume, stereo, clip; 846 samples contain at least one absent label. Their raw target errors and separate group results are preserved in selected/result.json. C* has 2,300 Holm slots; fixed B1 has 4,600. No result is a selection decision.

Failure-mode lesson: B1 recovers much of spectral similarity while sacrificing PQ and failing the KL/target guards. The frozen ratio clamp restricts gain on the volume group. Spectral smoothing and dynamics preservation are different requirements; the level-sensitive compression attribute also responds to gain. The descriptive RMS note accompanies these results and does not repair a failed criterion. M1 decisions remain restricted to the registered train cohorts.

Analysis CPU time 451.058 s; elapsed 488.161 s. Reproduction deviation: nine FAD cells alone use the explicitly approved absolute 1e-6 tolerance; all other tolerances are unchanged. No analysis restart.

Evidence: `outputs/v16_20261108T162135Z/v20c/s2-lite/result.json`; fixed SHA256 `1d90c1d2ac1c66949af02150f046549680184b777d3520a2da6c4c56d0dc2327`; C* SHA256 `c27dd40182c81a69254f2a7acd7e535515427ea5b6dfbb5b969724d97351f32e`. Full fixed criteria/comparator reporting: docs/v16/B1_TEST_REPORT.md. RMS: docs/v16/RMS_LEVEL_NOTE_v19.md.
