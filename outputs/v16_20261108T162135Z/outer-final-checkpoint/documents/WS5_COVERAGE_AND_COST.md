# Validation routing coverage and compute planning

This analysis reads only the committed 64-source fold metadata and existing PQ timing receipts. It generates no audio, scores or real trials and changes no selection rule.

Only the `comp` label meets the existing minimum of ten fitting samples from five sources in any inner fit. Every other label routes to S under the prospective B1-route rule. This is a count/coverage result, not a selected route or evidence of an improvement. Fixed B1-0/B1-C selection can still use the available samples, with the same narrow EQ/Dynamics generalization limit.

| Label | Full samples/sources | Eligible outer fits /5 | Eligible inner fits /20 | Inner sample range |
|---|---:|---:|---:|---:|
| clarity | 1/1 | 0 | 0 | 0–1 |
| boom | 3/3 | 0 | 0 | 1–3 |
| airy | 1/1 | 0 | 0 | 0–1 |
| bright | 4/4 | 0 | 0 | 1–4 |
| dark | 3/3 | 0 | 0 | 0–3 |
| mud | 4/4 | 0 | 0 | 1–4 |
| warm | 4/4 | 0 | 0 | 0–4 |
| vocal | 3/3 | 0 | 0 | 0–3 |
| mic | 3/3 | 0 | 0 | 1–3 |
| xband | 6/6 | 0 | 0 | 2–6 |
| comp | 24/24 | 5 | 20 | 11–16 |
| punch | 8/8 | 0 | 0 | 3–8 |
| small | 0/0 | 0 | 0 | 0–0 |
| big | 0/0 | 0 | 0 | 0–0 |
| mix | 0/0 | 0 | 0 | 0–0 |
| real | 0/0 | 0 | 0 | 0–0 |
| volume | 0/0 | 0 | 0 | 0–0 |
| stereo | 0/0 | 0 | 0 | 0–0 |
| clip | 0/0 | 0 | 0 | 0–0 |

The source folds remain fixed. No label threshold is lowered, and official-test sources cannot fill a missing validation group. The completed WS4 run retains its full 1.0 T4-hour reservation; this analysis authorizes no additional launch.

The existing CPU PQ audit took 287.19 s for 304 predictor calls, including two different preprocessing paths, I/O and repeat controls: about 0.945 s per call amortized. It used two CPU threads on this Mac. The following are linear planning estimates from that mixed workload, not new direct-path benchmarks or completion promises.

| Workload | PQ calls | Illustrative PQ-only hours |
|---|---:|---:|
| fixed_test_six_new_branches | 8400 | 2.20 |
| fixed_test_with_three_comparison_baselines | 12600 | 3.31 |
| selection_candidates_with_per_sample_reuse | 19200 | 5.04 |
| selection_candidates_without_inner_to_final_reuse | 34560 | 9.07 |

These estimates exclude STFT/rendering, scalar/attribute metrics, CLAP/FAD, source bootstrap, cache checks and shared-machine contention. They assume one persistent predictor and do not establish the total campaign duration. Candidate counts conservatively render both transfer variants for all 150 configurations and all 64 validation samples; an exact identity or duplicate cache may save work.

Per-sample reuse across inner, outer and final validation stages matters: the same transform/input/runtime/PCM recipe must reuse its existing score even though the enclosing fold manifest changes. Otherwise final comparison repeats most expensive evaluations. Reuse is permitted only with verified execution provenance; consistent self-reported hashes alone are insufficient. Failed trials remain in the original budget even when their already-sampled configurations participate in the separately recorded final fixed-union comparison.

No full-run timing or real WS5 efficacy is claimed. The original gates remain closed. Evidence: `outputs/v16_20261108T162135Z/selection-coverage-cost-audit/{intent,partitions,result}.json`.
