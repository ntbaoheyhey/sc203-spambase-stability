# Proposed B1 gate amendment — NOT AUTHORIZED, NOT ACTIVE

Prepared 2026-11-08 19:23Z. This document is reviewable before any B1 score. It changes neither a success threshold nor a selected configuration. The original gates remain in force unless the user explicitly approves this amendment; no timeout or absence of reply counts as approval.

## Why a decision is needed

Prompt v16 WS1 requires baseline parity at `1e-6` relative on at least 50 samples and says to stop new-branch scoring if that fails. WS3 Step0 blocks B1 when cross-correlation lag exceeds one sample for more than 1% of files. Both presently fail. The existing authorization to execute B1 does not authorize silently weakening either condition.

The 50-sample baseline audit matches mel-SSIM and attributes but fails 139 KL checks. All input WAV hashes and metric-function ASTs are verified; reported package versions match. The maximum discrepancy is 0.0001834631 in KL×1000. Controlled arithmetic/layout/CPU-dispatch probes change the discrepancies but do not reconstruct the original results. Two original audited KL values are slightly negative, consistent with a numerical limitation of the float32 computation; the exact cross-runtime cause is still unverified. No fitted correction or error tolerance derived from the observed maximum is proposed.

Raw timing flags are 387/1400, versus 14 allowed. A common L/R delay correction still leaves 142 and was not adopted. Official-val diagnostics show that a pure delay is not a sufficient account of the phase differences. Two known-EQ synthetic controls exceed one correlation-lag sample with no delay line. For the four flagged stable-EQ validation files, all eight channels are closer to the expected inverse-EQ phase: median phase error 0.4488 rad against zero phase, 0.1503 rad against inverse EQ. This supports a phase-change explanation for some cases, not a proof that all timing differences are benign.

## Exact proposal for explicit approval

1. **Preserve original failures.** Keep the original parity and timing receipts, preregistration and D1 snapshot unchanged. Report the experiment as an amended protocol and retain the original A5/A6 exceptions in acceptance reporting.
2. **Use one canonical scoring runtime for a fair new comparison.** Run the unchanged upstream mel/KL/attribute functions in one pinned local runtime for every new branch and every comparator on the same committed common support. Recompute those comparison-baseline scores explicitly because the original table used original branch lengths. Keep teammate table values as the main reproduction; do not replace them or label the new table exact reproduction. Recheck same-runtime repeatability, input hashes, identity controls and the 50-sample external audit before scoring. Publish the KL discrepancy rather than treating it as a PASS at `1e-6`. No target-dependent correction or rescaling is allowed.
3. **Measure timing without forcing waveform phase agreement.** Keep X, V and S at their original relative timing on the committed common prefix. Do not shift L/R separately, warp audio, discard flagged sources or use C for alignment. Retain raw lag, coherent phase and all flagged-file counts as diagnostics and report results separately for flagged/unflagged strata in addition to every registered breakdown. The raw-lag threshold would become a reported unresolved limitation rather than an automatic veto on this fixed-formula experiment. Any demonstrated export-level delay or format error would still block scoring until corrected.
4. **Keep B1 and the win rules fixed.** Use the registered Hann2048/hop512 formula, eps, ratio clamp, PCM16 export and all comparators. Keep all seven success criteria and their thresholds unchanged, including source bootstrap, Holm, copy/blend controls, PQ/KL, target guard and comparison with residual λ=1. A favorable fidelity result cannot suppress the phase or parity limitations.
5. **Preserve test hygiene.** No tuning or choosing B1-0 versus B1-C on official test. Parameterized selection remains on official validation only, with source CV and a committed freeze before one selected-configuration test score. The current 64-source cache covers only EQ/Dynamics; unsupported routes default to S unless more official-val evidence is authorized and generated within budget.

The scientific tradeoff is explicit: this permits a bounded, fully disclosed B1 experiment despite two unresolved reproduction checks. It does not prove exact numerical equivalence or physical alignment, and a measured win would have to be described with those limitations. Declining the amendment leaves B1 unscored while source tracing, implementation, research and design work continue.

## Evidence available for review

- `B1_STEP0_CHECKS.md` and `PREREG_v16_B1_SUPPORT_AMENDMENT.md`.
- `outputs/v16_20261108T162135Z/original-scorer-audit/result.json`.
- `outputs/v16_20261108T162135Z/parity-numerical-probe/{records,result}.json`.
- `outputs/v16_20261108T162135Z/operator-provenance-val/{records,result}.json`.
- `outputs/v16_20261108T162135Z/alignment-eq-phase-val/{records,result}.json`.
- `C_ORACLE_PILOT.md` for normalization and operator limits.

Authorization status: **PENDING — no implementation of this amendment is active**.
