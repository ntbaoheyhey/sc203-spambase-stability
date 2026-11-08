# Synthetic pipeline report — not a B1 experiment

Two generated short stereo signals validate the complete execution/reporting path. X/V/S/C here are constructed waveforms, not SonicMaster outputs or dataset references. No scientific method verdict follows.

Every exported branch was scored from PCM16. The complete machine-readable tables retain all23groups, all19target attributes, missing groups and all4600Holm slots. The small fixture cannot support conclusions about real degradation types.

![Synthetic reporting check](synthetic_pareto.png)

| Branch | mel-SSIM | PQ | KL×1000 | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|
| Input X | 0.936992 | 6.920021 | 3.979495 | 0.182176 | 2.364342 |
| VAE-like V | 0.934005 | 7.165042 | 4.107238 | 0.579531 | 6.702082 |
| Restoration-like S | 0.902815 | 7.240836 | 4.524929 | 0.726710 | 8.638363 |
| Blend 0.5 | 0.903925 | 7.154964 | 5.772122 | 0.432032 | 5.960809 |
| Blend 0.1 | 0.876068 | 7.233560 | 5.910684 | 0.759819 | 9.971260 |
| Residual 0.25 | 0.869849 | 7.230707 | 6.194433 | 0.682291 | 9.481410 |
| Residual 1 | 0.852034 | 7.166795 | 8.889657 | 0.348386 | 6.561997 |
| B1-0 | 0.924149 | 7.025902 | 4.299100 | 0.181771 | 2.752604 |
| B1-C | 0.908186 | 7.108235 | 4.334264 | 0.186739 | 2.848854 |

## Rule-code output on this fixture

All outcomes below are software checks. Source-bootstrap intervals use only two invented sources and are not benchmark evidence. The official entry point remains closed.

| Group | Fixture B1-0 rule state | Fixture B1-C rule state | Samples / sources |
|---|---|---|---|
| All | FAIL | FAIL | 2 / 2 |
| Single | FAIL | FAIL | 2 / 2 |
| Double | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| Triple | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:clarity | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:boom | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:airy | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:bright | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:dark | FAIL | FAIL | 1 / 1 |
| attribute:mud | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:warm | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:vocal | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:mic | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:xband | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:comp | FAIL | FAIL | 1 / 1 |
| attribute:punch | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:small | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:big | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:mix | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:real | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:volume | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:stereo | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |
| attribute:clip | NO_REGISTERED_SAMPLES | NO_REGISTERED_SAMPLES | 0 / 0 |

## Interpretation and provenance

The figure is a reporting fixture. No curve fitting, tuning, branch choice or test scoring was performed. Neither this plot nor the fixture rule states clear the real alignment/parity gates. The baseline report and D1 package remain unchanged.

See `B1_FIXED_FILE_EXECUTION.md` and `B1_DECISION_RULE_IMPLEMENTATION.md` for executed-call provenance, retained failures and rule interpretation. Full means/contrasts are in `all_means.csv` and `all_contrasts.csv`; guard and FAD source intervals remain in the pinned input analysis and `rule-outcomes.json`.
