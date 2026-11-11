# Phase R final: the single registered extension

**Recorded decision branch: CODEC_G2_ALLOWED**. This is the unchanged registered decision on all 100 official-train sources (40 original plus 60 added). Training remains conditional on separately verified F0 data, sigma, runtime, session feasibility and quota. Neither F0 arm has a quality result here.

Original forty-source analysis: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json`, SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`. Combined analysis: `outputs/v16_20261108T162135Z/v22/phase-r-combined-v1/analysis.json`, SHA256 `70148c141a425093bab76c82455b2621a625767047aac293b59f439a57b30bac`. Complete-support audit: `outputs/v16_20261108T162135Z/v22/phase-r-combined-v1/audit.json`, SHA256 `882f597f645c27ec9da39e43d9553d7e561139152da2aa2812e9c8006bd2a583`. All twenty original scorer collections and their seals are retained. Reporting calls no metric or statistical analysis.

## Registered train-only results

100 sources, 4800 common causal records; 1000 source-bootstrap resamples, seed 20261110. Aggregation: equal variant/seed mean, then equal sources. Intervals are the stored 95% source-bootstrap intervals; Holm is the unchanged four-hypothesis family. The additional sources are constrained to existing pure-train cached shards. This cohort is exploratory and does not establish population-wide or listening effects.

| Hypothesis / contrast | Effect [95% CI] | Threshold | Holm adjusted p | Effect met | CI direction | Supported |
| --- | --- | --- | --- | --- | --- | --- |
| H1 / R2 minus R5 | -0.115660 [-0.131657, -0.099676] | -0.1 | 8.327131215723437e-24 | True | True | True |
| H2 / R3 minus R2 | -0.007464 [-0.009846, -0.005422] | -0.02 | 9.549099981875524e-09 | False | True | False |
| H3 / Mean aligned-minus-original R0-R7 | -0.000681 [-0.001264, -0.000150] | 0.02 | 0.9909976277543923 | False | False | False |
| H4 / R4 minus R3 | -0.015044 [-0.017562, -0.012856] | -0.02 | 1.3880275336959625e-23 | False | True | False |

A rejection of zero is distinct from meeting the registered effect threshold. The single extension is complete; proximity to a threshold does not authorize another enlargement.

| Component | Share [95% CI] |
| --- | --- |
| codec | 97.869939% [97.195972, 98.458065] |
| generation | 2.130061% [1.541935, 2.804028] |
| timing | 0.001431% [0.000420, 0.002784] |

These are shares of the registered Mel-SSIM decomposition, not fractions of all information or perceived damage.

| Row | ssim | aligned_ssim | pq | kl_x1000 | lsd | mr_stft | visqol |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R0 | 1.000000 [1.000000, 1.000000] | 1.000000 [1.000000, 1.000000] | 7.895269 [7.809943, 7.971980] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 4.732101 [4.732101, 4.732101] |
| R1 | 1.000000 [1.000000, 1.000000] | 1.000000 [1.000000, 1.000000] | 7.895269 [7.809943, 7.971980] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 4.732101 [4.732101, 4.732101] |
| R2 | 0.657062 [0.647292, 0.667761] | 0.657063 [0.647292, 0.667762] | 7.831824 [7.746249, 7.912876] | 0.331921 [0.297187, 0.370027] | 13.715665 [13.323841, 14.134018] | 0.758520 [0.735999, 0.781350] | 4.030873 [3.995526, 4.065130] |
| R3 | 0.649598 [0.639484, 0.659995] | 0.649603 [0.639487, 0.660004] | 7.853917 [7.772426, 7.930396] | 0.569431 [0.506875, 0.639932] | 15.208974 [14.601539, 15.827455] | 0.864399 [0.829737, 0.898677] | 3.964462 [3.919902, 4.005401] |
| R4 | 0.634554 [0.624678, 0.645171] | 0.634210 [0.624329, 0.644799] | 7.811206 [7.725697, 7.892889] | 1.057171 [0.944424, 1.181675] | 15.695688 [15.129935, 16.253364] | 0.949164 [0.919967, 0.976613] | 3.844345 [3.800981, 3.884305] |
| R5 | 0.772722 [0.759537, 0.784943] | 0.769407 [0.756150, 0.781688] | 7.066701 [6.934529, 7.191191] | 5.320797 [4.793715, 5.894758] | 15.440680 [14.722785, 16.179200] | 1.193576 [1.129940, 1.263762] | 3.821790 [3.752639, 3.883982] |
| R6 | 0.545104 [0.533984, 0.556682] | 0.544036 [0.533067, 0.555702] | 6.938672 [6.789843, 7.080358] | 5.460322 [4.943233, 6.016344] | 19.004205 [18.376359, 19.663550] | 1.384469 [1.319759, 1.455223] | 3.405580 [3.345327, 3.460817] |
| R7 | 0.613988 [0.604483, 0.624232] | 0.613260 [0.603473, 0.623629] | 7.728402 [7.633114, 7.814920] | 0.698932 [0.647298, 0.757634] | 14.203335 [13.810331, 14.606812] | 0.872063 [0.851738, 0.893591] | 3.852643 [3.812092, 3.888901] |

![100-source intervention chain](../../outputs/v16_20261108T162135Z/v22/phase-r-combined-v1/report/chain.svg)

R0 clean ViSQOL 4.732101, R2 Cv 4.030873; R2 minus R0 point difference -0.701229. R7 S ViSQOL 3.852643 versus R5 X 3.821790. These comparisons use the same complete causal support; the point differences are not separately bootstrapped contrasts or human listening conclusions.

Measurement check R6 minus R5: -0.227617 [-0.237813, -0.217359]. Absolute discrepancy from the registered descriptive reference: 0.004183. Diagnosis required: False. The reference is predeclared; no official-test outcome selected the branch.

## Original forty-source supplements

The sensitivity sweep and alternative-codec comparison remain on the original forty sources. Their original sealed analysis is preserved separately and is not presented as 100-source support.

| Codec/representation | Mel-SSIM [95% CI] | ViSQOL [95% CI] |
| --- | --- | --- |
| R2 | 0.652537 [0.635839, 0.668201] | 4.022076 [3.967217, 4.074592] |
| codec:DAC-44k | 0.764138 [0.752492, 0.775227] | 4.200419 [4.149369, 4.247770] |
| codec:EnCodec-48k | 0.780886 [0.770477, 0.791396] | 4.384190 [4.345846, 4.417510] |
| codec:SAME-L | 0.717813 [0.700368, 0.733678] | 4.080818 [4.001656, 4.147694] |

Codec reconstruction is an empirical reference, not a mathematical upper bound on every D(z). Codec replacement is not licensed by this comparison. See METRIC_VALIDITY_FINDINGS.md for original shift/gain/EQ sensitivity, export caveats and the separate listening protocol.

## Separate descriptive train codec cohort

48 official-train sources / 336 variants. Existing sealed descriptive means only. This cohort is distinct from the 100-source causal study and the 64-source fgd-dev baseline cohort.

| Branch | Mel-SSIM | PQ | KL x 1000 | LSD | MR-STFT |
| --- | --- | --- | --- | --- | --- |
| clean | 1.000000000 | 7.870015075 | 0.000000000 | 0.000000000 | 0.000000000 |
| input | 0.764955928 | 6.994416175 | 5.500182484 | 16.159117105 | 1.202753433 |
| vae | 0.532682874 | 6.838327516 | 5.549274103 | 19.497927443 | 1.379518366 |
| sonicmaster | 0.609746026 | 7.707499334 | 0.676536425 | 14.290901344 | 0.875816269 |
| Cv | 0.651871564 | 7.806679447 | 0.334982963 | 13.805098797 | 0.766716838 |

## Separate historical official-test codec table

200 official-test sources / 1,400 variants. Existing sealed descriptive means only. No test value chooses a model, threshold, branch or hyperparameter.

| Branch | Mel-SSIM | PQ | KL x 1000 | LSD | MR-STFT |
| --- | --- | --- | --- | --- | --- |
| clean | 1.000000000 | 7.892645969 | 0.000000000 | 0.000000000 | 0.000000000 |
| input | 0.779303128 | 7.016188383 | 5.191789088 | 14.742049224 | 1.135744655 |
| vae | 0.547498990 | 6.873514511 | 5.316543845 | 18.319757915 | 1.325603897 |
| sonicmaster | 0.611345263 | 7.693821689 | 0.886480526 | 13.980355374 | 0.903031296 |
| Cv | 0.657921085 | 7.808642063 | 0.314239953 | 13.195919133 | 0.733213194 |

Stored descriptive table: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/codec-descriptive.json`, SHA256 `08cf4494ac78c3597f92188961c34a2fc75cb5254bde3c92da55c593e420150e`.

## Conditional continuation

The codec branch permits binding the F0 feasibility experiments for both FGD and no-X DFT. Each must independently pass the unchanged +0.05 Mel-SSIM / positive source CI / non-lower ViSQOL gate; FGD also needs F0.2. No actual training is implied until all launch prerequisites and matched-budget checks pass.

The main method remains FGD unless every v22 V.6 condition is met and recorded. Fresh-test scoring, public resources, merge and publication remain forbidden.
