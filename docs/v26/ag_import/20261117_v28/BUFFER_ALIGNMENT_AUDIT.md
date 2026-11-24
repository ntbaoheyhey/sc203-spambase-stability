# BUFFER_ALIGNMENT_AUDIT.md

## Audit: SonicMaster (`infer_single.py`) - Buffer Drift
- **Chunking Logic:**
    - `stride = chunk_size - overlap` [Line 113].
    - `while start < T:` loop advances `start += stride` [Line 124].
    - Final chunk padding [Line 122].
- **Observation:** The sample count calculation for `chunks` is deterministic, based on `start += stride`. The drift risk exists if the final chunk padding [Line 122] isn't accounted for in the conditioning "carry" logic [Lines 169-170].
- **Analysis:**
    - The stitching logic [Lines 173-181] explicitly slices `decoded_chunks` by `overlap`.
    - If `overlap` is not consistently applied in the `vae.encode` call for `prev_cond` [Line 170], timing offsets will introduce phase discontinuities in the conditioned generative flow.
- **Verdict:** The implementation relies on fixed `overlap` samples for conditioning carry (`wav[:, :, -overlap:]`) and for stitching (`prev * alpha + curr * beta`). This is **structurally robust** against cumulative drift provided `overlap` is correctly calculated as an integer.
