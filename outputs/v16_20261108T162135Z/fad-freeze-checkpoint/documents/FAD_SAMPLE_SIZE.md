# FAD sample-size analysis

Verified: all 9 cached published FAD cells reproduce within 1e-6 absolute using a PSD sandwich eigendecomposition. No CLAP inference was repeated. This is the teammate embedding recipe, not relabelled as the v15 CPU-v2 encoder.

Nominal sample sizes 100/200/400/700/1000/1400 become 98/203/399/700/1001/1400 to retain all 7 variants per selected source. Five seeds per size; clean is paired and repeated per variant. At n=1400 all five subsets are identical.

| Branch | FAD at 1400 | Intercept at 1/n=0 | R² |
|---|---:|---:|---:|
| input | 0.150533 | 0.164626 | 0.8863 |
| sonicmaster | 0.109114 | 0.119921 | 0.8643 |
| vae | 0.246570 | 0.263645 | 0.8763 |

The intercept is descriptive. Subsets overlap, clean/processed distributions are paired, and there are only 200 independent sources. A linear 1/n fit cannot prove the population FAD or eliminate differences in sample selection, embedding crop, device or evaluator. Paper comparison and bootstrap uncertainty are separate pending checks.

Evidence: `outputs/v16_20261108T162135Z/baseline-analysis/fad_vs_n.csv`, `fad_extrapolation.json`, `fad_cache_parity.json`.

## Paper comparison and bootstrap follow-up

Paper All SonicMaster FAD=0.073, from the received reproduction report. The fitted intercept0.119921 is farther from that number than the finite-pool0.109114, so this analysis does not explain the gap as a corrected population estimate. All nine source-bootstrap cells (1000resamples, seed20261108) are available in `outputs/v16_20261108T162135Z/bootstrap-fad/result.json`. For All/SonicMaster, percentile bounds[0.128749,0.150909] lie above the point0.109114. Source resampling introduces duplication and rank/finite-sample bias; these descriptive intervals must not be advertised as unbiased population confidence intervals or evidence of equivalence.

## Reference-coupling diagnostic

An independent clean-source subset changes the small-subset FAD curve but reproduces the same full-pool value. At 14 sources, mean SonicMaster FAD is 0.300158 with paired reference and 0.595908 with independent reference. All 15 full-pool branch/seed checks match within 1e-6. The all-size independent-reference intercept is 0.115714; its sensitivity to the fit range is substantial (0.033507 when fitting only the three largest sizes). Every examined fit range is reported, without selecting a favorable extrapolation. These are finite-pool sensitivity measurements, not population corrections or new method results. See `FAD_REFERENCE_COUPLING.md` and its visually checked figure. Original scores remain unchanged.
