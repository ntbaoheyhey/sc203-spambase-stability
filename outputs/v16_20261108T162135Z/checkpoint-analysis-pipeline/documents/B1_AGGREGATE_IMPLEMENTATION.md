# Aggregate analysis implementation — synthetic verification only

The FAD and target-guard layer is now implemented in `scripts/v16/b1_complete_analysis.py`, building on the scalar contract and `b1_aggregate_statistics.py`. It has not analyzed real B1 audio and does not open Step0 or external-parity gates. The earlier scalar-only report remains a historical implementation snapshot.

Every embedding is joined by sample ID, source ID and branch. Duplicate, absent, extra, nonfinite or mismatched-dimension vectors stop analysis. The complete set contains nine registered branches and clean for every sample. The oracle embedding follows the branch chosen by mel-SSIM for that sample; its FAD is labelled an oracle diagnostic, not an independently optimized FAD bound. Original input order is not trusted.

All 23 registered groups are retained, including absent groups. The code computes point FAD for every branch and the SSIM oracle. Paired FAD contrasts use the same source draws for method and comparator, retaining all variants of each selected source. Groups with identical membership reuse computation without disappearing from the report. No per-file FAD is invented. Small or absent groups remain unresolved where inference is unavailable.

The guard uses the previously verified positive-part-after-attribute-mean definition. Each bootstrap draw re-estimates descriptive input denominators from its resampled sources. If any draw loses an attribute present in the original group or has an unresolved denominator, the interval is withheld rather than silently dropping that draw or changing the set of averaged attributes. Point guard values, eligibility and small-group counts remain separately visible. Frozen official-validation denominators are supported in the lower-level guard function; this fixed-test report is not the selected-configuration evaluator.

The 4,600-slot Holm family is preserved. FAD has no fabricated inferential p-value, so its 184 slots remain reserved internally at p=1 and displayed as non-estimable. FAD/guard percentile intervals are descriptive, not simultaneous or corrected for finite-sample/rank bias. A complete table is not a seven-criterion method verdict.

Verification uses constructed four-dimensional embeddings and fabricated metric tables only:

- Aggregate bootstrap unit controls: 13/13 PASS, including a known translated-distribution FAD difference, identical paired source draws and missing-attribute support handling.
- Integrated tables: 21/21 PASS, including arbitrary embedding-record permutation, all comparator/oracle rows, known FAD and guard values, source counts, full multiplicity accounting, fail-closed real-data gates and invalid-input rejection.

These counts establish implementation behavior, not B1 efficacy. No validation trial, chosen configuration, dataset B1 score or new GPU hour was produced.

Evidence: `outputs/v16_20261108T162135Z/b1-aggregate-controls-v2/` and `b1-complete-analysis-controls/`. The original failed first aggregate control is retained; the v2 result does not erase it. The source used by the v2 controls is archived with its verified original hash in `checkpoint-aggregate-transform/source-at-launch/` because the subsequently hardened implementation adds input rejection.
