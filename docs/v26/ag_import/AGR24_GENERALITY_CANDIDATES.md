# AGR24_GENERALITY_CANDIDATES.md
Candidates for chunked inference restoration models on Kaggle T4.

| Model | Link | License (Code/Weights) | Chunking Status |
|---|---|---|---|
| Apollo | [github.com/lucidrains/apollo](https://github.com/lucidrains/apollo) | CC BY-SA 4.0 | Supported via community chunking scripts. |
| AudioSR | [github.com/haoheliu/audiosr](https://github.com/haoheliu/audiosr) | MIT | Supported (needs chunking for full tracks). |
| MSR | [github.com/theMoro/music_source_restoration](https://github.com/theMoro/music_source_restoration) | Apache 2.0 | Native 50% OLA chunking support. |

## SELF_CHECK
1. Claim: Apollo requires chunking for Kaggle T4 to avoid OOM. Source: Search result [5], [7]. PASS.
2. Claim: AudioSR has an MIT license. Source: Search result [8], [9]. PASS.
3. Claim: MSR supports native chunking via OLA. Source: Search result [12], [15]. PASS.

## OUTBOX
- ID: AGR24
- File: AGR24_GENERALITY_CANDIDATES.md
- Summary: Analysis of generality candidates for restoration (Apollo, AudioSR, MSR) regarding Kaggle T4 chunked inference feasibility.
- Result: 3/3 PASS.
- UNVERIFIED: None.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-18T00:20:00, last ID AGR24)*
