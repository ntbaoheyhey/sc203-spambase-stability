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

## Disk-growth observation at 05:48Z

Between 559 and 608 durable completions, fixed-output allocated bytes rose from
60,892,651,104 to 66,324,022,304: about 110.84 MB per completed sample. This
includes the partly rendered current sample, so the quotient is not an exact
per-sample cost. No audio, score values or archive contents were read.

If the remaining 792 samples consume that recent mean, projected free space
after scoring is about 33.59 GiB, below the current rolling requirement of
38.85 GiB. That approximation would place a reservation stop around the last
51 samples. It is a planning warning, not a predicted failure time: compression,
the partial sample, validation writes and unrelated disk writers can change it.
No future compression credit was applied to either active execution gate.

If an actual refusal occurs, preserve the receipts and diagnose the exact
remaining writes. Review an upper bound for the remaining fixed tail and any
completed-validation retention obligations before proposing a continuation.
Do not edit pinned live budget modules, replay scores, remove research outputs,
shrink the cohort or relax the 15 GiB headroom to satisfy this projection.
This observation supplies no permission to bypass the current guards.

Evidence: `outputs/v16_20261108T162135Z/disk-growth-observation/result.json`;
the source, prospective intent, prior storage pin and registry entry are retained.
The two current scorers continue unchanged.

## Selected-test storage is a separate gate

The 06:58Z metadata audit checked the committed selected-test capacity predicate
without importing a scorer or reading metric values. Before an empty selected
campaign can start, `b1_selected_execution.py` requires 36 GiB for its retained
outputs plus 15 GiB headroom: 51 GiB of actual free space. A completed fixed
campaign and committed validation-selected freeze are separate prerequisites.

The historical 05:48Z projection above leaves 33.59 GiB after fixed scoring,
about 17.41 GiB below that initial selected-test requirement. This is a forecast,
not an observed refusal. It excludes later validation, selected-validation
retention, report and external writes. The measured 101.3 GiB free at 06:58Z
does not reserve that space for a future selected test while fixed outputs grow.

Recheck actual capacity after the prerequisites complete. Selected-validation
retention also has its own budget gate; this calculation does not clear it.
Do not infer that all remaining work fits because fixed scoring is running.
If the actual selected-test preflight refuses, preserve the chosen configuration
and all existing outputs, record the measured shortage, and continue independent
reporting. A disk refusal cannot justify choosing a different candidate,
deleting research outputs, dropping samples or reducing the 15 GiB headroom.

Evidence: `outputs/v16_20261108T162135Z/selected-capacity-forecast/{intent,result}.json`.
The audit changes no capacity check, active process, audio, metric, trial or
GPU allocation. There is no selected configuration or selected campaign yet.

## Free-space increase observed at 07:16Z

The disk now reports 162,641,174,528 free bytes (151.47 GiB), independently
confirmed by the filesystem report. This is a substantial increase from the
07:10Z observation, despite continued fixed-output growth. Its cause has not
been determined; this continuation removed no research output and attributes
no cleanup action to itself.

At 765 completed fixed samples, retained fixed allocation is 83,506,970,848
bytes. Growth since the 608-sample observation averages 109.45 MB per completion.
If that mean persists for the remaining 635 samples, the refreshed estimate
leaves 86.75 GiB free, approximately 35.75 GiB above the selected-test initial
51 GiB requirement. This supersedes the earlier shortage forecast for current
planning, while retaining the original observations unchanged.

It remains a descriptive estimate: it includes partial-sample allocation and
excludes future validation, retention, statistics and unrelated writes. Neither
the 8 GiB rolling window nor the 15 GiB headroom changed. The separate actual
selected-test preflight is still required after selection/freeze and fixed
completion. No future compression credit or guaranteed finish is inferred.

Evidence: `outputs/v16_20261108T162135Z/capacity-refresh-free-space-increase/`.

## Progress at 08:04Z

The retained metadata observation has 844/1,400 fixed receipts and 94 allocated
validation slots (91 complete, two preserved failures, one pending). Three
outer folds have result files; fold allocations are [30, 30, 30, 4, 0]. The
original 150-slot journal continues, with no final selection or freeze.

Fixed completion rates over 15/30/60 minutes are 104/98/99 samples per hour.
The remaining 556 samples project to 5.35–5.67 scoring hours, compared with
4.92 hours until the 13:00Z reporting cutoff. These rates make a fully reviewed
report by cutoff unlikely; they are estimates, not a promise of completion
time. Statistics, verification, visual review, interruptions and selected test
are additional work. No sample or analysis is removed to meet the clock.

Actual free space is 151.24 GiB. An observational system check found both
scorers using approximately one CPU core each and no recorded thermal or
performance warning. No process was changed. Neither this free-space value
nor current CPU utilization establishes future completion or selected capacity.

Evidence: `outputs/v16_20261108T162135Z/campaign-observation-semantic-0805/result.json`.

## 09:03Z continuation observation

At 09:02:57Z, 943/1400 fixed completions remain on the original campaign.
Recent rates 108/104/103 samples per hour project 4.23–4.44 more scoring hours,
excluding reporting and any selected test, against 3.95 hours to cutoff.
Validation has 110/150 allocations (107 complete, two historical failures, one
active); three outer evaluations are complete. Free space is 139.96 GiB.
This is an operational forecast, not a result or a change to trial limits.
Evidence: `outputs/v16_20261108T162135Z/campaign-observation-semantic-0903/result.json`.

## 10:56Z continuation observation

At 2026-11-09T10:56:08.914786+00:00, fixed completion was 1140/1400 and validation
had 143/150 allocations ({'FAIL': 2, 'COMPLETE': 140, 'INTENT': 1}). Four outer
folds have result files. The unchanged 15/30/60-minute rate observations
(100/102/102 samples/hour) project 2.55–2.60 remaining scoring hours,
excluding analysis, verification, visual review and any selected test. Only
2.06 hours remain to the 13:00Z reporting cutoff. Free space is
119.31 GiB; this is an observation, not a storage reservation.
No scorer or scientific protocol changed. Evidence: `outputs/v16_20261108T162135Z/campaign-observation-semantic-1056/result.json`.
