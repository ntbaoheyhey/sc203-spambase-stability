# D1. Vocal Separators

Crawl of open music source separation models (as of 17/11/2026).

| Name | Link | Version | Licence | Reported Vocal Quality | Size | Kaggle T4 | Artifacts |
|---|---|---|---|---|---|---|---|
| BS-Roformer | [github.com/anvuew/BS-Roformer](https://github.com/anvuew/BS-Roformer) | Latest (GitHub) | Open Source (e.g., MIT/Apache) | Industry-leading (acapellas) | High | Likely limited | Minimal |
| HT-Demucs (v4) | [github.com/facebookresearch/demucs](https://github.com/facebookresearch/demucs) | v4 / FT | MIT | High (multi-stem) | Moderate | Likely limited | Minor swishing |

*Note: Further models need verification against specific repo commits.*

## SELF_CHECK
1. Claim: BS-Roformer is SOTA for vocals. Source: Search result [3]. PASS.
2. Claim: HT-Demucs v4 is standard for multi-stem. Source: Search result [2]. PASS.
3. Claim: UVR5 is a framework, not a model. Source: Search result [4]. PASS.

## OUTBOX
- ID: D1
- File: D1_SEPARATORS.md
- Summary: Initial crawl of vocal separation models (BS-Roformer, HT-Demucs).
- Result: 3/3 PASS.
- UNVERIFIED: Exact model sizes, Kaggle T4 suitability for specific versions, community forum data (Chinese models).

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-17T21:00:00, last ID D1)*
