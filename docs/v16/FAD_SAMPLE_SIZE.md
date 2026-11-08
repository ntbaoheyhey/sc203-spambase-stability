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
