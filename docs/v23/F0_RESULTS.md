# F0 matched CPU pilot: result pending

Prepared before the full-support F0 gates. Neither pass nor fail is inferred from partial score collections. The final report will copy the original Kaggle gate JSON after its complete-support seal audit; it will not recompute metrics or bootstrap on the Mac.

## Fixed experiment and scope

Both arms completed the final step 77 on CPU under the same committed matched plan. Each uses seed 20261111, batch size 4, 64-frame latent windows, float32, learning rate 0.0001, the same frozen base decoder, and C as target. Both have 182,099 trainable parameters. FGD adds its degraded-input conditioning and prompt gate; DFT has no independent X input. This is a fixed small-adapter feasibility experiment, not a full-decoder AudioGAR reproduction or a convergence study.

Evidence: `outputs/v16_20261108T162135Z/v22/cpu-f0-launch-binding-v1/matched-plans.json` and the original `fgd-f0-cpu-r1-v22` / `dft-f0-cpu-r1-v22` collected-summary config/result receipts. Exact hashes are in the preparation receipt below. The failed CUDA attempts are retained separately and do not supply evaluated weights.

Full gate support is 64 official-train fgd-dev sources, seven variants each, owned by 19 original score partitions per arm. Statistics use the locked whole-source bootstrap (10,000 draws, seed 20261111), equal variant means within source, then equal sources. Original Cv seals are reused. No test or validation sample contributes.

## Locked results to fill after original gate collection

| Arm | Delta Mel-SSIM vs Cv [95% CI] | Delta ViSQOL vs Cv [95% CI] | F0.1 | F0.2 | F1 allowed |
|---|---|---|---|---|---|
| FGD | Pending full-support gate | Pending | Pending | Pending | No gate result yet |
| DFT | Pending full-support gate | Pending | Pending | Not applicable: no X | No gate result yet |

F0.1 requires Mel-SSIM gain >=0.05, lower confidence bound >0, and nonnegative ViSQOL delta. FGD also requires X=C Mel-SSIM >=0.90, matched-RMS-noise delta vs Cv >=-0.01, and bit-exact w=0. All thresholds remain unchanged.

## Interpretation fixed before reading the verdict

- A failed pilot blocks that arm's dependent F1 branch. It is evidence about this configuration and training schedule; it does not establish that every decoder adaptation or longer independently authorized schedule fails.
- No gate outcome licenses tuning on fgd-dev, replacing the final checkpoint, relaxing thresholds, or repeating an already sealed request. A new scientific experiment needs its own existing authorization and protocol.
- A DFT pass alone permits its F1 control branch under section 2; it does not switch the main method. V.6 still requires all paired, Pareto, seed, type-robustness and rubric evidence.
- F0 uses perturbed clean latents. Its outcome does not establish restoration quality on real predicted latents, G-F1, human preference, or performance beyond the X/S blend frontier.
- The exact sampler replay passed without a bounds violation. CUDA root cause remains unknown; a passing replay is not a hardware diagnosis. The evaluated CPU pair has matched device type and step count.

## Remaining evidence

All 38 original score partitions have been collected. The two unchanged full-support gate jobs are already submitted on sirvesta128; collect their original terminal reports after their Kaggle seal audits. Their identities and current timestamped status are in STATE.md. Preserve ongoing jobs and the existing blend chain. F1/G-F1 and F2 remain unopened until their prerequisites pass. Independent reporting and comparisons continue under section 5e if an arm fails.

## Verified paired identities

All 448 original dev render receipts agree across FGD/DFT on clean-latent, Gaussian-noise, perturbed-latent hashes, clean reference, sigma and noise recipe. The metric binding matches, and both final CPU checkpoints are step 77 with the same training schedule, train cache and sigma. This checks recorded identities only; it does not infer quality or replace the original remote gate/seal audit. Evidence: `outputs/v16_20261108T162135Z/v23/f0-paired-identity-v1/receipt.json`.

Cross-job base off-path reference hashes differ for 56 samples, despite matching input-latent hashes. The cause and numerical magnitude are unmeasured; hardware or floating-point drift is only a hypothesis. The locked F0.2 rule compares off/base within each original render, not bit equality between independent jobs. Preserve these differences as a reproducibility limitation; no rerender or gate change follows.

The original renderer exports the active arms and clean reference, but retains the off/base waveform only as a hash and within-render equality flag. Therefore the numerical magnitude of the 56 cross-job differences cannot be recovered from saved hashes. Quantifying a new execution would not reconstruct the original difference. Source review and hashes: `outputs/v16_20261108T162135Z/v23/inherited-f0-review/2026-11-12T053353.293422+0000/receipt.json`.
