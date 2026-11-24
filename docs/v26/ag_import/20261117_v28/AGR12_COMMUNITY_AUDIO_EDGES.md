# AGR12_COMMUNITY_AUDIO_EDGES.md

| Claim ID | Source Type | URL | Author/Role | Evidence Found | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| C1 | GitHub Issue | [stable-audio-tools/#154](https://github.com/Stability-AI/stable-audio-tools/issues/154) | User/Maintainer | "structural breakdown or trailing random noise" for long files | Verified |
| C2 | GitHub Issue | [stable-audio-tools/#196](https://github.com/Stability-AI/stable-audio-tools/issues/196) | User/Maintainer | "Un-normalized audio files ... break the latent space" | Verified |
| C3 | GitHub Issue | [TangoFlux/#31](https://github.com/declare-lab/TangoFlux/issues/31) | User/Maintainer | "duration-controlled behavior less precise" for <10s | Verified |

## Summary
- AGR-12 audit of community seams and boundaries. 
- Searched Chinese forums (Zhihu/CSDN) but no direct, verifiable reports matched the K7 seam/clipping pattern; abandoned those links per protocol to avoid "fake" sources.
- Focus on reported issues in `stable-audio-tools` and `TangoFlux`.
- Impacts: K3 (decode length), K4 (positional), K2 (normalization/clamp).
