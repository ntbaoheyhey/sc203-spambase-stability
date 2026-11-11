# Matched latent-only decoder control

Prepared 2026-11-11. This implements the small-adapter option in v22 V.2; FGD remains the main arm. Neither arm has trained or passed F0. The registered Phase R extension still gates both.

## Information boundary and capacity

`src/sonic_panel/dft.py` accepts only the latent z and fixed inference controls (strength and gate ablation). It cannot receive X, C, prompts or degradation labels. In F1, z is the original stored SonicMaster prediction, which naturally already depends on X; the control excludes an additional waveform/text path into the decoder.

The frozen Oobleck decoder has 78,122,626 parameters. Both FGD and DFT have exactly **182,099 trainable parameters**, including 19 gate logits. They use the same residual core, five attachment points and width 32. Equal RNG seeds give identical initial core weights. For DFT the two-channel side input is a parameter-free channel-group mean of the current latent-derived hidden features. Its learned convolutions are active, rather than dummy parameters used to pad the count. The other projection retains access to all hidden channels.

DFT's 19 sigmoid gates address fixed channel groups, independent of prompt/type. FGD uses its frozen prompt routing table to select a scalar gate. This is a disclosed architectural difference: equal parameter count does not establish equal functional expressivity. All DFT gates receive gradient in the synthetic contract. Attribute-specific results and the no-gate ablation must accompany any scientific comparison.

Zero-initialized outputs reproduce the base decoder. Strength w=0 directly calls the original decoder, including after the adapter becomes nonzero. Base parameters remain frozen and in evaluation mode; autograd traverses decoder operations so earlier adapters can learn. A checkpoint contains only adapter/gate tensors; base weights stay independently pinned.

## Matched experiment, not an AudioGAR reproduction

[AudioGAR](https://arxiv.org/html/2610.05691), sections 3–4 and appendix E, read in full on 2026-11-11, already adapts an audio decoder with the encoder/generator frozen. It uses generator-denoised intermediate latents, full decoder updates and codec/adversarial losses. DFT here uses a small adapter and the user's locked non-adversarial loss; F0 adds calibrated Gaussian noise without the extra denoising trajectory. Credit the prior method and do not present this as reproducing AudioGAR or inventing decoder-only adaptation.

Extend the existing F0 preparation with paired arms using identical v2 source manifests, latent noise draws, source/window order, initialization seed, AdamW recipe, target C, loss weights and final-step checkpoint rule. DFT has no conditioning augmentation because it has no conditioning input; FGD's existing X/C/noise augmentation must not alter z or C. Match optimizer updates and training examples, and allocate the same measured T4 budget. Count every allocated device and setup time. Profile each arm before fixing a common feasible schedule; do not change losses or tune on fgd-dev.

The v22 cap is **8 T4-hours per pilot arm**, superseding the earlier four-hour preparation. Existing four-hour templates are preserved; a separately versioned bound launch recipe must implement the raised cap. F1 is limited by the user's approximate 60 T4-hour total, real account quota and session feasibility. Checkpoints are at most 30 minutes apart. No adversarial term is added.

Each arm independently needs F0.1: at least +0.05 Mel-SSIM over inherited sealed Cv, source-bootstrap lower CI >0 and ViSQOL not lower, on all 64 fgd-dev sources. DFT does not need meaningless X-replacement sanity arms; FGD still needs all F0.2 checks. Neither arm inherits the other's pass. No sealed Cv/S/X request is repeated. A DFT pass alone does not change the main method: V.6's evidence and rubric still govern any switch.

## Verified preparation and remaining work

Six synthetic CPU tests passed: latent-only interface, capacity/initialization match, exact zero/off path, active gradients with frozen base, checkpoint/no-gate behavior, and invalid inputs. Additional checks using hash-verified actual Oobleck weights and synthetic latents passed bit-pattern equality for zero initialization and w=0 after nonzero adapter weights. The active path is finite and differs from the base.

Evidence: `outputs/v16_20261108T162135Z/v22/dft-contracts-v1/receipt.json`; source and asset hashes are recorded there. Local runtime is torch 2.8.0 / diffusers 0.30.0. This establishes software contracts only; the pinned remote scoring/training runtime has not yet certified this new DFT code. Remaining: remote synthetic contracts, paired worker/asset bindings, sigma calibration, GPU profiling/quota, training, sealed scoring, independent gate analysis, and blend-frontier reporting. No quality gain or scientific gate pass is inferred.

## 2026-11-11T07:03:32.107799+00:00 — paired F0 template preparation

The preserved v21 worker is extended in a new version for FGD and DFT. Source/window choice and latent noise use independent step-addressed RNG domains, so FGD condition augmentation cannot change DFT noise or data order. Both arms must bind the same seed, optimizer, loss, fixed number of updates, provenance and allocated T4 session budget. All allocated devices and previous arm attempts count toward the eight-hour per-arm cap. Measured bounds include checkpoint I/O, and a partial final step schedule cannot become a completed pilot. DFT receives only the noisy latent; C stays the training target.

Nineteen local synthetic tests pass, and both unbound templates refuse before model/GPU use. Evidence: `outputs/v16_20261108T162135Z/v22/paired-f0-preparation-v1/receipt.json`. This is preparation only; remote paired runtime, actual cache/calibration/feasibility bindings, full DFT evaluation and the Phase R gate remain required. Original v21 bundles are unchanged.

## 2026-11-11T07:08:53.145696+00:00 — original DFT runtime collection verified

The original CPU bootstrap passed all six DFT synthetic contracts with zero failures/errors in the pinned Kaggle runtime. Collected receipt hashes and current DFT/FGD/test source hashes match. Evidence: `outputs/v16_20261108T162135Z/v20b/bootstrap-dft-v22/collected/dft-bootstrap/result.json`, SHA256 `4e43684bb7c9a2a208a11f8d491c698d43e267b04d0507115a3511c972e7aab2`. No real audio, pretrained model, scientific metric or GPU was used. This closes the DFT adapter runtime check only; the separately added paired worker still needs remote runtime certification, and Phase R still gates training.

## 2026-11-11T07:21:10.797418+00:00 — independent DFT evaluation preparation

DFT uses the same sample-addressed latent perturbation and source-bootstrap F0.1 thresholds, while its decoder receives only z. A DFT pass cannot open FGD or switch the main method. Final checkpoint, matched plan, complete 64-source support, unchanged original Cv seals and runtime bindings are required. Failed exact-off observations remain explicit; no X-replacement F0.2 result is invented for DFT.

The packaged local check passed 29 paired/evaluator tests after an initial local import-path repair. A unique pinned CPU bootstrap is prepared, not yet submitted; no model, real audio, scientific score or GPU was used. Evidence: `outputs/v16_20261108T162135Z/v22/dft-evaluation-preparation-v1/receipt.json`. Mounted DFT rendering/scoring and actual launch prerequisites remain unfinished.

## 2026-11-11T07:32:42.558718+00:00 — original-mount DFT execution prepared

The original paired CPU bootstrap completed all 29 tests with no failures/errors; receipt `outputs/v16_20261108T162135Z/v20b/bootstrap-paired-f0-v22/collected/paired-f0-bootstrap/result.json`, SHA256 `185d6ccfca605763ac68fd6a461c5fb296352d4c978bccd06e32ee11299bee84`. This is original collected evidence, not a repeated bootstrap.

DFT now has independent guarded CPU render and scoring entry points. They verify original whole-source metadata, mounted audio/latent hashes, final checkpoint, measured session envelope and matching metric runtime before use. DFT decodes EC/C only and receives no X or prompt. Existing Cv metric seals are imported and reused; only the new DFT waveform is scored. Existing output directories refuse replay, and interrupted work retains per-sample intents/results.

All 64 synthetic integration/regression tests pass locally and in the packaged dependency layout. A unique CPU-only runtime owner is prepared; no scientific metric, real audio or GPU was used. Evidence `outputs/v16_20261108T162135Z/v22/dft-execution-preparation-v2/receipt.json`. The changed shared asset preflight remains covered by the original FGD regression tests; previously archived bundles are untouched. Pinned runtime certification of this new code is still pending, and neither scientific training gate is open.

## 2026-11-11T07:50:23.771595+00:00 — pinned execution certification collected

The original CPU owner passed all 64 DFT/FGD regression contracts in the pinned Kaggle runtime; receipt `outputs/v16_20261108T162135Z/v20b/bootstrap-dft-execution-v22/collected/dft-execution-bootstrap/result.json`, SHA256 `9a643bda0d30e2c40036499174281f0314ecc92b914e9068fc25e82d27128a9f`. No real audio, pretrained model, scientific metric or GPU was used. This closes software certification only; Phase R, cache/sigma, measured session envelopes and the actual F0 quality gates remain required.

## 2026-11-11T09:40:08.941471+00:00 — shared F0 sigma calibrated

Original 40-source / 280-variant stored float32 EC/R7 arrays reproduce every sealed latent distance. The unchanged RMS estimator gives sigma 0.633526322727. The final 100-source codec gate is bound separately; calibration support remains the prepared forty sources. Evidence: `outputs/v16_20261108T162135Z/v22/f0-sigma-original40-v1/sigma.json`, SHA256 `310d72108147e727d8630c641bb13df3566356331ea0f1d5403dd3c5b6d6bee0`. No new audio, inference or metric call; both arms must bind this same value. Real train cache and measured GPU/session feasibility remain required.

## 2026-11-11T12:39:34.684773+00:00 — complete train-cache assembly prepared

The assembly guard requires all 21 original partitions, 570 train sources and 3,990 variants, with unique source/latent ownership and unchanged manifest/model/causal pins. It calls the already-tested mounted-byte resolver without encoding or scoring again. Eight synthetic integrity tests passed. Evidence: `outputs/v16_20261108T162135Z/v22/full-train-cache-preparation-v1/receipt.json`. Full real-cache audit and pinned remote certification remain required; no F0 quality result is implied.

## 2026-11-11T13:11:53.843839+00:00 — owner-bound I/O resolved; complete-cache execution prepared

The sole I/O recovery passed on the pinned runtime with 31 contracts and eight measured original-data batch loads. The native audio and latent owner paths remove the identical metadata-echo ambiguity while retaining all hash checks. Complete-support CPU execution extends the existing assembly guard; 39 packaged synthetic tests pass. Evidence: `outputs/v16_20261108T162135Z/v22/full-train-cache-execution-preparation-v1/receipt.json`. All 21 original EC owners must finish before its sole launch; no F0 quality result is implied.

## 2026-11-11T14:02:56.663913+00:00 — matched execution envelope prepared

The arithmetic-only planner passes nine synthetic tests, including cumulative per-arm usage with the launcher margin, combined same-account quota, stale quota, incomplete cache and mismatched runtime. Both arms receive identical fixed steps and timeout derived from the slower measured arm. Original profiles and model/data pins remain unchanged. Evidence: `outputs/v16_20261108T162135Z/v22/matched-budget-preparation-v1/receipt.json`; SHA256 `b740c852d04ff27998b2c042693b3a47d910a839fb5a8935482d75942ccb6333`. Full-cache certification and fresh quota still precede any concrete F0 binding or GPU launch.

## 2026-11-11T17:24:33.240526+00:00 — final-only evaluation transport and whole-source plan

The original full-length CPU profile is COMPLETE and collected. Its synthetic timings are reused to partition all 64 train-dev sources into 19 whole-source groups per arm, preserving original baseline ownership. The inherited checkpoint transport rejects partial/wrong-arm/wrong-step checkpoints, changed hashes, foreign owners and unsafe paths. Existing Cv scores stay at their original sealed owners. Original numerical renderers and gates are unchanged. Local packaged integration tests PASS; remote contracts, real mounted setup, final pilot receipts and private asset access still precede scientific evaluation. No quality result is inferred. Evidence: `outputs/v16_20261108T162135Z/v22/f0-evaluation-transport-preparation-v1/receipt.json`.

## 2026-11-11T18:01:08.689742+00:00 — original CUDA attempts preserved

Both original pilots ended in CUDA illegal memory access before their fixed final step. They have no F0 quality result. Evidence `outputs/v16_20261108T162135Z/v22/f0-cuda-diagnosis-cpu-profile-v1/receipt.json`. A synthetic CPU training profile is prepared for both unchanged models and loss functions. Only device execution and diagnostic accounting differ; CPU feasibility, guards and actual recovery remain pending.

## 2026-11-11T18:10:58.347554+00:00 — explicit CPU recovery guards

Sixteen local boundary contracts pass; evidence `outputs/v16_20261108T162135Z/v22/cpu-f0-contracts-v1/receipt.json`. Every original numerical module and scientific recipe field is retained. Only execution device, full-session timing and checkpoint interval can change. The complete original step count, zero initialization, source/window schedule and paired seed domains remain fixed. CPU Gaussian draws may differ from CUDA; both recovery arms share CPU draws. No incomplete or diagnostic weights may be reused. Actual CPU timing, immutable matched binding and remote runtime certification still precede scientific recovery.

## 2026-11-11T18:34:46.901930+00:00 — CPU final-plan evaluation compatibility

The original DFT binding validator accepted GPU plans only. A new dispatch first validates the original GPU ancestry, then the already-certified matched CPU recovery contract. Partial training, altered recipes, mixed devices, changed seals and runtime mismatches still reject. The original 98 regression tests plus eight CPU boundary cases pass locally. Numerical rendering, scoring and gate functions are unchanged. Pinned remote certification and complete final checkpoints remain required. Evidence: `outputs/v16_20261108T162135Z/v22/cpu-f0-evaluation-preparation-v1/receipt.json`.
