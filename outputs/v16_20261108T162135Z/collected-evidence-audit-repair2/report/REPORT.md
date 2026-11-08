# SYNTHETIC FIXTURE — NOT METHOD EVIDENCE

Generated-signal software check only. No scientific method verdict.

Samples: 2; sources: 2. Source bootstrap: 1,000 resamples, seed 20261108. All 4,600 Holm slots remain reserved. Locked criteria 1/4 use percentile CIs; they are not simultaneous intervals.

![Fidelity versus PQ](pareto.png)

The machine-readable files contain every registered mean, contrast, guard and criterion. FAD/guard intervals are descriptive and not population-bias corrections. Target guard uses same-cohort input-error normalization; clipping is included after its canonical-evaluator audit.

## All

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | 0.936992 | 6.920021 | 3.979495 | 0.007306 | 0.182176 | 2.364342 |
| vae | 0.934005 | 7.165042 | 4.107238 | 0.011438 | 0.579531 | 6.702082 |
| sonicmaster | 0.902815 | 7.240836 | 4.524929 | 0.016057 | 0.726710 | 8.638363 |
| blend_0p5 | 0.903925 | 7.154964 | 5.772122 | 0.014548 | 0.432032 | 5.960809 |
| blend_alpha_0p1 | 0.876068 | 7.233560 | 5.910684 | 0.018207 | 0.759819 | 9.971260 |
| vrg_residual_0p25 | 0.869849 | 7.230707 | 6.194433 | 0.018063 | 0.682291 | 9.481410 |
| vrg_residual_1 | 0.852034 | 7.166795 | 8.889657 | 0.020220 | 0.348386 | 6.561997 |
| B1-0 | 0.924149 | 7.025902 | 4.299100 | 0.008924 | 0.181771 | 2.752604 |
| B1-C | 0.908186 | 7.108235 | 4.334264 | 0.010691 | 0.186739 | 2.848854 |
| oracle_upper_bound | 0.936992 | 6.920021 | 3.979495 | 0.007306 | 0.182176 | 2.364342 |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | FAIL | PASS | FAIL | PASS | PASS | PASS | PASS | PASS |
| B1-C | FAIL | PASS | FAIL | PASS | FAIL | PASS | PASS | PASS |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## Single

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | 0.936992 | 6.920021 | 3.979495 | 0.007306 | 0.182176 | 2.364342 |
| vae | 0.934005 | 7.165042 | 4.107238 | 0.011438 | 0.579531 | 6.702082 |
| sonicmaster | 0.902815 | 7.240836 | 4.524929 | 0.016057 | 0.726710 | 8.638363 |
| blend_0p5 | 0.903925 | 7.154964 | 5.772122 | 0.014548 | 0.432032 | 5.960809 |
| blend_alpha_0p1 | 0.876068 | 7.233560 | 5.910684 | 0.018207 | 0.759819 | 9.971260 |
| vrg_residual_0p25 | 0.869849 | 7.230707 | 6.194433 | 0.018063 | 0.682291 | 9.481410 |
| vrg_residual_1 | 0.852034 | 7.166795 | 8.889657 | 0.020220 | 0.348386 | 6.561997 |
| B1-0 | 0.924149 | 7.025902 | 4.299100 | 0.008924 | 0.181771 | 2.752604 |
| B1-C | 0.908186 | 7.108235 | 4.334264 | 0.010691 | 0.186739 | 2.848854 |
| oracle_upper_bound | 0.936992 | 6.920021 | 3.979495 | 0.007306 | 0.182176 | 2.364342 |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | FAIL | PASS | FAIL | PASS | PASS | PASS | PASS | PASS |
| B1-C | FAIL | PASS | FAIL | PASS | FAIL | PASS | PASS | PASS |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## Double

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## Triple

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:clarity

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:boom

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:airy

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:bright

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:dark

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | 0.937096 | 6.807708 | 3.992147 | NA | 0.182303 | 2.372148 |
| vae | 0.933902 | 7.059639 | 4.120641 | NA | 0.579649 | 6.708773 |
| sonicmaster | 0.902954 | 7.189814 | 4.535207 | NA | 0.726328 | 8.633163 |
| blend_0p5 | 0.902304 | 7.055701 | 5.775300 | NA | 0.431280 | 5.966042 |
| blend_alpha_0p1 | 0.873756 | 7.185953 | 5.914592 | NA | 0.759137 | 9.967170 |
| vrg_residual_0p25 | 0.867934 | 7.191494 | 6.197450 | NA | 0.681527 | 9.478793 |
| vrg_residual_1 | 0.852955 | 7.175448 | 8.887181 | NA | 0.347381 | 6.565036 |
| B1-0 | 0.923873 | 6.914189 | 4.312723 | NA | 0.181989 | 2.764845 |
| B1-C | 0.908486 | 7.062918 | 4.345038 | NA | 0.186530 | 2.850360 |
| oracle_upper_bound | 0.937096 | 6.807708 | 3.992147 | NA | 0.182303 | 2.372148 |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | FAIL | NOT_EVALUABLE | FAIL | PASS | NOT_EVALUABLE | PASS | PASS | PASS |
| B1-C | FAIL | NOT_EVALUABLE | FAIL | PASS | NOT_EVALUABLE | PASS | PASS | PASS |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:mud

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:warm

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:vocal

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:mic

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:xband

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:comp

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | 0.936888 | 7.032333 | 3.966842 | NA | 0.182050 | 2.356537 |
| vae | 0.934108 | 7.270445 | 4.093836 | NA | 0.579413 | 6.695390 |
| sonicmaster | 0.902675 | 7.291859 | 4.514650 | NA | 0.727091 | 8.643562 |
| blend_0p5 | 0.905545 | 7.254227 | 5.768945 | NA | 0.432785 | 5.955575 |
| blend_alpha_0p1 | 0.878380 | 7.281167 | 5.906776 | NA | 0.760501 | 9.975349 |
| vrg_residual_0p25 | 0.871764 | 7.269920 | 6.191417 | NA | 0.683055 | 9.484028 |
| vrg_residual_1 | 0.851113 | 7.158143 | 8.892134 | NA | 0.349391 | 6.558958 |
| B1-0 | 0.924426 | 7.137614 | 4.285476 | NA | 0.181553 | 2.740362 |
| B1-C | 0.907886 | 7.153552 | 4.323489 | NA | 0.186947 | 2.847348 |
| oracle_upper_bound | 0.936888 | 7.032333 | 3.966842 | NA | 0.182050 | 2.356537 |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | FAIL | NOT_EVALUABLE | FAIL | PASS | NOT_EVALUABLE | PASS | PASS | PASS |
| B1-C | FAIL | NOT_EVALUABLE | FAIL | PASS | NOT_EVALUABLE | PASS | PASS | PASS |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:punch

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:small

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:big

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:mix

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:real

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:volume

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:stereo

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## attribute:clip

| Branch | mel-SSIM | PQ | KL×1000 | FAD-CLAP | MR-STFT | LSD |
|---|---:|---:|---:|---:|---:|---:|
| input | NA | NA | NA | NA | NA | NA |
| vae | NA | NA | NA | NA | NA | NA |
| sonicmaster | NA | NA | NA | NA | NA | NA |
| blend_0p5 | NA | NA | NA | NA | NA | NA |
| blend_alpha_0p1 | NA | NA | NA | NA | NA | NA |
| vrg_residual_0p25 | NA | NA | NA | NA | NA | NA |
| vrg_residual_1 | NA | NA | NA | NA | NA | NA |
| B1-0 | NA | NA | NA | NA | NA | NA |
| B1-C | NA | NA | NA | NA | NA | NA |
| oracle_upper_bound | NA | NA | NA | NA | NA | NA |

| Method | Overall | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| B1-0 | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |
| B1-C | NO_REGISTERED_SAMPLES | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | NOT_EVALUABLE | PASS | NOT_EVALUABLE | NOT_EVALUABLE |

Absent groups stay NA. Partial-win/stop diagnostics cannot silently select a method or change direction.

## Fidelity budget

The budget is an arithmetic decomposition, not a causal proof: codec X→V; restoration V→S; recovery B1−S. Every group and its source-cluster interval is retained in fidelity_budget.csv.

All empirical results are conditional on the collected evaluator, common support and protocol. A passing implementation check is not a method result.
