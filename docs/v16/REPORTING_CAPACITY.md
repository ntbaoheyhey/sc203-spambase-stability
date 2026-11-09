# Reporting cost and remaining-time uncertainty

At 2026-11-09 02:32Z, 290/1,400 fixed samples had durable receipts. Completion
rates in the preceding 15/30/60 minutes were 100/108/109 samples per hour.
At those rates, the remaining scoring alone would take approximately
10.2–11.1 hours. These are recent-window projections, not a completion promise;
they exclude analysis, visual review and any selected test pass.

The existing FAD estimator was timed separately on generated 512-dimensional
arrays while both scorers remained active. Five repeated calls per size were
bit-identical within the report runtime (NumPy 1.26.4 / SciPy 1.14.1):

| Generated rows | Median seconds per existing FAD call |
|---|---:|
| 64 | 0.0524 |
| 200 | 0.0524 |
| 700 | 0.0911 |
| 1,400 | 0.0791 |

The registered bootstrap evaluates six method/comparator branches per draw,
1,000 draws per distinct cohort and up to 23 reported groups. Multiplying the
observed median range gives roughly 7,226–12,571 seconds of serial FAD work.
An ideal four-worker division would be about 30–52 minutes, before guard
resampling, score verification, report export, contention and visual review.
Identical group memberships may share work. This calculation is not a measured
parallel speedup or a full-cohort runtime benchmark.

Consequently, a fully reviewed B1 report by 13:00Z is uncertain even if sample
scoring reaches 1,400 around the cutoff. The 13:00Z Final Z must report the actual
state. No sample, bootstrap draw, comparator, Holm slot or criterion is removed
to satisfy an estimate. No numerical implementation or active scorer changed.

Evidence: `outputs/v16_20261108T162135Z/report-cost-benchmark/{intent,result}.json`.
This is synthetic performance planning; it creates no official scientific score
and uses no new GPU hours.

A stored follow-up at02:35Z records294completions,107samples/hour over the
preceding hour and10.34projected remaining scoring hours. Evidence:
`outputs/v16_20261108T162135Z/campaign-observation-resume-0235/result.json`.
The snapshot is not atomic across the two active workers.

Metadata clarification: the first observer receipt named its list of opaque
receipt-file stems `fixed_sample_ids`; those values are file identifiers, not
dataset source/variant IDs. Subsequent observations use `fixed_receipt_stems`.
The old receipt is retained unchanged, and all completion counts are unaffected.

## Continuation at 2026-11-09 05:34Z

The post-recovery observation records 585/1,400 fixed completions, with 55
validation allocations (52 complete, two historical failures and one pending).
The 15/30/60-minute fixed rates are 104/74/87 samples per hour, projecting
7.84/11.01/9.37 further hours for scoring alone. The longer windows include the
05:10Z storage interruption; even the 15-minute rate is only a short-window
estimate. They do not establish a completion time or a scientific outcome.

Free space is 126,796,570,624 bytes (118.09 GiB). Both existing controllers are
active under the reviewed bounded-storage continuation; no process was replaced
or new Kaggle work launched. The observer now records free bytes alongside the
counts, without reading scores or changing the active scorers. No full-campaign
disk guarantee is inferred from available space. The 15 GiB headroom, per-write
guards and category ceilings remain in force.

There are approximately 7.43 hours until the 13:00Z reporting cutoff. A complete
reviewed result by that cutoff is therefore at risk. Final Z will distinguish
unfinished scoring/statistics from a negative scientific result and preserve
any still-running authorized process. Evidence:
`outputs/v16_20261108T162135Z/campaign-observation-capacity-0540/result.json`
(the receipt's UTC field, not the observation label, is the measured time).
