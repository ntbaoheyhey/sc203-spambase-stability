# B1: transferring an estimated edit around a frozen codec

Status: method specification, not an efficacy result. This section describes the fixed experiment registered at `11b652c`, with common-support handling at `1acbc21`. The original alignment and external evaluator checks remain failed. The user-authorized KL/PQ/lag amendment is active: all branches use the pinned canonical scorer and unchanged audio timing, with the original discrepancies disclosed. Fixed scoring and validation selection are in progress; no complete scientific verdict is available.

Let x be degraded stereo audio, c its clean reference, E and D the frozen SonicMaster autoencoder, and s the SonicMaster restoration. We form v = D(mode(E(x))) using the same deterministic posterior-mode path used to condition SonicMaster. The clean reference is used for evaluation only. Neither the B1 transform nor an alignment operation may use c.

The checked autoencoder is Stable Audio Open's AutoencoderOobleck: 64 continuous latent channels at 44,100/2,048 = 21.5332 frames/s. Run1400's x and c contain 1,323,000 audio frames, while v and s contain 1,320,960. The registered comparison support is the common prefix of 1,320,960 frames. This is explicit truncation, not resampling, time warping, or evidence that phase is aligned. All original files are retained.

## Fixed transforms

Write X, V and S for the per-channel complex STFTs, with periodic Hann window length 2,048, hop 512, centred analysis and constant-zero boundary padding at 44.1 kHz. Within each channel/file let epsilon = max(10^-8 max|V|, float64 tiny), and

    R = clip(|S| / max(|V|, epsilon), 1/30, 30).
    B1-0 spectrum = X R.
    B1-C spectrum = X R exp(i(arg S - arg V)).

Both spectra are inverted using the same window/hop and trimmed to the common support. B1-0 retains input phase; B1-C also transfers the relative phase of s and v. Both process L/R separately without changing their time origins. Outputs are clamped to [-1,1] and exported as PCM16, as in run1400; the fraction outside range before clamping is recorded. No metric-time loudness matching is applied.

The epsilon and ratio bounds stabilize division but do not make unsupported bins informative. If V = S = 0 in a bin, the registered expression returns the lower ratio bound, not an identity mask. This limitation must be retained, not silently replaced after seeing results. An arbitrary desired STFT may also be inconsistent: the STFT of the rendered waveform need not equal the specified spectrum. Therefore all evaluation uses rendered audio, including export quantization and clipping.

## What must be true for cancellation

As an illustrative, unverified local model, suppose |V| = A_v |X| and |S| = A_s G |X|, where G is the intended magnitude edit and A_v, A_s describe codec distortion at that bin. Away from floors and clamp limits, B1-0 requests magnitude G|X| A_s/A_v. Cancellation requires A_s/A_v to be close to one. A codec shared by both paths does not establish this equality, because the restored latent can differ substantially from E(x). The observed similarity of s and v motivates the test but cannot prove the cancellation model.

For B1-C the corresponding assumption must hold for complex distortion, including phase. EQ itself can change phase without an inserted delay; reverb, clipping, stereo edits and generated transients can violate a multiplicative description. Large ratio fluctuations, near-zero denominators and inconsistent framewise changes are additional failure modes. We report floor/clamp occupancy and timing diagnostics with the complete results under the authorized amended protocol.

The additive control s + (x-v) relies on a different approximation: v = x + e_v and s = t + e_s imply output t + (e_s-e_v). Neither additive nor multiplicative cancellation is guaranteed. A measured gain over additive compensation, together with preserved target attributes, is necessary to distinguish the proposed mechanism from merely returning toward x.

## Evaluation contract

Run1400 comprises 200 official-test sources with seven variants each. Fixed comparators are x, v, s, 0.5x+0.5s, 0.1x+0.9s, s+0.25(x-v) and s+(x-v). A per-sample best-of {x,s,B1-0,B1-C} by clean-reference mel-SSIM is an oracle upper bound, never a deployable method or a selection procedure.

The seven success criteria in `docs/v16/PREREG_v16_B1.md` remain authoritative: positive source-bootstrap SSIM improvement over s; PQ point drop no worse than 0.10; KL no more than 1.05 times s; CI-supported fidelity above both x and the half blend; every registered degradation breakdown; mean/per-attribute normalized target worsening no more than 0.02/0.05 at the registered sample/source minimums; and improvement over residual lambda=1 on SSIM or the target guard without losing on the other. Holm correction covers the registered family; it does not turn exploratory subsets into confirmatory claims.

Any alpha, smoothing, clamp, router or learned checkpoint is selected using official validation, with source-separated folds and a committed frozen selection before one test evaluation. The 474-source Mac cohort is also official test, including its earlier internal train/val labels, so it cannot supply selection data. The current validation cache has 72 examples from 64 distinct official-validation sources, including eight added variants. It covers 12 labels restricted to EQ/Dynamics; the extension includes some combined degradations. Unseen or ambiguous labels retain S under the fixed routing rule. Unsupported routes have no evidence for improvement. P1-full is descriptive/exploratory.

The fixed transfer passed 63/63 synthetic controls. Real fixed-test scores and validation trials are accumulating, but complete-cohort analysis, a frozen selected configuration and a superiority verdict remain pending. A B1-0 listening kit has passed technical QA; no human listening sessions are recorded. The original timing flags are 387/1,400, above the 14-file limit; the 50-sample external audit has 139 KL and 4 PQ mismatches. The amendment retains these failures, all samples, every comparator and all seven criteria. Neither a partial run nor an implementation check establishes a scientific negative or positive result.

Evidence: `docs/v16/PREREG_v16_B1.md`, `PREREG_v16_B1_SUPPORT_AMENDMENT.md`, `B1_STEP0_CHECKS.md`; `scripts/v16/b1_transfer.py`; `outputs/v16_20261108T162135Z/b1-synthetic-controls/result.json` and `vae-mode-check/result.json`. Closest precedents and claim limits are in `RELATED_WORK.md`.

Execution-status evidence: `docs/v16/GATE_AMENDMENT_AUTHORIZED.md`, `WS5_SELECTED_TEST_EXECUTION.md`, `VALIDATION_GENERATION.md`, `listening_kit/delivery-qa.json`; the current process/count checkpoint is `docs/v16/HANDOFF_v16.md`. Historical preregistration and proposal documents remain unchanged.
