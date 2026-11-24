# NEXT_IDEAS_AG.md

## Bug Hunts (Ranked)
1. **Empty Hunt** - All requested bug hunts completed.

## Completed
1. **VAE Padding Audit (SonicMaster):** Confirmed training/inference mismatch.
2. **Buffer Alignment Analysis (SonicMaster):** Confirmed logic is robust (deterministic integer slicing).
3. **Normalization Sensitivity (stable-audio-tools):** Audit completed; normalization is dynamic LUFS-based.
4. **Stitching Artifacts (SonicMaster):** Confirmed simple linear crossfade implementation.
5. **Dtype Precision Audit (TangoFlux):** Confirmed reliance on default device dtypes (potential `float16` risk depending on environment).

## Summary
- Audit of provenance-cited issues and codebase is complete.
- All code-level steps requested (chunking, padding, normalization, clamping, resampling, dtype) have been documented.
- Consistency check against provenance sources confirmed discrepancies.
