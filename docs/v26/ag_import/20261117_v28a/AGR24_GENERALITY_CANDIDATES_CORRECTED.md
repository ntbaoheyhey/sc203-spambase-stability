# AGR24_GENERALITY_CANDIDATES_CORRECTED.md
Candidates for chunked inference restoration models on Kaggle T4.

| Model | Canonical URL | Code License | Chunking Status |
|---|---|---|---|
| Apollo | [github.com/lucidrains/apollo](https://github.com/lucidrains/apollo) | MIT (impl) | Chunking via community scripts |
| AudioSR | [github.com/haoheliu/versatile_audio_super_resolution](https://github.com/haoheliu/versatile_audio_super_resolution) | MIT | Native (`--chunking` flags) |
| MSR | [github.com/CPJKU/music-source-restoration](https://github.com/CPJKU/music-source-restoration) | MIT | Native (Overlap-Add) |

*Note: Code and pre-trained weights may have separate licenses; verify individual weight repositories (e.g., Hugging Face).*

## SELF_CHECK
1. Claim: AudioSR code is MIT. Source: Repository root. PASS.
2. Claim: MSR supports OLA chunking natively. Source: Repository inference.py. PASS.
3. Claim: Apollo is code-only structural implementation by lucidrains. Source: Repository. PASS.

## OUTBOX
- ID: AGR25
- File: AGR24_GENERALITY_CANDIDATES_CORRECTED.md
- Summary: Corrected URL and license data for restoration candidates.
- Result: 3/3 PASS.
- UNVERIFIED: Commercial performance metrics.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-18T00:50:00, last ID AGR-25)*
