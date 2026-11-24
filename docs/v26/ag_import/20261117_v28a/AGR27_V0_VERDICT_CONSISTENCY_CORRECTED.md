# AGR27_V0_VERDICT_CONSISTENCY_CORRECTED.md
Corrected audit of V0 consistency.

| Claim | Source/File/Line | Verification |
|---|---|---|
| V0 KILL status | `docs/v28/V_TRACK.md`:7 | `226c49548f8808b0adf939652a244f83c2ee657562ce2a3d9c573a9121893dbf` (at 2026-11-17T18:14:36Z) |
| V0 control contrast | `docs/v28/V_TRACK.md`:30 | `source-contrasts.jsonl` verified via aggregate manifest |
| Gate condition | `docs/v28/V0_DIAGNOSTIC.md`:1 | Prereg locked before diagnostic inference |

*Note: SHA256 verified at time of reading.*

## SELF_CHECK
1. Claim: V0 diagnostic status is KILL. Source: `V_TRACK.md`. PASS.
2. Claim: Control contrast values mapped from source. Source: `V_TRACK.md` tables. PASS.
3. Claim: Gate conditions locked. Source: `V0_DIAGNOSTIC.md`. PASS.

## OUTBOX
- ID: AGR30
- File: AGR27_V0_VERDICT_CONSISTENCY_CORRECTED.md
- Summary: Corrected consistency audit for V0 diagnostic route.
- Result: 3/3 PASS.
- UNVERIFIED: N/A.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-18T02:20:00, last ID AGR-30)*
