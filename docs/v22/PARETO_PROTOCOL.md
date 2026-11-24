# Prospective X/S blend comparison

Prepared 2026-11-11 before FGD/DFT results. This implements the v22 reporting requirement; it adds no scientific gate and changes none of F0.1, F0.2 or G-F1. All values remain pending. No waveform blend, new metric request or generation was executed by this document.

## Inputs and unique ownership

Use the existing source-disjoint official-train fgd-dev and fgd-select manifests and stored, hash-verified X/S/C waveforms. Preserve their reference crop, sampling rate, channel ordering, export convention and pinned metric runtime. No regenerated S, automatic alignment, clipping repair, gain fitting or independent loudness normalization is allowed. A manifest must bind original generation, audio first-seen, metric-seal and runtime receipts before a scorer is submitted.

The fixed grid is alpha = 0, 0.1, ..., 1. Form `B_alpha = alpha*X + (1-alpha)*S` in the registered float precision and export exactly as other evaluated candidates. Document quantization and any clipping. Alpha=0 and alpha=1 reuse the original S and X metric results after byte/reference/runtime checks; they must never create duplicate sealed requests. For interior alphas, inspect the global seal registry first and reuse an identical request if present. Allocate each remaining request to exactly one owner. This is CPU scoring of stored waveforms, not new model generation. Do not launch before runtime/provenance bindings and complete-session feasibility are concrete.

Use every source and seven variants for the relevant split; no pooling across dev/select. Choices such as a final fusion cutoff or an operating alpha use fgd-select only. Dev reports the full registered grid without choosing a winner. Any genuinely unavailable metric or arm is labelled missing; no substitute runtime or partial-support mean can silently stand in.

## Matched Mel-SSIM report

First show the actual eleven scored points in Mel-SSIM/PQ, Mel-SSIM/KL and Mel-SSIM/ViSQOL plots, with FGD, DFT, M1, B1-0 and low-band fusion where available. Mel-SSIM need not be monotone in alpha. Do not sort alpha by Mel and pretend the resulting segments are physical blends.

For each arm's mean Mel-SSIM, inspect all adjacent-alpha segments that bracket that value, and report interpolated PQ, KL and ViSQOL on those segments. Interpolation is a descriptive display approximation between measured grid points; it is not a newly scored waveform or an exact continuous frontier. Report the bracketing alphas and distance to the nearest actual point. If no segment brackets the arm, report OUTSIDE_MEASURED_RANGE and use actual nondominance comparisons; do not extrapolate or claim a matched-Mel pass.

For a conservative coordinate-wise comparison, use the largest interpolated PQ and ViSQOL and the smallest interpolated KL among all valid brackets. These envelopes can arise at different alpha pairs and must be labelled separately; never present them as one attainable waveform. Alongside that envelope, report joint three-metric dominance against each attainable scored/interpolated comparator. State the KL scale explicitly, retaining KLx1000 for G-F1 tolerances.

Report arm-minus-envelope PQ/ViSQOL and envelope-minus-arm KL so positive means better in every column. Reuse the same whole-source bootstrap draw for every arm and alpha; recompute bracketing/envelopes within each draw. Report out-of-range draws and intervals without imputing them. Aggregate variants within source first. Do not treat seven variants or multiple seeds as independent sources. Keep any new descriptive frontier analysis separate from previously sealed hypothesis results.

Being on or below the blend comparison prevents a claim that FGD improves restoration beyond copying X, even if an objective stage gate passes. Being above the sampled/interpolated curve is evidence relative to this fixed grid only; it cannot prove superiority over every possible blend. V.6 still requires the explicit strict PQ/KL/ViSQOL comparison, paired gate evidence, two seeds, type robustness and the complete rubric before a self-switch. Unresolved/out-of-range support cannot be called a switch pass.

## Pending implementation checklist

- Bind and rehash original full-dev/select audio, seals and runtime; reserve unique interior-alpha owners.
- Verify synthetic blending/quantization, nonmonotone bracket handling, endpoint reuse and clustered summaries without actual metric calls.
- Package a pinned CPU worker and deterministic analysis with immutable input/output receipts.
- Score only new authorized train requests, then produce the tables/plots without repeating sealed metric calls.

The mandatory reporting specification is now explicit; implementation, real blends, scoring, intervals and Pareto conclusions remain NOT STARTED.

## 2026-11-11T07:41:08.747540+00:00 — synthetic blend and complete-source analysis prepared

The fixed grid retains alpha adjacency when Mel-SSIM is nonmonotone. Every matching segment is reported; coordinate-wise best PQ/ViSQOL and lowest KL x 1000 may come from different segments and are explicitly not one attainable waveform. Flat matching segments retain both endpoints. Out-of-range arms are not extrapolated.

The report requires all 64 dev or 32 select sources, seven variants each, with no mixed split or role. It averages variants within source and resamples whole sources with identical draws across every alpha and arm (10,000 draws, seed 20261111). Unbracketed draws remain missing; any conditional intervals are labelled with their counts. This is descriptive reporting and creates no gate or method switch.

Interior blends are fixed float64 arithmetic on decoded original PCM16 X/S, followed by the existing PCM16 export convention. Endpoint indices refuse rendering and require reuse of original sealed X/S. For F0 arms, reuse the already-sealed cheap/ViSQOL requests and collect their KL values; any missing PQ request must have one separate owner rather than repeat the gate scores. Actual waveform/seal binding, pinned CPU worker, runtime check, timings and scientific reporting remain pending.

Synthetic checks: 16 PASS. Evidence `outputs/v16_20261108T162135Z/v22/blend-frontier-preparation-v1/receipt.json`. No real audio or scientific values were analyzed.

## 2026-11-11T07:50:23.771595+00:00 — original endpoint integration prepared

The worker verifies original collection hashes, seals and exact request identities, and requires aggregate X/S/M1/B1-0 values to equal those seals. It mounts the original baseline-scored PCM16 waveforms and their clean reference; no new generation or raw-audio download is required. Alpha 0/1 cannot enter the renderer or scoring callback. Only cheap/PQ/ViSQOL requests are used for interior points.

A committed complete-dev ownership plan requires serial execution after every predecessor has completed and been collected. Every predecessor cache is inherited before new requests, preserving reuse even if distinct blends quantize to identical bytes. No missing predecessor can be skipped. Partial output/metric intents are retained and refuse automatic replay. This conservative schedule avoids simultaneous duplicate request ownership; session partitions still require measured bounds.

All 28 synthetic contracts pass locally and in the packaged layout. A single CPU runtime certification owner is prepared, not yet submitted. Evidence `outputs/v16_20261108T162135Z/v22/blend-execution-preparation-v1/receipt.json`. Actual scoring remains unbound; fgd-select requires its own future original baseline receipts and implementation extension.

## 2026-11-11T08:05:18.440899+00:00 — signed original metric compatibility

The original Kaggle CPU bootstrap passed 28 tests and was collected once. Full real-evidence binding then found a local reporting-validator assumption: 13 sealed endpoint/arm KL values are slightly negative (minimum KL x 1000 -0.00017436510825064033). The pinned upstream formula is unchanged. Reporting now preserves signed finite values exactly, without clamping, rescoring, or altering any gate. All four X/S/M1/B1-0 branches on all 64 sources / 448 variants now match their original request seals.

The actual worker will import all original full-dev baseline caches before requesting new interior points, including owners whose waveforms are not used in the current shard. The changed reporting code passes 31 local tests; a separate immutable CPU certification is prepared. Original bootstrap and evidence remain unchanged. Receipt: `outputs/v16_20261108T162135Z/v22/blend-execution-preparation-v2/receipt.json`. Scientific blend scoring remains unstarted.

## 2026-11-11T08:15:37.028745+00:00 — original metadata transport prepared

All 33,096 metadata files from the ten original full-dev owners are bound to a byte-identical archive. Its inventory travels alongside it so every file can be verified before staging. The transport refuses traversal, symlinks, missing/extra/duplicate members, altered bytes and conflicting destinations; unchanged reuse preserves existing files. Six synthetic tests and one full original-metadata restore passed locally. No audio/model or scientific metric was used. Evidence: `outputs/v16_20261108T162135Z/v22/blend-metadata-transport-v1/manifest.json`. Upload remains private and requires verified recipient access before scoring.

## 2026-11-11T08:30:51.866234+00:00 — expanded private metadata transport

Kaggle expanded the original tar archive into its dataset directory. Private owner/version identity is verified; the full API listing remains incomplete after HTTP 429 and is parked without retry. A new directory adapter requires every original file hash, rejects missing/extra files and symlinks, and preserves unchanged destination bytes and modification times. Six packaged synthetic tests and reuse of all 33,096 local original metadata files pass. The owner-local CPU verifier is prepared; remote byte verification remains pending. Evidence: `outputs/v16_20261108T162135Z/v22/expanded-metadata-preparation-v1/receipt.json`. The original upload, two-file expectation and failed readbacks are retained; no archive is uploaded again and no scientific metric is repeated.

## 2026-11-11T08:59:43.336157+00:00 — complete source ownership locked

All 64 train-dev sources / 448 variants have one whole-source owner, with nine new interior points per variant. The first source is chosen by metadata-only ordering among the metadata account's existing baseline owners. Original X/S endpoints are inherited. The existing serial predecessor-cache rule remains unchanged, including cross-source quantization duplicates. No scientific job is bound or submitted by this plan.

A conservative prospective CPU bound is derived from nine times the entire original one-source baseline workload, doubled, plus setup/finalization. It is not measured blend timing. Mounted setup, explicit private input access and the pinned runtime must pass before launch; the first scored source remains part of full support. Evidence: `outputs/v16_20261108T162135Z/v22/blend-ownership-v1/ownership.json` and `outputs/v16_20261108T162135Z/v22/blend-ownership-v1/prospective-envelope.json`.

## 2026-11-11T10:32:29.097790+00:00 — original binary metadata certified

The original private CPU verifier passed all 33,124 membership checks over 33,123 unique files and six transport tests in 62.257 seconds. One identical manifest belongs to both archives, so its reuse is required. A local collector assumption was corrected using the committed member inventories; original bytes and reports were unchanged. Evidence: `outputs/v16_20261108T162135Z/v22/binary-summary-reconciliation-v1/receipt.json`. Owner-local transport is verified; no scoring or second kernel was launched.

## 2026-11-11T14:24:43.619131+00:00 — original sparse predecessor verified

The first source has 189 newly owned sealed requests and reuses 10675 unchanged original requests. Its incremental collection is preserved. The strict transport adapter resolves referenced original collections, rejects duplicate ownership and conflicting bytes, and verifies the complete original audit union. Twelve synthetic tests pass; the actual original metadata passes without rescoring or audio transfer. Pinned-runtime certification still precedes the next owner. Evidence: `outputs/v16_20261108T162135Z/v22/blend-sparse-original-audit-v2/receipt.json`; SHA256 `5e5054dfdf49ab19398db49fae23233efa85e7e12c727aec347f83060c03cb43`.
