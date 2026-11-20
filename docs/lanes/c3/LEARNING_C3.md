# Learning C3
Sources below were actually opened on2026-11-20. Reports are claims, not validation. Pending entries stay pending.

## S1 — paired resampling and Monte Carlo uncertainty
Question: what stays paired and what uncertainty comes from finite draws?
Opened [SciPy bootstrap documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) and [Koehler, Brown and Haneuse2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC3337209/).
Understanding: paired resampling uses the same source indices across arms/endpoints. Percentile/basic/BCa differ in interval construction; BCa also corrects bias/acceleration. Re-running a finite bootstrap changes interval quantiles even on identical data. MC error is SD across repeated simulations, distinct from sampling SE of the effect.
Consequence: reproduce the prereg percentile scheme first and quantify endpoint MC variation from repeated runs; do not confuse SciPy's statistic standard_error with MC error of interval endpoints. H5 bootstrap-t follows its explicit null-centered formula. Small-n coverage needs separate sensitivity.

## S2 — multiplicity
Opened [R p.adjust](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html).
Understanding: Holm orders p-values and rejects sequentially; it can control FWER without independence when the input p-values are valid. H5 adds the prereg two-endpoint Bonferroni OR before Holm over six claims.
Consequence: preserve all six including NULL, stable tie order and all twelve endpoints. Approximate bootstrap p-values are not exact randomization p-values. Target-family control does not certify the entire composite WIN decision.

## S3 — NI versus equivalence
Opened [Lakens2017](https://journals.sagepub.com/doi/full/10.1177/1948550617697177).
Understanding: failure to reject zero is compatible with low power. Equivalence requires excluding effects beyond both prespecified bounds; NI addresses one bound.
Consequence: verify the five directional CI inequalities exactly. Keep statistical NULL distinct from equivalence and structural identity.

## S4 — dependence
Opened [Saravanan, Berman and Sober2020](https://arxiv.org/abs/2007.07797).
Understanding: treating nested observations as independent can underestimate uncertainty; the resampling level must reflect the independent sampling units.
Consequence: audit source/song/artist/file identities before any clustered sensitivity. Windows/channels cannot become independent sources. Article demonstrations do not prove a specific SC203 bootstrap is calibrated.

## S5 — metric validity
Opened [ViSQOL official README](https://github.com/google/visqol) and [Gui et al., FAD2024](https://arxiv.org/abs/2311.01616).
Understanding: ViSQOL audio mode expects48kHz, downmixes multichannel audio and uses its audio SVR model; input duration/reference assumptions matter. FAD depends on embedding choice, sample size and reference distribution.
Consequence: independently pin metric packages/configuration and preprocessing for V3. Aggregate FAD cannot be treated as per-source FAD; resampling does not eliminate finite-sample bias. Audiobox correlations/Mel-SSIM validity still need primary-paper table checks.

## S6 — review and reproducibility
Opened [ISMIR reviewer guidelines](https://ismir.net/conferences/reviewer-guidelines/) and [ISMIR reproducible research resources](https://ismir.net/resources/reproducible-research/).
Understanding: scientific soundness, substantial contribution, reusable insight and concrete evidence matter. The site also prohibits AI-generated official peer reviews.
Consequence: RED_TEAM_REVIEW is an internal author-side audit, never a review submitted as an ISMIR reviewer. No claim of independent human review. The2027 deadline remains unverified.

## S7 — repo and infrastructure
Read K1+/scale/heldout/K7 scale prereg, H1–H7 prereg, localisation prereg text and job.py/dispatch_mentor_cpu.py/account_pool.py/kaggle_access.py/dispatch_io.py/live_capacity.py.
Guards to retain: private kernel plus readback/source/image hash; exact-ref reconciliation and ambiguous-save no-retry; commit exact script/manifest; live fully-paginated sessions including QUEUED; GPU quota; max2GPU/5CPU; STOP and50GB; lease reread immediately before write; viewer-only grants with intent/lock/owner-version-member readback; small metadata-only collection, URL redaction, terminal collection; registry append only and lane-only writes.
The original collector mutates manifests and account grant receipts under C1 paths; C3 copies must redirect all writes. Newly onboarded accounts need bootstrap evidence; empty authenticated owner inventory is an infrastructure case to handle explicitly without weakening no-duplicate checks.

## Worktree isolation
Opened [Git sparse-checkout](https://git-scm.com/docs/git-sparse-checkout): set enables worktree-specific configuration. Tested per-worktree scope and C1 file count; proof outputs/lanes/c3/provenance/worktree_setup.json.

## S5 update: task-specific validity and independent FAD
Opened [Audiobox paper v1](https://arxiv.org/html/2502.05139v1), Tables4 and7. PQ-to-GT-PQ Pearson correlation is0.587 on PAM-music and0.887 on AES-Natural music; PQ-to-overall quality is0.464 on PAM-music. These are different targets/distributions, not an SC203 effect threshold or proof of listener preference. For V3 preserve the original weighting/cropping and distinguish PQ from enjoyment.
Opened [Kilgour et al.2019](https://www.isca-archive.org/interspeech_2019/kilgour19_interspeech.pdf), §3.1 and abstract: FAD compares Gaussian embedding statistics over sets. Their0.52 perceptual correlation uses VGGish/artificial distortions and does not transfer numerically to CLAP-512 on64 SC203 sources.
Opened [Mathiasen and Hvilshoj2021](https://arxiv.org/html/2009.14075v2), §2 equations4–5 and small-matrix derivation. Inference from its covariance factorization: for centered row matrices A,B scaled by sqrt(n−1), the cross term equals the nuclear norm of A@B.T. This supports an independent double-precision SVD implementation without C1 code. Validate actual numerical differences on Kaggle; mathematical equivalence does not guarantee the locked1e-9 point tolerance. Never substitute this implementation into C1 gates.

## V3 original installation references
Opened [Audiobox official repository](https://github.com/facebookresearch/audiobox-aesthetics) and [ViSQOL official repository](https://github.com/google/visqol) on2026-11-20.
Question: how to construct an independent metric environment and preserve input semantics?
Audiobox supports pinned package installation and prediction from either file paths or tensors with explicit sample rate; checkpoint location can be supplied. PQ is the Production Quality output among four axes.
ViSQOL audio mode requires48kHz, downmixes multiple channels and uses the audio SVR model; command-line WAV inputs and a pinned source build are supported. Its8–10s guidance makes the existing three-crop whole-clip contract important.
Consequence: V3 must pin source/package/checkpoint, build its own ViSQOL binary remotely, preserve common support and the declared crop/weighting, and compare per-source rows. Installing a library alone is not evidence of parity.

## Third FAD diagnostic
Reopened [Mathiasen and Hvilshoj](https://arxiv.org/html/2009.14075v2) and [SciPy symmetric eigensolver documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.eigh.html). A centered64-sample covariance has rank at most63. The third diagnostic evaluates the covariance formula on its positive sample support; discarded eigenvalues must fit the explicit machine-roundoff guard. This is an independent numerical diagnostic, not a change to statistical tolerance or C1 reference estimator.

## C4 original scalar metric recipe
Opened the original author repository SonicMaster-eval at7d0c654ef916649facc92c375a873b76503566bf (evaluation/extract_kl_ssim_mass.py and utils.py), librosa0.11 mel documentation and scikit-image SSIM documentation. Exact URLs/hashes: outputs/lanes/c3/provenance/c4_original_metric_sources/receipt.json.
The recipe uses normalized dB-mel temporal means for KL, not power spectra; SSIM uses independent image normalization, explicit data_range1 and library defaults. The public loader is float32 mono and pads outer files to30s. C4 uses cropped regions, so initial independent code preserves those regions and explicitly discloses that transport difference. A4's torch/msssim claim is not authority.
Consequence: retain native KL direction/units and separately audit transport. Identical metric names do not imply identical definitions or human validity.
