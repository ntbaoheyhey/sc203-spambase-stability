# V3 software and research boundaries

`degradation.py` implements seeded white/pink noise and statistical RIRs.
`statistics_v3.py` implements complete-cell equal-song summaries, the full
endpoint family with Holm adjustment, and validation-based power curves.
`gate.py` implements target-free features and grouped rule/logistic/tree CV.
The test fixtures verify these algorithms, not the research hypotheses.

No eligible cohort, measured N_power, fitted research gate, NARA-WPE adapter,
perceptual metric lock or v3 confirmatory runner has been completed. A curve
from one contrast is not N_power. The old resumable experiment runner is not
a substitute for the prospective one-shot executor. Check readiness without
reading audio using:

```sh
python scripts/v3/preflight.py --out results/v3/<fresh-readiness-id>
```

Exit 2 means blocked; it does not consume test. Non-null lock placeholders
are rejected until their provenance validators exist. Even a CUDA runtime
alone cannot open confirmation. The existing GPU notebook remains legacy,
has not been executed here, and does not implement v3 confirmation.

`make all` runs software checks and retrospective reproduction only.
`final_check.sh --fast` can succeed with research BLOCKED/FAIL; it never prints
ALL PASS. The full audit returns exit 1 while any A–J item is unresolved.
The previous rubric implementation is retained as `final_check_v2.py/.sh`.
Full A–J research criteria currently remain conservative blockers until
the corresponding experiment and evidence validators are implemented.

Exact coverage is checked at 90%; rounded console percentages are not used.
CI uploads the fast audit and all logs. New outputs use exclusive run folders;
before updating the current rubric CSV, its prior contents are copied into
the fresh run folder. No previous research result is overwritten.
