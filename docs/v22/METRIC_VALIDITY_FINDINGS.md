# Metric validity: sealed official-train evidence

Verified from the original complete forty-source Phase R analysis on 2026-11-11T05:57:00.365488+00:00. This side track renders stored point estimates and source-bootstrap intervals; it makes no metric request, does not rerun bootstrap/Holm, and cannot open the pending 100-source extension gate.

Analysis: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json` (SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`). Audit: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/audit.json` (SHA256 `394fde2212d574b86f820c7288a9cfc7357fa786f230438676360d651ff31f4f`), PASS. The controlled-sensitivity cohort remains forty sources even after the causal extension; it must never be relabelled as 100 sources.

## Codec fidelity and restoration are distinct comparisons

| Row | Meaning | Mel-SSIM, stored 95% CI | ViSQOL, stored 95% CI | PQ mean |
|---|---|---|---|---|
| R0 | C | 1.000000 [1.000000, 1.000000] | 4.732101 [4.732101, 4.732101] | 7.877161 |
| R2 | Cv = D(E(C)) | 0.652537 [0.635839, 0.668201] | 4.022076 [3.967217, 4.074592] | 7.829362 |
| R3 | SonicMaster(C) | 0.643656 [0.626058, 0.658983] | 3.930169 [3.853685, 4.004236] | 7.837547 |
| R5 | X | 0.761023 [0.739517, 0.782370] | 3.823718 [3.725348, 3.922658] | 7.006118 |
| R6 | V = D(E(X)) | 0.532584 [0.516668, 0.547752] | 3.394876 [3.316533, 3.474212] | 6.875557 |
| R7 | S | 0.609379 [0.593369, 0.623938] | 3.854195 [3.801862, 3.905386] | 7.734685 |

The codec decreases Mel-SSIM by -0.347463 and ViSQOL by -0.710025 at the point-estimate level. The drop therefore appears in both objective measures. ViSQOL is a perceptual proxy, so this is not a listening-test conclusion. PQ measures a different, unreferenced aspect of production quality and stays comparatively close to clean; none of these metrics alone establishes human preference.

S minus X is +0.030477 ViSQOL, -0.151644 Mel-SSIM and +0.728566 PQ. These are arithmetic differences of saved means, not new paired confidence intervals or significance claims. The small ViSQOL advantage (about 3.85 versus 3.82) makes restoration quality a substantive open question. Per-type errors, the X/S blend frontier and blinded listening are necessary to distinguish better restoration from copying X.

Cv is a reconstruction reference, not a mathematical ceiling over all decoder weights or latent inputs. The 97.5% codec-share statement is a registered Mel-SSIM decomposition on this cohort; it is not the share of human-perceived damage.

## Controlled shift, gain, EQ and coding sensitivity

Each row is the saved perturbation-minus-clean contrast on the same forty sources. Intervals below are copied directly from the original analysis; no new family of statistical tests is introduced.

| Perturbation | Delta Mel-SSIM [95% CI] | Delta ViSQOL [95% CI] | Delta aligned Mel-SSIM |
|---|---|---|---|
| gain--1dB | -0.000000 [-0.000000, -0.000000] | -0.000091 [-0.000171, -0.000031] | -0.000000 |
| gain--3dB | -0.000000 [-0.000001, -0.000000] | -0.000151 [-0.000287, -0.000051] | -0.000000 |
| gain-1dB | -0.005003 [-0.007186, -0.003062] | -0.012624 [-0.019790, -0.006707] | -0.005003 |
| gain-3dB | -0.022374 [-0.029027, -0.016400] | -0.073853 [-0.102644, -0.048876] | -0.022374 |
| m4a-128kbps | -0.031438 [-0.034721, -0.028336] | -0.093520 [-0.111098, -0.077188] | -0.031438 |
| mp3-128kbps | -0.015010 [-0.016685, -0.013398] | -0.049021 [-0.066034, -0.035793] | -0.015010 |
| noise-40dB | -0.074317 [-0.090435, -0.061374] | -0.704625 [-0.887721, -0.541686] | -0.074317 |
| shelf-high--1dB | -0.001293 [-0.001619, -0.000987] | -0.017538 [-0.028587, -0.008853] | -0.001293 |
| shelf-high-1dB | -0.001857 [-0.002249, -0.001468] | -0.017996 [-0.029365, -0.009106] | -0.001857 |
| shelf-low--1dB | -0.001193 [-0.001503, -0.000914] | -0.007189 [-0.011938, -0.003905] | -0.001193 |
| shelf-low-1dB | -0.002174 [-0.002660, -0.001734] | -0.009403 [-0.014304, -0.005966] | -0.002174 |
| shift-1ms | -0.002040 [-0.002176, -0.001913] | -0.000061 [-0.000125, -0.000014] | 0.000000 |
| shift-20ms | -0.362352 [-0.385894, -0.339647] | -0.000027 [-0.000076, -0.000001] | 0.000000 |
| shift-5ms | -0.045104 [-0.048149, -0.042245] | -0.000084 [-0.000156, -0.000031] | 0.000000 |

The 20 ms shift reduces Mel-SSIM by 0.362352 (to 0.637648), while ViSQOL changes by about -0.000027 and aligned Mel-SSIM is unchanged. This demonstrates sensitivity of unaligned Mel-SSIM to a known timing perturbation. It does not explain the measured codec drop: the registered timing-share estimate is 0.00001666, with stored interval [0.00000384, 0.00003356]. Report the metric sensitivity and the codec result as separate findings.

The perturbation implementation (`scripts/v20/sensitivity_worker.py`, `perturbations` and PCM16 export) multiplies the waveform for gain changes, uses shelving filters at 200 Hz / 4 kHz for EQ, then clips exports to [-1,1]. Thus positive-gain rows include possible clipping and PCM16 quantization; they cannot be described as an isolated linear-gain test. Negative-gain Mel-SSIM changes are near zero under this runtime. Keep those asymmetries in the interpretation rather than claiming general loudness invariance. The 40 dB noise condition shows a much larger ViSQOL response than the small shelving filters. All observations apply to the pinned implementation and this music cohort.

## Correlation and uncertainty limits

Saved Mel-SSIM/ViSQOL Spearman rho is 0.692860 over 1360 records, and 0.790900 over 320 source-row means. Rows from the same source are dependent; these are descriptive correlations with no p-value. For the codec contrast R0/R2, pooled-source rho is 0.914894, but the paired-delta rho is 0.403940. Pooling different system conditions can inflate agreement relative to agreement about which sources improve. Neither correlation validates a metric against listeners.

The report supports a scoped evaluation-validity contribution: disclose timing sensitivity, export/clipping behavior, source clustering and disagreement between fidelity and production-quality proxies. It does not establish a new metric, justify relaxing a locked gate, or justify an FGD-to-DFT switch. Listening-test planning and the matched decoder control belong in RESEARCH_v22.md and DFT_DESIGN.md.
