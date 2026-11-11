# Mel-SSIM validity — v20c

Results pending. Registered support is forty clean official-train sources, all R0–R7 variants/seeds, and fourteen controlled perturbations per source. No official-test outcome selects or tunes a metric. The official Mel-SSIM recipe remains unchanged.

The pinned ViSQOLAudio 3.3.3 binary/model must pass synthetic reference/degradation controls before research scoring. Resample mono mean to 48 kHz with `soxr_hq`; use three equal disjoint crops covering all 1,320,960 input frames and average their MOS estimates. Record resampling/clamping fractions. ViSQOL contains its own alignment, unlike the uncorrected official Mel-SSIM. The separate common-lag Mel-SSIM supplement uses one L/R-shared integer lag within ±2,048 samples.

Report Spearman correlation of Mel-SSIM with ViSQOL, LSD, MR-STFT and PQ over all primary records, over equal source/row means, and for each row pair (pooled source means and paired differences). Correlations are descriptive; repeated outputs from one source are not independent listeners. State metric orientation explicitly. Constant values remain NA.

Sensitivity uses 1/5/20 ms positive shifts; gains ±1/±3 dB; MP3/AAC 128 kbps; low/high shelves ±1 dB; deterministic 40 dB white noise. Compare every metric with the source's own clean reference. Report clipping and retain all sources. Sensitivity to small shifts or gains can reveal a metric limitation, but audibility is not assumed and cross-metric agreement cannot replace a listening study.

Literature basis: full-text verification and links are in `CAUSAL_ABLATION.md`. Namgyal et al. use a different spectrogram recipe and dataset; Chinen et al. explicitly discuss ViSQOL limitations on generative/out-of-distribution audio. Neither establishes validity for this restoration setting.

Final tables and verdict will be generated from the sealed v20c analysis result only.

Setup verification completed before research scoring: both accounts produced identical pinned ViSQOL binaries/models and passed synthetic reference-versus-noise ordering. See KAGGLE_ENV.md and the committed localefix build receipts. This validates the operational setup only, not perceptual validity.

<!-- v20c generated results -->
Sealed result: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json`, SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`. 40 train sources; 2600 records; 1000 paired source resamples, seed 20261110. Rows average variants/seeds within source, then weight sources equally. All metric tables below use the pinned Kaggle CPU evaluator.


### Recorded validity results

| Metric | All records Spearman rho | Source/row means rho | Orientation |
| --- | --- | --- | --- |
| visqol | 0.692860372366764 | 0.7908998578858474 | higher |
| lsd | -0.5300474720975525 | -0.7470468530271804 | lower |
| mr_stft | -0.572336766505496 | -0.6977644922953296 | lower |
| pq | 0.4692196299581023 | 0.3458660959018874 | higher |

Correlations are descriptive; repeated records within source are dependent. Lower LSD/MR-STFT corresponds to better reconstruction, so their expected correlation sign is reversed. All 28 row-pair correlations, including paired differences, are in the sealed result and exported row-pairs.csv. NA denotes constant/insufficient values, with the reason retained in the result.

### Controlled sensitivity

| Controlled condition | ssim | aligned_ssim | pq | kl_x1000 | lsd | mr_stft | visqol |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gain--1dB | -0.000000 [-0.000000, -0.000000] | -0.000000 [-0.000000, -0.000000] | 0.005134 [0.002911, 0.006940] | 0.000009 [-0.000008, 0.000025] | 3.785909 [3.629972, 3.925525] | 0.187842 [0.183260, 0.191881] | -0.000091 [-0.000171, -0.000031] |
| gain--3dB | -0.000000 [-0.000001, -0.000000] | -0.000000 [-0.000001, -0.000000] | 0.015769 [0.009497, 0.021100] | -0.000000 [-0.000019, 0.000018] | 4.588547 [4.491899, 4.674915] | 0.360067 [0.357542, 0.362289] | -0.000151 [-0.000287, -0.000051] |
| gain-1dB | -0.005003 [-0.007186, -0.003062] | -0.005003 [-0.007186, -0.003062] | -0.007270 [-0.011667, -0.003819] | 0.008371 [0.001226, 0.019002] | 6.327957 [5.675311, 7.010716] | 0.265185 [0.247190, 0.284828] | -0.012624 [-0.019790, -0.006707] |
| gain-3dB | -0.022374 [-0.029027, -0.016400] | -0.022374 [-0.029027, -0.016400] | -0.036931 [-0.058458, -0.021648] | 0.068303 [0.026527, 0.119591] | 11.913910 [10.179236, 13.655751] | 0.646387 [0.592156, 0.700987] | -0.073853 [-0.102644, -0.048876] |
| m4a-128kbps | -0.031438 [-0.034721, -0.028336] | -0.031438 [-0.034721, -0.028336] | -0.028554 [-0.037423, -0.020169] | 0.010933 [0.007374, 0.015068] | 7.986477 [7.679292, 8.311285] | 0.331107 [0.318038, 0.345092] | -0.093520 [-0.111098, -0.077188] |
| mp3-128kbps | -0.015010 [-0.016685, -0.013398] | -0.015010 [-0.016685, -0.013398] | -0.005933 [-0.013922, 0.001324] | 0.008362 [0.004112, 0.013705] | 6.609821 [6.319649, 6.951996] | 0.288940 [0.277417, 0.302577] | -0.049021 [-0.066034, -0.035793] |
| noise-40dB | -0.074317 [-0.090435, -0.061374] | -0.074317 [-0.090435, -0.061374] | -0.021082 [-0.032784, -0.012047] | 0.318734 [0.248133, 0.386973] | 26.631129 [25.488903, 27.567520] | 0.995221 [0.943458, 1.042464] | -0.704625 [-0.887721, -0.541686] |
| shelf-high--1dB | -0.001293 [-0.001619, -0.000987] | -0.001293 [-0.001619, -0.000987] | -0.002855 [-0.005092, -0.000691] | 0.023875 [0.021115, 0.026623] | 3.756673 [3.602540, 3.894771] | 0.130936 [0.126814, 0.134525] | -0.017538 [-0.028587, -0.008853] |
| shelf-high-1dB | -0.001857 [-0.002249, -0.001468] | -0.001857 [-0.002249, -0.001468] | 0.002367 [0.000317, 0.004514] | 0.024453 [0.021675, 0.027192] | 4.049061 [3.965639, 4.135290] | 0.140696 [0.138041, 0.143253] | -0.017996 [-0.029365, -0.009106] |
| shelf-low--1dB | -0.001193 [-0.001503, -0.000914] | -0.001193 [-0.001503, -0.000914] | -0.003072 [-0.007672, 0.000671] | 0.032545 [0.028544, 0.036798] | 3.665963 [3.512972, 3.803397] | 0.134546 [0.128694, 0.140253] | -0.007189 [-0.011938, -0.003905] |
| shelf-low-1dB | -0.002174 [-0.002660, -0.001734] | -0.002174 [-0.002660, -0.001734] | 0.001450 [-0.001916, 0.005514] | 0.031636 [0.027863, 0.035678] | 4.562396 [4.344429, 4.794418] | 0.161929 [0.154341, 0.170065] | -0.009403 [-0.014304, -0.005966] |
| shift-1ms | -0.002040 [-0.002176, -0.001913] | 0.000000 [0.000000, 0.000000] | 0.003162 [-0.007839, 0.016855] | 0.000467 [0.000239, 0.000812] | 1.332919 [1.316261, 1.349341] | 0.147318 [0.144453, 0.149720] | -0.000061 [-0.000125, -0.000014] |
| shift-20ms | -0.362352 [-0.385894, -0.339647] | 0.000000 [0.000000, 0.000000] | -0.002079 [-0.008147, 0.003006] | 0.003717 [0.001564, 0.006401] | 10.878655 [10.561835, 11.199073] | 0.786305 [0.764053, 0.808121] | -0.000027 [-0.000076, -0.000001] |
| shift-5ms | -0.045104 [-0.048149, -0.042245] | 0.000000 [0.000000, 0.000000] | -0.001229 [-0.009446, 0.006688] | 0.003542 [0.001652, 0.006518] | 4.780815 [4.706944, 4.854447] | 0.463776 [0.453900, 0.472241] | -0.000084 [-0.000156, -0.000031] |

Each entry is perturbation minus that source’s clean reference. Positive shifts are zero-padded. Loss after a small shift or gain is a sensitivity finding, not evidence of audible damage. The original Mel-SSIM remains official; lag correction is supplemental. ViSQOLAudio is a codec-oriented comparison metric with known limitations on generative audio. This study can diagnose sensitivity and cross-metric disagreement; it cannot validate Mel-SSIM as a human perceptual scale.
