# Red-team assessment of FGD

Written from literature and the already-sealed descriptive train dev-2 result on 2026-11-10. This is a prospective critique. Forty-source Phase R/H1–H4, full-support R0/R2 ViSQOL and sensitivity results are pending; no partial-group statistics are computed. References and evidence levels are in RESEARCH_ALTERNATIVES.md, all accessed 2026-11-10.

## Does a Mel-SSIM deficit imply audible damage?

Verified local evidence: dev-2 clean-codec Mel-SSIM is about 0.644 while its PQ is 7.782 against clean 7.789, in `outputs/v16_20261108T162135Z/v20b/codec-score-dev-2/collected/codec/result.json`. That disagreement makes metric sensitivity a serious hypothesis, not an established artifact. Zero measured bulk lag rules out the tested global-shift explanation; it does not exclude local time/phase structure, gain sensitivity, channel effects or frequency-dependent changes.

The full Phase R report must distinguish: (1) codec-caused changes in the chosen objective, (2) perceptual impact, and (3) the utility of bypassing the codec. Compare paired R0/R2 ViSQOL and Mel-SSIM on identical full source support; report uncertainty and all registered timing/gain/EQ sensitivities. Spearman agreement is not a listening test. If Mel-SSIM falls but ViSQOL does not, narrow the claim to metric-sensitive fidelity; never rename that as universal perceptual damage. Better music autoencoder papers use different objectives and representations [S7–S11]; their reported superiority does not resolve this dataset's validity question.

Cv = D(E(C)) is a measured reconstruction point. It is not sup_z quality(D(z), C). The approximately 0.037 difference between Cv and S is therefore a descriptive gap, not a proved maximum gain from latent refinement. The full forty-source interpretation must explicitly correct any stronger reading of the initial prompt.

## Can FGD copy X and undo restoration?

Yes, as a mechanism-level risk (assumption). A skip path can preserve timing while also restoring clipping, unwanted EQ, reverberation or noise. The target must always be C. The frozen base decoder and zero-initialized residual create a controlled starting point, but do not constrain the trained adapter to be safe. A prompt-only scalar gate cannot detect unexpected corruption when the text is unchanged.

Keep the required X=C, matched-RMS white-noise and w=0 checks. Train the reliability behavior on fgd-train (including declared input ablations), then evaluate it once on fgd-dev; do not use dev to tune a repair. Compare per-family restoration attributes, all 19 specific degradation types, PQ/KL/FAD and loudness-normalized dynamics. Track adapter residual energy and the fraction of output explained by X as diagnostics, without optimizing their thresholds from dev outcomes. A no-X adapter and a simple band-fusion baseline separate useful input evidence from extra decoder capacity.

F0's perturbed E(C) is optimistic relative to real predicted latents: Gaussian noise may miss structured generation error. Estimate perturbation scale on committed train latent receipts only; do not use select/dev/test outcomes to set it. A successful oracle gate is feasibility, not proof that F1 will pass. Failure parks FGD training and leaves analysis/baselines/reporting active under section 5e.

## Likely reviewer objections and falsifiers

| Objection | Required response / evidence |
|---|---|
| “This is StableSR/PGSR for audio.” | Credit CFW/zero-init multiscale decoder conditioning [S2,S3]. Claim, at most, the measured restoration bottleneck plus a degradation-aware audio adaptation and stringent counterfactual evaluation. No first-ever feature-injection claim. |
| “Audio already has gated codec adapters.” | Explicitly compare PIRA's pitch-conditioned latent correction [S4] and Music2Latent's latent-derived cross connections [S10]. Show where the independent degraded waveform enters this decoder. |
| “Mel-SSIM is gamed by copying the input.” | Keep C as the sole target, test useless-X and no-gate controls, and require the independent perceptual/attribute gates. Report failures by degradation, not only a mean. |
| “A new codec or ordinary decoder fine-tuning is enough.” | Use the already-owned SAME-L/DAC/EnCodec rows and a budget-matched no-X adaptation when authorized. A codec swap's latent mismatch must be measured, not assumed away. |
| “Forty sources and 280 variants exaggerate precision.” | Bootstrap whole source clusters. R3's three identical latent/PCM hashes are deterministic repetitions, not independent trials; preserve registration without pseudo-replication. |
| “The direction was chosen from test.” | Record train/select boundaries; separate run1400 descriptive tables; source-disjoint manifests and committed configuration precede audio/training. |
| “Cheap F0 passed but practical training is unproved.” | Report F0 and F1 as separate gates, total per-account cost, all attempted configurations and missing results. No fabricated F1 table. |

Current decision: finish Phase R and the conditional F0 experiment. Neither published image results nor the small descriptive dev-2 table justifies launching FGD before its branch opens. There is no verified evidence yet that an alternative dominates; no main-direction switch is made.

## 2026-11-11T01:09:23.131875+00:00 — sealed forty-source evidence update

Verified local evidence: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json` (SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`), accessed 2026-11-11; original 40-source audit PASS. The completed initial cohort supersedes the earlier pending-result wording; the registered 100-source extension remains unfinished. No test result, new metric request, or repeated statistical analysis was used.

Full-train Mel-SSIM: X=0.761023, V=0.532584, S=0.609379, Cv=0.652537. The earlier dev-2 ordering is confirmed. R0 ViSQOL=4.732101 and R2=4.022076 (difference -0.710025). Therefore the codec deficit is also present in this perceptual proxy; a claim that the loss is only an image-metric artifact is unsupported. This still does not establish human audibility or a universal decoder bound.

The controls also expose a specific validity limitation: a 20 ms shift changes Mel-SSIM by -0.362352, while its ViSQOL change is -0.00002745 and aligned Mel-SSIM change is zero. This sensitivity cannot explain the observed codec result by itself: the registered timing share is 0.00001666 and the codec aligned score differs negligibly. Distinguish a measured metric weakness from an explanation of this particular deficit.

The codec share point estimate is 97.508%, but the registered branch is still **REGISTERED_EXTENSION_REQUIRED**, because H1/H4 trigger the predeclared boundary extension. A large share does not bypass that rule. H1 meets both its effect threshold and Holm condition; H2 and H4 reject zero but miss their registered effect thresholds, and H3 is unsupported. This distinction belongs in the paper and prevents overclaiming generator/prompt effects. FGD training remains parked until complete extended support is audited.
