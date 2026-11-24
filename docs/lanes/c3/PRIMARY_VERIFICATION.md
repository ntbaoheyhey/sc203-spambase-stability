# C3 independent primary verification

These results verify the frozen source tables; waveform rescoring and independent FAD remain pending.
Private Kaggle ref: vanthinhh/sc203-c3-primary-r1; source commit: b5da0fa3518fcd8b8f56e993c3b9adaf054cf2a6.
Result: outputs/lanes/c3/jobs/c3-primary-r1/collected/c3-primary/result.json; SHA256 9cabbd76607c1cd7aeaada756fa0b205709304baad131ec38e2dafcf0374b37f.
C1 analysis implementation was not read or imported. All arithmetic ran on Kaggle.

| Scope | Observed result | Limit |
|---|---|---|
| K1+ scalar intervals | {'MATCH_INDEPENDENT': 12} | Both raw and aligned; full five-gate WIN still needs FAD |
| H1 scalar intervals | {'MATCH_INDEPENDENT': 72} | Three locked contrasts; full five-gate WIN still needs FAD |
| H2-G | MATCH_INDEPENDENT; 42 entries | Original metadata archive; no quality/runtime extrapolation |
| H1 structural | MATCH_INDEPENDENT; 64 sources | Identical plan/alias on this input length, not equivalence at arbitrary lengths |

## Runtime

| Study / contrast | Result |
|---|---|
| k1 / per_arm/S_on | MATCH_WITHIN_MC; point_match=True |
| k1 / per_arm/S_off | MATCH_WITHIN_MC; point_match=True |
| k1 / per_arm/S_fix | MATCH_WITHIN_MC; point_match=True |
| k1 / S_on-S_off/seconds | MATCH_WITHIN_MC; point_match=True |
| k1 / S_on-S_off/mean_source_relative_delta | MATCH_WITHIN_MC; point_match=True |
| k1 / S_fix-S_off/seconds | MATCH_WITHIN_MC; point_match=True |
| k1 / S_fix-S_off/mean_source_relative_delta | MATCH_WITHIN_MC; point_match=True |
| h1 / per_arm/S_off | MATCH_INDEPENDENT; point_match=True |
| h1 / per_arm/S_on | MATCH_INDEPENDENT; point_match=True |
| h1 / per_arm/P5 | MATCH_INDEPENDENT; point_match=True |
| h1 / P5_minus_S_off | MATCH_INDEPENDENT; point_match=True |
| h1 / S_on_minus_P5 | MATCH_INDEPENDENT; point_match=True |
| h1 / S_on_minus_S_off | MATCH_INDEPENDENT; point_match=True |

K1+ intervals satisfy the prespecified 20-run Monte Carlo tolerance. Exact point reproduction does not prove hardware parity.

## H5 target family

| Claim | n | Adjusted p | Result | Target conclusion |
|---|---:|---:|---|---|
| K1+ | 64 | 0.001199880012 | MATCH_INDEPENDENT | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K2 | 56 | 0.001199880012 | MATCH_INDEPENDENT | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K3 | 56 | 0.591540845915 | MATCH_INDEPENDENT | NOT_REJECTED |
| K5 | 56 | 0.00639936006399 | MATCH_INDEPENDENT | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K7a | 56 | 0.034796520348 | MATCH_INDEPENDENT | TARGET_SUPERIORITY_SURVIVES_HOLM |
| K7b | 56 | 1 | MATCH_INDEPENDENT | NOT_REJECTED |

All twelve endpoint bootstrap-t statistics, exceedance counts and p-values match. This does not establish composite WIN family-wise error control. Original verdicts are unchanged.

## Remaining checks

Independent FAD, selected waveform PQ/ViSQOL rescoring, H3/H4/H7/H2-Q, released test60, cluster sensitivity, manuscript review and clean reproduction remain open.
Post-hoc leave-one-out values are retained in the result but are not a re-test of the full composite WIN gate.
