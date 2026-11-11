# Train-only causal ablation — preregistration v20c

Registered before any ablation result. User design and authorization: CODEX_PROMPT_v20c.md sections 1, 3 and 8. Initial support is 40 of the frozen 48 official-train dev sources, all seven variants, seed 20261110. Metadata-only multilabel stratification removes four sources from each fixed half while minimizing proportional type-coverage error, with seeded hash tie breaks; implementation and manifest are committed before generation. No official-test audio or outcome selects any component. Existing D(E(C)) work on 200 baseline sources remains a separate descriptive table.

Pipeline: SonicMaster commit ab32b2d456e461b6bbc188d666caf2eabefa2f31, seed 0 except declared R3 seeds, Euler 10 except declared side intervention, guidance 1, fp32, Oobleck encode.mode(), pinned run1400 assets and the single Phase B Kaggle runtime. Common evaluation support is 1,320,960 stereo frames at 44,100 Hz. Input to the original encoder remains the original 1,323,000-frame clean/degraded clip. Reference C is its common-support prefix; R1 applies the original PCM16 exporter. Existing hashed V/S/Cv outputs and metric caches are reused. The expressly authorized latent-saving R7 rerender is audited against the existing S WAV before any new PCM16 metric; matching results are reused. No second scientific controller or duplicate completed metric request.

| Row | Intervention | Replication |
|---|---|---|
| R0 | Clean C reference | one/source |
| R1 | C cut to 1,320,960 frames, PCM16 export | one/source |
| R2 | D(E(C)), reuse existing CPU output | one/source |
| R3 | SonicMaster(C, empty prompt) | seeds 0, 1, 2/source |
| R4 | SonicMaster(C, each variant's prompt) | seven/source, seed 0 |
| R5 | X | seven/source |
| R6 | V = D(E(X)), reuse | seven/source |
| R7 | S = SonicMaster(X, correct prompt), reuse | seven/source |

Side interventions: R3 Euler 25 seed 0; float versus clamped PCM16 for R3 (all three seeds) and R7; original and lag-corrected SSIM for every row. Lag is the best stereo-summed cross-correlation integer within ±2,048 samples, one lag shared by L/R; compare overlapping samples only and report the retained length. This predeclared lag estimator matches the existing descriptive codec implementation. It does not replace the official metric. Save E(C), E(X) and generated latents for R3/R7; report L2, normalized L2 and cosine distances to E(C), with D(z-hat) versus C and R2 versus C. Latent closeness alone is diagnostic, not proof of a universal decoder bound.

H1: SSIM(R2) − SSIM(R5) <= −0.10 and CI excludes zero. H2: SSIM(R3) − SSIM(R2) <= −0.02 and upper CI < 0. H3: lag correction raises SSIM by >= 0.02. H4: SSIM(R4) − SSIM(R3) <= −0.02. Use 1,000 paired source bootstrap draws, seed 20261110, 95% percentile CIs, all variants/seeds retained within source; average variants/seeds within each row/source before contrasting. H3's predeclared primary is the equal-row average correction over R0–R7, with every individual row also shown. Report one-sided source t p-values against zero and Holm over H1–H4; do not turn a nonsignificant result into evidence of no effect. Report effect-threshold and Holm conditions separately.

Decision tree, unchanged: codec share (R0−R2)/(R0−R3) >= 70% identifies the codec branch and permits M1 G2/G3; generation share (R2−R3)/(R0−R3) >= 50% identifies the sampling branch, requiring a design-only partially noised E(X)/SDEdit proposal and user review before G2. Timing that explains most of the drop requires restating the earlier SSIM interpretation. Quantify timing share from the R3 aligned gain divided by R0−R3, alongside each row; >50% flags timing dominance. If timing dominates, shares are nonestimable, or no branch clears its threshold, report and wait before G2. Bootstrap component shares without clipping; nonpositive denominators remain NA. These measured reconstruction deficits do not establish an upper bound on every possible decoder output.

Measurement/extension rules: report the train R6−R5 drop against the already published run1400 V−X pattern (−0.2318); an absolute discrepancy >0.05 pauses interpretation for measurement diagnosis, never method tuning on test. If any H1–H4 point effect is within ±0.01 of its threshold, extend once to approximately 100 official-train sources, preserve the initial data and use the same design. Never silently enlarge M1 dev-1/dev-2.

Metrics: original KL×1000, mel-SSIM, PQ, LSD, MR-STFT and the relevant target attributes; all rows compared against C. ViSQOL audio mode uses its pinned 48 kHz model on resampled mono input; report Spearman correlations of mel-SSIM with ViSQOL, LSD, MR-STFT and PQ over all rows/samples and for each row pair, with sign orientation explicit. Missing or constant metrics remain NA. Controlled sensitivity on all 40 clean sources: positive delays 1/5/20 ms (zero padding, no wrap), gain ±1/±3 dB, MP3/AAC 128 kbps, low/high shelves ±1 dB (fixed 200 Hz / 4 kHz, slope 1), deterministic white noise at 40 dB SNR. Report float and PCM16 clipping where relevant; do not assume these perturbations are inaudible or infer human judgments from correlation alone.

Codec comparison, descriptive only: public pinned DAC 44.1 kHz (each channel independently), stereo EnCodec 48 kHz at 24 kbps (resample back), Stable Audio Open R2, and GenAE/SAME-L only if verifiable public weights exist. Record any unavailable model. M/S robustness uses M=(L+R)/2, S=(L−R)/2, same Oobleck encode.mode(), then L=M+S/R=M−S before the standard export. The comparator codec is never substituted into SonicMaster. Record revisions/checkpoint hashes and supplementary package pins before evaluating real clips.

References supplied by the user (full-text verification and weight availability are recorded before citing paper-specific claims): Stable Audio Open, Evans et al., arXiv 2407.14358; GenAE, Casebeer et al., arXiv 2602.15749; End-to-End Historical Music Restoration in Latent Space, Cho et al., arXiv 2610.00607; Audio Editing with Non-Rigid Text Prompts, Paissan et al., arXiv 2310.12858; What You Hear Is What You See, Namgyal et al., arXiv 2305.11582; ViSQOLAudio, Sloan/Harte et al. M1 boundaries: ITO-Master 2506.16889, ST-ITO 2410.21233, DeepAFx-ST 2207.08759, LLM2Fx-Tools 2512.01559, LOUDAR 2608.01972, Black-box DRC inversion 2607.19645, dasp-pytorch. Repository context: C_ORACLE_FIDELITY_DIAGNOSTIC.md and RMS_LEVEL_NOTE_v19.md. Literature motivates interventions; it supplies no outcome for this study.

Results pending. Final additions to this same report: R0–R7 original/aligned table and chain figure, latent test, H1–H4 with Holm, component shares/CIs and decision branch, codec comparisons; METRIC_VALIDITY.md holds the validity/sensitivity report. G2 remains closed until this decision is recorded. Fresh-test G4 remains unauthorized.

Before M/S scoring: use the supplemental CPU M/S renders for the primary representation comparison with existing CPU R2; retain GPU M/S as R2-MS-GPU, a separate descriptive device check. This isolates representation from device differences; all forty sources, VAE mode, weights and export stay fixed.

Full-text literature verification completed 2026-11-10 (versions and downloaded-text digests in `outputs/v16_20261108T162135Z/v20c/literature-verification.json`):

- [Stable Audio Open v2](https://arxiv.org/html/2407.14358v2), Evans et al., sections 2.1/5.2 and Table 4: the continuous VAE has 64 channels at 21.5 Hz; on instrumental Song Describer, SAO SI-SDR/mel distance is 6.28 dB/0.77, versus DAC 11.30/0.53. The authors warn that different latent rates and discrete/continuous codecs are not strictly comparable. These observations motivate R2 and descriptive codec comparisons, rather than predicting our results or proving a universal decoder bound.
- [A Generative-First Neural Audio Autoencoder v1](https://arxiv.org/html/2602.15749v1), Casebeer et al., sections 3.3/4.3 and Table 1: reported SAO mel L1 is 0.6863 for L/R and 0.7506 for M/S. Their evaluation uses bfloat16 and notes numerical differences with float32. This motivates our matched-device fp32 representation intervention; the published magnitudes cannot be transplanted to our metric/runtime. No matching public GenAE weights were verified; the pinned public SAME-L alternative is included.
- [End-to-End Historical Music Restoration in Latent Space v1](https://arxiv.org/html/2610.00607v1), Cho et al., Table 2 and sections 3.1/4: SAME-L was selected after reconstruction comparisons; the authors discuss quality/preservation tradeoffs and possible hallucination. The domain is historical orchestral music and the codec table uses Mel-MSE, so it supports the question, not a numeric conclusion about SonicMaster Mel-SSIM.
- [Audio Editing with Non-Rigid Text Prompts v3](https://arxiv.org/html/2310.12858v3), Paissan et al., sections 2/3/4: interpolation strength and diffusion timesteps trade input faithfulness for text adherence. Their own method includes fine-tuning; v20c performs none. Only the design-only SDEdit initialization branch is motivated here.
- [What you hear is what you see v2](https://arxiv.org/html/2305.11582v2), Namgyal et al., sections 4/5: image metrics on spectrograms show promising but degradation-dependent correlations, with weak evidence for some distortion types. Their sampling rate, spectrogram recipe, short music dataset and human-rating setup differ from ours. This does not validate the locked SonicMaster Mel-SSIM for restoration and motivates the sensitivity/metric-validity study.
- [ViSQOL v3 v1](https://arxiv.org/html/2004.09584v1), Chinen et al., sections II–IV: audio mode builds on the ViSQOLAudio low-bitrate codec studies by Hines/Harte and Sloan et al.; sample-level alignment and silence thresholds address known failures. The paper recommends active 3–10-second segments, motivating the fixed three disjoint crops covering our support. It explicitly warns about generative outputs and out-of-distribution absolute MOS. ViSQOL is a comparison metric, not human ground truth. This full text, including references to the original ViSQOLAudio studies, was read; no separate full-text claim is made for those older papers.

M1 references and full-text scope for ITO-Master/LOUDAR are recorded in `NOVELTY_M1.md`. No new scientific outcomes or trained model are introduced by this literature verification.

Implementation observation from stored hashes, before group analysis (2026-11-10 13:35Z): all forty sources have identical R3 latent-array and PCM16 hashes for seed arguments 0/1/2. The pinned inference_flow sets those seeds but starts the Euler update from the supplied mode latent; its random latent initialization is commented out. Thus these are deterministic repeated conditions, not three independent stochastic samples. Retain all registered rows and the source-cluster analysis. No model, render or metric was rerun, and no hypothesis or threshold changed. Evidence: `outputs/v16_20261108T162135Z/v20c/r3-seed-metadata.json`. Float WAV file hashes differ; payload identity has not been inferred from file hashes.

<!-- v20c generated results -->
Sealed result: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json`, SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`. 40 train sources; 2600 records; 1000 paired source resamples, seed 20261110. Rows average variants/seeds within source, then weight sources equally. All metric tables below use the pinned Kaggle CPU evaluator.


### Recorded causal results

| Row | ssim | aligned_ssim | pq | kl_x1000 | lsd | mr_stft | visqol |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R0 | 1.000000 [1.000000, 1.000000] | 1.000000 [1.000000, 1.000000] | 7.877161 [7.706950, 8.013569] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 4.732101 [4.732101, 4.732101] |
| R1 | 1.000000 [1.000000, 1.000000] | 1.000000 [1.000000, 1.000000] | 7.877161 [7.706950, 8.013569] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 4.732101 [4.732101, 4.732101] |
| R2 | 0.652537 [0.635839, 0.668201] | 0.652539 [0.635842, 0.668204] | 7.829362 [7.684443, 7.961741] | 0.339626 [0.284835, 0.397518] | 13.843851 [13.242421, 14.470894] | 0.766843 [0.732111, 0.800427] | 4.022076 [3.967217, 4.074592] |
| R3 | 0.643656 [0.626058, 0.658983] | 0.643662 [0.626062, 0.658986] | 7.837547 [7.692561, 7.965062] | 0.603641 [0.490523, 0.715092] | 15.443041 [14.566392, 16.436678] | 0.871028 [0.819440, 0.927476] | 3.930169 [3.853685, 4.004236] |
| R4 | 0.629605 [0.612902, 0.644295] | 0.629612 [0.612913, 0.644305] | 7.787247 [7.637148, 7.926000] | 1.030984 [0.873352, 1.189746] | 16.186945 [15.328171, 17.067557] | 0.965114 [0.920148, 1.008752] | 3.837234 [3.768775, 3.904408] |
| R5 | 0.761023 [0.739517, 0.782370] | 0.755340 [0.733128, 0.776719] | 7.006118 [6.784190, 7.213348] | 5.363496 [4.698100, 6.075503] | 16.161742 [14.986717, 17.553299] | 1.204166 [1.108073, 1.309484] | 3.823718 [3.725348, 3.922658] |
| R6 | 0.532584 [0.516668, 0.547752] | 0.530638 [0.514912, 0.546087] | 6.875557 [6.632381, 7.108568] | 5.472839 [4.871410, 6.146823] | 19.475963 [18.411137, 20.671182] | 1.376563 [1.288511, 1.469872] | 3.394876 [3.316533, 3.474212] |
| R7 | 0.609379 [0.593369, 0.623938] | 0.608342 [0.592552, 0.623086] | 7.734685 [7.577143, 7.883005] | 0.691269 [0.606035, 0.777781] | 14.358053 [13.777455, 14.918537] | 0.878745 [0.847151, 0.909984] | 3.854195 [3.801862, 3.905386] |

![Intervention chain](../../outputs/v16_20261108T162135Z/v21/phase-r-final-v1/figures/chain.svg)

### Hypotheses and decision

| Hypothesis | Effect [95% CI] | Threshold | Holm adjusted p | Effect threshold met | CI excludes zero | Supported | Extension band |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | -0.108486 [-0.139615, -0.079678] | -0.1 | 2.638534089554765e-08 | True | True | True | True |
| H2 | -0.008881 [-0.014569, -0.004740] | -0.02 | 0.0011559185707231475 | False | True | False | False |
| H3 | -0.001081 [-0.002086, -0.000226] | 0.02 | 0.9853222854774685 | False | False | False | False |
| H4 | -0.014051 [-0.017374, -0.009982] | -0.02 | 1.2563304589091634e-08 | False | True | False | True |

| Component | Share [95% CI] |
| --- | --- |
| codec | 97.507800% [95.925999, 98.668224] |
| generation | 2.492200% [1.331776, 4.074001] |
| timing | 0.001666% [0.000384, 0.003356] |

Decision branch: **REGISTERED_EXTENSION_REQUIRED**. M1 G2 authorized by this result: **False**. Complete the registered measurement diagnosis/extension where required; otherwise report and wait for the user before G2.

Train R6−R5: -0.228438 [-0.246695, -0.211106]; discrepancy from the predeclared descriptive baseline pattern: 0.003362. Measurement diagnosis required: False. Registered extension required: True.

### Latents and side interventions

| Generated row | Distance | Estimate [95% CI] |
| --- | --- | --- |
| R3 | z_vs_ec_l2 | 16.745290 [13.909687, 20.545692] |
| R3 | z_vs_ec_relative_l2 | 0.075936 [0.063062, 0.092683] |
| R3 | z_vs_ec_cosine_distance | 0.003533 [0.001916, 0.006012] |
| R3-steps25 | z_vs_ec_l2 | 18.058023 [15.329112, 21.684484] |
| R3-steps25 | z_vs_ec_relative_l2 | 0.081800 [0.069688, 0.097532] |
| R3-steps25 | z_vs_ec_cosine_distance | 0.003526 [0.001994, 0.005929] |
| R7 | z_vs_ec_l2 | 115.376840 [108.855851, 122.442525] |
| R7 | ex_vs_ec_l2 | 165.025136 [156.646595, 173.750685] |
| R7 | generated_minus_input_l2 | -49.648296 [-52.946292, -46.635922] |
| R7 | z_vs_ec_relative_l2 | 0.523520 [0.494831, 0.552009] |
| R7 | ex_vs_ec_relative_l2 | 0.748976 [0.714845, 0.784414] |
| R7 | generated_minus_input_relative_l2 | -0.225456 [-0.239833, -0.212876] |
| R7 | z_vs_ec_cosine_distance | 0.176720 [0.161741, 0.191507] |
| R7 | ex_vs_ec_cosine_distance | 0.344803 [0.319569, 0.370984] |
| R7 | generated_minus_input_cosine_distance | -0.168083 [-0.183346, -0.154482] |

Distances and reconstruction losses diagnose this pipeline; they do not prove a universal decoder bound. No numerical closeness threshold was registered, so distances are reported without inventing a new pass/fail gate.

| Contrast | Mel-SSIM delta [95% CI] |
| --- | --- |
| R3-steps25-minus-R3 | -0.000526 [-0.000911, -0.000145] |
| R2-MS-minus-R2 | 0.011651 [0.008473, 0.014840] |
| R2-MS-GPU-minus-R2-MS | -0.000000 [-0.000000, 0.000000] |

| Float minus PCM16 | Metric | Delta [95% CI] |
| --- | --- | --- |
| R3 | ssim | 0.003790 [0.002020, 0.005917] |
| R3 | kl_x1000 | -0.027171 [-0.063821, -0.000988] |
| R3 | pq | 0.001799 [0.000827, 0.002895] |
| R3 | lsd | -0.448935 [-0.877430, -0.034159] |
| R3 | mr_stft | -0.004886 [-0.022018, 0.012726] |
| R3 | visqol | 0.002195 [-0.000955, 0.005488] |
| R3 | aligned_ssim | 0.003790 [0.002020, 0.005917] |
| R7 | ssim | 0.000904 [0.000444, 0.001450] |
| R7 | kl_x1000 | -0.006768 [-0.014571, -0.000890] |
| R7 | pq | 0.000975 [0.000311, 0.002059] |
| R7 | lsd | 0.126246 [-0.077560, 0.351390] |
| R7 | mr_stft | 0.013959 [0.003846, 0.025781] |
| R7 | visqol | -0.000237 [-0.000974, 0.000404] |
| R7 | aligned_ssim | 0.000906 [0.000447, 0.001451] |
| R3-steps25 | ssim | 0.004364 [0.002451, 0.006679] |
| R3-steps25 | kl_x1000 | -0.031977 [-0.072299, -0.002440] |
| R3-steps25 | pq | 0.002294 [0.001095, 0.003603] |
| R3-steps25 | lsd | -0.573176 [-1.021594, -0.130509] |
| R3-steps25 | mr_stft | -0.008958 [-0.026579, 0.009085] |
| R3-steps25 | visqol | 0.003102 [-0.000006, 0.006570] |
| R3-steps25 | aligned_ssim | 0.004364 [0.002451, 0.006680] |

R7 original/rerender PCM16 mismatches: 0; export-only interpretation valid: True. If mismatches exist, the float contrast includes rerender variation; original sealed S scores remain authoritative.

### Descriptive codec comparison

| Codec/representation | ssim | aligned_ssim | pq | kl_x1000 | lsd | mr_stft | visqol |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R2 | 0.652537 [0.635839, 0.668201] | 0.652539 [0.635842, 0.668204] | 7.829362 [7.684443, 7.961741] | 0.339626 [0.284835, 0.397518] | 13.843851 [13.242421, 14.470894] | 0.766843 [0.732111, 0.800427] | 4.022076 [3.967217, 4.074592] |
| R2-MS | 0.664187 [0.648054, 0.679564] | 0.664187 [0.648054, 0.679564] | 7.749840 [7.553800, 7.914199] | 0.307789 [0.270909, 0.342830] | 13.898000 [13.303344, 14.486655] | 0.757980 [0.725555, 0.790830] | 4.107333 [4.056507, 4.155073] |
| R2-MS-GPU | 0.664187 [0.648054, 0.679564] | 0.664187 [0.648054, 0.679564] | 7.749840 [7.553799, 7.914199] | 0.307781 [0.270908, 0.342826] | 13.898099 [13.303563, 14.486793] | 0.757983 [0.725566, 0.790831] | 4.107331 [4.056502, 4.155074] |
| codec:DAC-44k | 0.764138 [0.752492, 0.775227] | 0.764138 [0.752492, 0.775227] | 7.810052 [7.652333, 7.939398] | 0.264995 [0.230568, 0.297472] | 11.389573 [11.079978, 11.698998] | 0.587561 [0.570258, 0.604454] | 4.200419 [4.149369, 4.247770] |
| codec:EnCodec-48k | 0.780886 [0.770477, 0.791396] | 0.780886 [0.770477, 0.791396] | 7.869305 [7.714060, 7.996889] | 0.269625 [0.217727, 0.319923] | 13.097404 [12.699876, 13.489401] | 0.645086 [0.625076, 0.665194] | 4.384190 [4.345846, 4.417510] |
| codec:SAME-L | 0.717813 [0.700368, 0.733678] | 0.717813 [0.700368, 0.733678] | 7.881253 [7.710991, 8.015961] | 0.271358 [0.215663, 0.333922] | 21.303736 [20.524209, 22.046707] | 1.030762 [0.996351, 1.063589] | 4.080818 [4.001656, 4.147694] |

DAC channels are encoded independently; EnCodec uses the registered stereo bandwidth and resampling. R2 and primary R2-MS use CPU generation; R2-MS-GPU and public codecs use GPU generation. Evaluator metrics are CPU throughout. GenAE public weights were not verified; SAME-L uses the pinned public release. These reconstruction scores compare the tested codecs and do not prove a universal ceiling on all decoder outputs.

### Metric validity

See METRIC_VALIDITY.md and the sealed analysis for all correlations and controlled-sensitivity results. Neither cross-metric agreement nor ViSQOL establishes perceived quality without listening evidence.
