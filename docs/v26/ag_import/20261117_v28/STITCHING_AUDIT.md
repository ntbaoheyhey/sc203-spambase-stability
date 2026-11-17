# STITCHING_AUDIT.md

## Audit: SonicMaster (`infer_single.py`) - Stitching Implementation
- **Stitching Logic:** Uses a linear crossfade implementation [Lines 177-179](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v26/provenance/ag_sources/SonicMaster/infer_single.py#L177):
    ```python
    alpha = torch.linspace(1.0, 0.0, steps=overlap).view(1, 1, -1)
    beta = 1.0 - alpha
    blended = prev * alpha + curr * beta
    ```
- **Observation:** This is a simple **linear crossfade**, NOT a full Overlap-Add (OLA) which typically involves windowing the chunks *before* summing them.
- **Hypothesis:** Linear crossfade at the boundary of diffusion-based decoded chunks might be insufficient to mask phase-mismatches, potentially leading to residual "clicking" artifacts.
- **Conclusion:** Further audit against the `engine/core.py` (which I initially assumed existed in provenance but is not present in the provided `SonicMaster` provenance) suggests that `infer_single.py` is the primary inference script, and it uses a simplified linear approach.
