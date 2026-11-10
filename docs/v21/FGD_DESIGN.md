# FGD decoder adapter — preparation v1

Prepared 2026-11-10 under section 5e. The scoped novelty review is complete; no identical audio method was found in its reviewed sources. This is an implementation/design checkpoint, **not an open Phase R gate, F0 result, or F2 freeze**. No real-audio training or new metric computation occurred here.

## Intervention and precedents

For each frozen Oobleck decoder upsampling block, compute its output F_d, pool the degraded waveform X to that temporal resolution, and encode it with a small convolutional network. A projection of F_d supplies local decoder context. Concatenate the two representations, mix them, and apply a zero-initialized output convolution:

`F_m = F_d + w * g(prompt) * A_m(X, F_d)`.

The encoder, DiT and base waveform decoder are frozen. Gradients still traverse frozen decoder operations so earlier injected residuals can learn; wrapping the whole decoder in no_grad during training would be incorrect. X is a conditioning input only. C is always the target.

StableSR [2305.07015](https://arxiv.org/html/2305.07015v4), §3.2, establishes controllable feature wrapping; PGSR [2608.09133](https://arxiv.org/html/2608.09133v2), §3.2, is the closest precedent for multiscale input features entering a frozen decoder through zero initialization. Neither architectural ingredient is claimed as new. LatentFlowSR [2604.09188](https://arxiv.org/html/2604.09188v2), §II-B/IV-E, motivates noisy-latent training and the separately evaluated low-frequency replacement baseline. DiTSE [2504.09381](https://arxiv.org/html/2504.09381v2), §2, conditions latent generation; Stable Audio Open [2407.14358](https://arxiv.org/html/2407.14358v2), §2.1, supplies the waveform codec background. These specific claims were verified in full text on 2026-11-10; source receipts and additional audio comparisons are in RESEARCH_ALTERNATIVES.md and FGD_NOVELTY.md.

## Implemented contract

`src/sonic_panel/fgd.py` wraps the existing OobleckDecoder without installing hooks. It injects after all five upsampling blocks (output channels 1024, 512, 256, 128, 128). Each scale has a 32-channel waveform representation, a 32-channel decoder projection, a mixing convolution, and a zero-initialized 1x1 output convolution. Total trainable parameters: **182,099**, including 19 gate logits; frozen decoder parameters: **78,122,626**. These are measured counts from the pinned checkpoint, not estimates.

The scalar control w is finite and lies in [0,1]. `w=0` immediately calls the unchanged decoder, even after adapter weights become nonzero. All unknown prompts also take the base path. The active path requires matching batch, device, dtype and exact padded decode length. No implicit time shift, gain normalization, waveform clipping or resampling is inserted. Decoder weights stay in evaluation mode when the adapter is trained. Checkpoints can save the adapter/gate state separately from the hash-pinned base.

The waveform path uses adaptive average pooling at intermediate scales; the final scale retains full waveform length. This is a small preparatory implementation, not evidence of perceptual improvement. Full-length memory/time on a Kaggle T4 remains to be profiled before reservation; CPU unit timing is not used as a GPU cost estimate.

## Fixed prompt routing

`configs/v21/fgd-gate-v1.json` is fixed before training. It is extracted from single-degradation **official-train metadata only**, following verification of all 1,894 metadata files. It contains 140 normalized clauses for the 19 registered types. Unicode NFKC/case folding and word tokenization normalize punctuation; exact clause segmentation permits only the fixed separators “and”, “also”, “then”. No hidden source/degradation label is passed to inference.

All 164,500 official-train prompts parse; 65,919 have ambiguous candidate labels. Ambiguity is real metadata language overlap, not a classification success: retain the union of plausible families and use the minimum of their learned sigmoid gates. Each logit starts at zero, giving 0.5 on a known prompt before training. A fully unknown or partly unrecognized prompt sets the gate to zero. Gate parsing remains independent of outcome values. Future changes require a new version and receipt, not overwriting this table.

A prompt-only gate cannot know that X has been replaced by white noise while the prompt stays unchanged. Therefore zero initialization does not establish the useless-input sanity gate. That requirement is evaluated empirically and remains a possible F0 failure.

## Prospective train recipe and gates

The data seed is 20261111. Manifests must contain 570/64/32 source-disjoint official-train sources for train/dev/select, each with all seven variants and coverage of all 19 types; exclude every previously recorded cohort. Commit the metadata audit and HF revision/LFS provenance manifest before any audio retrieval. Prefer verified shard retrieval inside Kaggle. No new validation/test audio or unverified cached-asset shortcut is permitted.

The initial recipe proposed for the later F0 bundle is AdamW (learning rate 1e-4, betas 0.9/0.999, weight decay 1e-4), float32, batch 4, 64 latent-frame windows aligned to the 2048-sample hop, seed 20261111, adapter width 32, w=1. Equal-weight losses are multiresolution STFT, log-mel L1, waveform L1; STFT FFT sizes 512/1024/2048, quarter-window hops, Hann windows, and 80 mel bins. No adversarial term. Specify all normalizations/epsilons in the bundle before launch. These are untested planning choices, not selected winners.

For the proposed training-only reliability augmentation, choose original X / C / matched-RMS white noise with probabilities 0.8/0.1/0.1 from a seeded RNG, always targeting C. This does not change dev/select: required sanity arms remain separately reported. Freeze this schedule before training; never change it in response to the dev gate. Perturbed clean latents use sigma measured from hash-verified stored train ablation latents if available, otherwise from the prescribed 50 train clips. The sigma estimator and evidence must be committed before F0.

Launch F0 only after the audited full-support Phase R codec branch and all measurement/extension gates open. F0 is capped at 4 T4-hours with checkpoints at most 30 minutes apart and no job beyond verified quota/session feasibility. Full dev scoring stays in the pinned Kaggle runtime. Pass requires delta Mel-SSIM versus Cv >=0.05, source-bootstrap 95% CI strictly above zero, and ViSQOL not lower. Sanity gates: X=C Mel-SSIM >=0.90; matched-RMS noise X >=Cv-0.01; exact w=0. Failure parks FGD training; section-5e independent work continues.

F1 uses stored float16 SonicMaster predicted latents with SHA256 receipts, ten Euler steps, and the same disjoint splits. Lock every hyperparameter and log seed/step/loss/wall time. The user's F1 gates remain unchanged: delta Mel-SSIM >=0.03 with positive CI; ViSQOL >=0; PQ >=-0.10; KLx1000 <=+0.15; FAD <=10% worse; per-type attribute error <=0.05 worse. Report all 19 types and secondary loudness-normalized dynamics. Choices and low-band cutoff use fgd-select only. Required controls are no gate, w=0/0.5/1, oracle-only weights, low-band fusion, M1 and B1-0; F0 and F1 are distinct evidence.

## Verification and limits

Eight synthetic CPU tests pass: exact off behavior after nonzero weights, exact zero-init behavior, unchanged frozen parameters after a synthetic optimizer step, gradient flow through early adapters and gates, dependence on X, known/composite/ambiguous/unknown routing, and invalid-input guards. Additional checks use the **actual hash-verified Oobleck weights** with synthetic latents: zero-init and w=0 are bit-exact. No scientific metric was invoked. Receipt: `outputs/v16_20261108T162135Z/v21/fgd-contracts-v1/result.json`; prompt audit and captured test log are adjacent.

The local test environment is torch 2.8.0 / diffusers 0.30.0. It is intentionally not claimed to be the pinned Kaggle scoring runtime (torch 2.11.0+cu130 / diffusers 0.35.1). Repeat the contracts in a bootstrap-only runtime before any training spend; never replace metric pins. These tests establish software invariants only, not F0/F1 quality or GPU feasibility. The observed Cv-S difference is not a mathematical ceiling on all possible decoder outputs.

## Metadata-provenance amendment — 2026-11-10T19:47:57.132183+00:00

The unused v1 source manifests require 342 mixed-split stored shards; whole-file LFS verification would fetch new validation/test audio. They are preserved and parked. The prospective v2 manifests restrict eligibility to sources whose seven variants all lie in train-only stored shards; they retain seed 20261111, 570/64/32 source counts, all 19 types and source disjointness, additionally excluding all v1 sources. No audio or outcome motivated this metadata-only change. Active prospective evidence: `outputs/v16_20261108T162135Z/v21/fgd-data-v2/audit.json` and `outputs/v16_20261108T162135Z/v21/fgd-lfs-v2/expected.json`. Full stored-shard bytes total 126385151584; no download to the Mac is planned or performed.

## Guarded F0 preparation — 2026-11-10T19:58:39.683878+00:00

The pinned Kaggle runtime passed all eight synthetic adapter tests; receipt: `outputs/v16_20261108T162135Z/v20b/bootstrap-fgd-mnh/collected/fgd-bootstrap/result.json`. The guarded worker, prospective recipe, provenance checks and six loss/input tests are archived in `outputs/v16_20261108T162135Z/v21/fgd-f0-preparation-v1`. A smoke invocation refuses the missing Phase R/asset/quota bindings before model load or GPU use. This is a template, not a launch-ready job or F0 pass. The dataset and gate table retain their committed hashes. No data was downloaded and no account quota was reserved. A new immutable launch bundle must bind actual verified prerequisites; this template stays unchanged.

## 2026-11-10T21:43:37.649268+00:00 — stored-latent sigma calibration prepared

The prospective calibrator verifies original float32 EC/Z hashes and shapes, complete seven-variant train source clusters, and agreement with the already-audited R7 latent distances. It uses the square root of the equal-source mean squared coordinate error, matching expected Gaussian error energy; it does not use the mean Euclidean distance as a coordinate standard deviation. Six synthetic tests cover energy matching, source/split ownership, hash/shape integrity, nonfinite values, audited-distance mismatch and closed-gate refusal. No real latent was read, no sigma was estimated and no job was launched. The codec branch and actual mounted-byte verification still gate execution. Evidence: `outputs/v16_20261108T162135Z/v21/fgd-calibration-preparation-v1/receipt.json`. Gaussian energy matching does not reproduce structured generation error.

## 2026-11-10T21:53:52.965817+00:00 — full-support F0 gate checker prepared

The prospective checker requires all 64 train-dev sources and seven variants each, unique source ownership, a fixed final oracle checkpoint, unchanged prompts, one paired noise realization shared across the three sanity arms, and one clean-codec reference per source. It uses 10,000 source-bootstrap resamples (seed 20261111) and the user's inclusive point thresholds plus a strictly positive primary CI lower bound. Missing/nonfinite scores or mixed provenance cannot produce a pass. F0.1 and F0.2 remain separate; F1 requires both. The file entry point also checks the full Phase R gate, immutable checkpoint/sigma/evaluation bindings, original collection hashes, metric seals and exclusive output. Thirteen synthetic tests pass, including boundary effects, failed exact-off behavior, source clustering and closed-prerequisite refusal. Actual dev generation/scoring integration and evaluation-spec bindings remain unrun; no scientific F0 result or training permission is inferred. Evidence: `outputs/v16_20261108T162135Z/v21/fgd-f0-gate-preparation-v1/receipt.json`. The comparison is marginal train-dev feasibility, not a new confirmatory test family or model selection.

## 2026-11-10T22:24:18.704568+00:00 — prospective paired evaluation and sealed Cv reuse

Eleven synthetic tests verify sample-specific deterministic Gaussian perturbations independent of shard/order, separate condition/latent RNG domains, one shared latent and unchanged prompt across all three arms, stereo RMS matching including silence, finite/dtype/shape checks and unchanged input bytes. The off-path check compares float32 bit patterns, distinguishing signed zero; a failed equality is retained as a failed sanity observation. The clean-codec adapter reads the original fixed-baseline rows, requires whole source ownership and the same runtime, and exposes no metric callback: Cv is inherited from its original sealed owner without decoding or scoring again. The eventual executor must still verify the original collection/metric seals before using those rows. These local synthetic tests are not real F0 results or pinned-runtime validation. Actual guarded dev generation/scoring integration, immutable final-checkpoint bindings and a remote runtime test remain required. Evidence: `outputs/v16_20261108T162135Z/v21/fgd-evaluation-preparation-v1/receipt.json`. No training, real-model call, audio access or GPU spend occurred.
