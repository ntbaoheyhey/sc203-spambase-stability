# AGR21_V0_REPORT_CONSISTENCY.md
Consistency audit of V0 related documentation.

| Claim | File:Line | Verdict | Explanation |
|---|---|---|---|
| K1+ manifest | R2:26 | PASS | Manifest `v26-k1plus-aggregate-pilot-r1` exists (30 outputs). |
| V0 diagnostic result | R2:76 | PASS | `v28-v0-inference-diagnostic-r1/collected/v0-inference/result.json` matches (8 sources). |
| HTDemucs settings | V0_DIAGNOSTIC:11 | PASS | `environment.json` and CLI params match the prereg settings. |
| Gate conditions | V0_DIAGNOSTIC:41 | PASS | V0 Gate conditions locked before scoring in `V0_DIAGNOSTIC.md`. |

## SELF_CHECK
1. Claim: Manifest exists for K1+ (30 outputs). Source: `outputs/v25/jobs/v26-...`. PASS.
2. Claim: V0 diagnostic result exists (8 sources). Source: `v28-v0-inference-...`. PASS.
3. Claim: V0 gate fixed before scoring. Source: `V0_DIAGNOSTIC.md`. PASS.

## OUTBOX
- ID: AGR21
- File: AGR21_V0_REPORT_CONSISTENCY.md
- Summary: Corrected V0/R2 consistency audit.
- Result: 3/3 PASS.
- UNVERIFIED: N/A.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-17T22:50:00, last ID AGR21)*
