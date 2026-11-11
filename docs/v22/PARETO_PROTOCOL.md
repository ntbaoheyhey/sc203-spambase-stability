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
