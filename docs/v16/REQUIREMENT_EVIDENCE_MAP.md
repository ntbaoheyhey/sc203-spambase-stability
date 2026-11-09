# Interim requirement/evidence map - not Final Z

This is a snapshot of the v16 acceptance checklist. PASS is restricted to the scope shown; it does not make the project complete. A3 is satisfied by its explicit-failure alternative, while B1 still scores14/21. A12/A19 remain provisional until the last run. No scientific gate changed.

| ID | Status | Verified evidence and remaining work |
|---|---|---|
| A1 | PASS | Startup and completed v15 controllers inventoried; no duplicate/kill recorded.  Evidence: `outputs/v16_20261108T162135Z/startup-inventory.json`; `outputs/v16_20261108T162135Z/v15-completion-ingestion/result.json` |
| A2 | PASS | 15 new full-text readings,11 recent first preprints; all six topic groups. Source hashes rechecked, no new reading claimed.  Evidence: `outputs/v16_20261108T162135Z/research-final/result.json`; `docs/v16/LIT_REVIEW_v16.md`; `docs/v16/LIT_READING_NOTES.md`; historical document revisions: `docs/v16/RESEARCH_RECEIPT_LINEAGE.md` |
| A3 | PASS | Comparison and explicit reasoned FAIL14/21 satisfy the acceptance alternative; the scientific rubric itself remains FAIL. No method-readiness or A/A* efficacy claim. Evidence: `docs/v16/NOVELTY_AND_DIRECTION_DECISION.md`; `docs/v16/RESEARCH_RECEIPT_LINEAGE.md` |
| A4 | PASS | Preregistration and approved amendments precede real fixed/validation scoring; original SHA evidence retained. Fixed progress at this snapshot: 1280/1400. Evidence: `outputs/v16_20261108T162135Z/prereg-commit.json`; `docs/v16/GATE_AMENDMENT_AUTHORIZED.md` |
| A5 | FAIL_ORIGINAL_PROTOCOL_AMENDED | Step0 performed; original KL/PQ parity and lag failures retained. Explicit user approval permits disclosed canonical-runtime comparison, not relabelling checks PASS. Evidence: `docs/v16/GATE_AMENDMENT_AUTHORIZED.md`; `docs/v16/B1_STEP0_CHECKS.md` |
| A6 | IN_PROGRESS | Fixed B1 and all controls running: 1280/1400 durable sample receipts. Complete-cohort metrics, breakdowns, CIs/Holm and Pareto report pending. Descriptive lag implementation passed 26 generated-table controls. Evidence: `docs/v16/B1_TEST_REPORT.md`; `outputs/v16_20261108T162135Z/lag-strata-controls/result.json` |
| A7 | FAIL | All23 baseline fidelity-budget groups and source CIs are present; B1-recovered component absent. Complete B1 recovery only after permitted scoring. Evidence: `docs/v16/FIDELITY_BUDGET.md` |
| A8 | PASS | Both implementations match on identical WAVs; clip-labelled rows rescored on canonical/original/common support with history retained.  Evidence: `docs/v16/CLIP_EVALUATOR_UNIFIED.md`; `outputs/v16_20261108T162135Z/clip-audit-dtypefix/result.json`; `outputs/v16_20261108T162135Z/baseline-reports/clipping_summary.json` |
| A9 | PASS | Source-grouped FAD-vs-n and extrapolation complete with uncertainty/reference-coupling limitations; paper gap not explained.  Evidence: `docs/v16/FAD_SAMPLE_SIZE.md`; `docs/v16/FAD_REFERENCE_COUPLING.md`; `outputs/v16_20261108T162135Z/bootstrap-fad/result.json` |
| A10 | PASS | Run1400 inventory and5600hash receipts,98exact overlaps and per-sample pipeline deviation exist.  Evidence: `outputs/v16_20261108T162135Z/run1400_download_parallel_receipt.json`; `outputs/v16_20261108T162135Z/baseline-analysis/result.json`; `outputs/v16_20261108T162135Z/baseline-analysis/overlap.json`; `docs/v16/OVERLAP_1400_vs_474.md` |
| A11 | PASS | 64official-val sources/256WAV verified; full1T4h reservation retained; conservative0.742789h bound, not exact billing.  Evidence: `outputs/v16_20261108T162135Z/val64-verification/result.json`; `outputs/v16_20261108T162135Z/val64-budget-final/result.json`; `docs/v16/VALIDATION_GENERATION.md` |
| A12 | PASS_TO_DATE | Real selection is confined to the source-disjoint official-val72 cache (64 sources). No complete winner, official freeze or selected-test score exists. Completed selection and committed freeze are enforced before any selected pass. Evidence: `docs/v16/WS5_SELECTED_TEST_EXECUTION.md`; `outputs/v16_20261108T162135Z/b1-official-validation/binding.json` |
| A13 | PASS | fANOVA and PED-ANOVA computed on all completed original trials in each of five folds: 150 allocations, 148 complete, two retained failures. Read-only snapshot leaves the active controller unchanged. Supplemental importance does not authorize freeze. Evidence: `docs/v16/WS5_COMPLETED_TRIAL_ANALYSIS.md`; `outputs/v16_20261108T162135Z/completed-validation-analysis/result.json`; `outputs/v16_20261108T162135Z/completed-validation-report/review.json` |
| A14 | PASS_PARTIAL_ORACLE | True-parameter stable-EQ inverse scored on all21 predeclared official-val sources. All six labels and normalization strata, scalar/PQ/MR-STFT/LSD, source intervals, attributes and clipping are reported. Full-level/all-effect inversion remains unavailable. Evidence: `docs/v16/C_ORACLE_PILOT.md` |
| A15 | PASS_TECHNICAL_DELIVERY | Real B1-0 listening kit: 24 main + 2 training plus 7 separate exploratory items; 217 WAVs, 8 VI/EN configurations and 228 browser checks passed. No human sessions; user recruits. Evidence: `docs/v16/listening_kit/delivery-qa.json`; `docs/v16/listening_kit/OPERATOR.md` |
| A16 | PASS | Separate MD/PDF delivered before deadline;4pages visually reviewed; unchanged delivered bytes verified.  Evidence: `outputs/v16_20261108T162135Z/d1-push-verified.json`; `outputs/v16_20261108T162135Z/ta-addendum-d1-v2/review-v3.json` |
| A17 | FAIL | One68.7167minute gap between committed semantic handoffs exceeds60; none exceeds75 within v16. Keep cadence going; do not erase historical noncompliance or infer idle time. Evidence: `outputs/v16_20261108T162135Z/resume-checkpoint-1712.json`; `docs/v16/OPERATIONAL_DEVIATIONS.md` |
| A18 | FAIL | Current restrictions retained; historical absolute-path publication violation prevents a full historical PASS. Reverify current privacy/draft status at publication and FinalZ; no claim of perfect historical compliance. Evidence: `docs/v16/OPERATIONAL_DEVIATIONS.md` |
| A19 | PASS_TO_DATE | Current reports separate verified facts from hypotheses; P1-full329 explicitly official-test exploratory.  Evidence: `docs/v16/V15_RECEIPT_INGESTION.md`; `docs/v16/NOVELTY_AND_DIRECTION_DECISION.md`; `docs/v16/PAPER_ROADMAP_v3.md` |
| A20 | PENDING | Current time is before09Nov13:00Z; this is an interim map, not FinalZ. Continue authorized independent work; FinalZ requires line-by-line backlog and final acceptance/report at cutoff or realSTOP. Evidence: `docs/v16/HANDOFF_v16.md` |

## Current execution and remaining work

The explicit KL/PQ/lag amendment is active. No human approval is blocking B1.
Continue the original fixed and validation campaigns, preserve failed slots and
ambiguous calls, finish complete-cohort analysis and importance, and freeze only
a complete positive feasible validation choice. Keep every original criterion.
No completed scientific verdict is implied by software or listening-kit QA.

B1/selected analysis and lag-stratum adapters have completed software review.
Retained validation artifacts and an official freeze still require the real study
to finish. Original 4600 fixed-test Holm slots remain unchanged; the selected
family has 2300 slots and no joint-family error-rate claim.

Encumbered ledger: 35.495520382 T4-h; no new GPU allocation. Historical handoff
and absolute-path deviations remain recorded. Final Z is still due at 13:00Z.
