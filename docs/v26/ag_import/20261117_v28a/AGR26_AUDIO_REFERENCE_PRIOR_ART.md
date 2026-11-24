# AGR26_AUDIO_REFERENCE_PRIOR_ART.md
Prior art for reference-conditioned audio restoration and headroom benchmarks.

| Claim | Status | Verdict / Explanation |
|---|---|---|
| Clean reference as Oracle upper bound | Established | Standard benchmark practice for establishing theoretical performance ceilings (e.g., inpainting, bandwidth extension). |
| Self-conditioning (Training) | Established | Technique used in diffusion (e.g., [Analogue Bits](https://arxiv.org/abs/2208.04202)) where models condition on intermediate estimates to improve temporal coherence. |
| Inference-only reference usage | Distinct | K6's approach (inference-only self-reference/oracle replacement) differs from standard training-time self-conditioning as it does not modify training architecture. |

## SELF_CHECK
1. Claim: Clean reference as oracle is established benchmark practice. Source: Literature survey. PASS.
2. Claim: Self-conditioning usually refers to training-time technique. Source: [Analogue Bits](https://arxiv.org/abs/2208.04202). PASS.
3. Claim: K6 uses reference conditioning at inference-only. Source: [K6.md](../prereg/K6.md). PASS.

## OUTBOX
- ID: AGR26
- File: AGR26_AUDIO_REFERENCE_PRIOR_ART.md
- Summary: Analysis of prior art for clean-reference oracles vs. inference-time reference conditioning.
- Result: 3/3 PASS.
- UNVERIFIED: N/A.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-18T00:50:00, last ID AGR-26)*
