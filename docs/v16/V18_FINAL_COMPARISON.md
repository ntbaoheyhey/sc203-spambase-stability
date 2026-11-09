# v18 final validation comparison and selection

The original 150 trial slots are resolved: 148 COMPLETE + 2 FAIL, with 30 per
source fold. The fixed final union has 147 EVALUATED + 3 UNAVAILABLE under the
explicit user amendment. No new Optuna suggestions, repeat lost calls or test
dependent selection occurred. The final comparison does not append trial events.
See V18_STATE_CHECK.md for the journal audit and the 112-to-124 timeline.

## Lost requests and missingness

| Original slot | Inner status | Missing sample / branch | Final status | Cause |
|---|---|---|---|---|
| 0 | FAIL | 1879522_deg3 / B1-C | UNAVAILABLE | Attempt 0001 storage guard interrupted persistence; stale fixed-category reservation double-charged concurrent growth. |
| 4 | FAIL | 1322093_deg1 / B1-0 | UNAVAILABLE | Attempt 0002 second capacity guard refusal; original incompressible whole-campaign reservation exceeded available margin before realized savings were credited. |
| 37 | COMPLETE | 1558414_deg2 / B1-0 | UNAVAILABLE | Attempt 0008 user STOP arrived 0.947 s after durable metric intent and before persisted result. |

Each request has an intent but no result/complete marker. Retained render bytes
or other samples cannot establish the missing result, so repeating the call would
break the unconditional no-repeat rule. No value is imputed. Slots 0 and 4 have
no completed inner-CV objective or completed inner-fold evaluation artifact:
their position in a top region is **not assessable**, not assumed poor. Their
partial per-file metrics do not constitute a comparable fold score.

Slot 37 ranks 26/30 by its original fold-1 completed inner-CV SSIM objective (0.678622072); it is outside that fold's top quartile and is infeasible. This rank is descriptive only, never a reason for exclusion. Its lost final score remains unknown.

- Slot 0: config `{"alpha": 0.5060545094864911, "clamp_factor": 20, "frequency_width": 3, "time_width": 9, "transfer": "B1-0"}`; SHA256 `d652896180c36b3b77a25f8ab41510454614acdec66616a08b7f7a180a55c3f7`.

- Slot 4: config `{"alpha": 0.906104949647526, "clamp_factor": 10, "frequency_width": 5, "time_width": 9, "transfer": "B1-0"}`; SHA256 `c4ea931ad9d4f4ed940e5f30ea1c53fc0a80480fe4fb4429d395e82db1ee0ca3`.

- Slot 37: config `{"alpha": 0.7753897217546442, "clamp_factor": 10, "frequency_width": 1, "time_width": 9, "transfer": "route"}`; SHA256 `dd9721f0fa9e076fcfd1be5aaf05df039130275c5349043ec63114ed4c520af8`.

Exact intent/render pins and recovery evidence are in validation-final-availability-audit/result.json, validation-budget-interruption-recovery/, validation-second-budget-recovery-v2/, and v18/state-check.json under the output root. The approved third request is documented in V18_FINAL_AVAILABILITY_AMENDMENT.md. Missingness may affect selection; no unbiased missing-data claim is made.

## Selected method

C*: `{"alpha": 0.7985620064527081, "clamp_factor": 30, "frequency_width": 5, "time_width": 3, "transfer": "B1-0"}`. Config SHA256 `d796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe`. Label: **EXPLORATORY**. Candidate evidence SHA256 `9e03a6e67b65b77a9482b600e401e74cbc54f7994d2c01488b2f68c18e7a79b9` (canonical content hash, without file newline).

The controller uses the unchanged feasible maximum-mel-SSIM rule and tie order. Validation after selection is optimistic; the outer-CV procedure estimate is the honest selection-procedure estimate, although this validation cohort had prior pilot exposure. The outer estimate evaluates five fold-specific choices, not C* itself.

| Quantity | Selected validation (optimistic) | Outer CV (procedure estimate) |
|---|---:|---:|
| ssim | 0.921781782 | 0.841656410 |
| delta_ssim | 0.288094498 | 0.207969126 |
| pq | 7.832677947 | 7.822814253 |
| delta_pq | 0.025868873 | 0.016005178 |
| kl x1000 | 0.501162289 | 0.578269350 |
| baseline_kl x1000 | 0.608125436 | 0.608125436 |
| Mean target guard | 0.011224515 | 0.015311713 |
| Compression guard | 0.000000000 | 0.084532643 |
| Feasible | True | False |

All observed attributes, with unchanged fitting-only normalization:

| Label | n / sources | Selected guard | Outer guard | Eligible per-label guard |
|---|---:|---:|---:|---|
| clarity | 3 / 3 | 0.000000000 | 0.000000000 | False |
| boom | 3 / 3 | 0.000000000 | 0.000000000 | False |
| airy | 4 / 4 | 0.000000000 | 0.043485223 | False |
| bright | 4 / 4 | 0.133600464 | 0.050310908 | False |
| dark | 4 / 4 | 0.000000000 | 0.000013254 | False |
| mud | 4 / 4 | 0.001093710 | 0.004960230 | False |
| warm | 5 / 5 | 0.000000000 | 0.000000000 | False |
| vocal | 4 / 4 | 0.000000000 | 0.000000000 | False |
| mic | 3 / 3 | 0.000000000 | 0.000000000 | False |
| xband | 6 / 6 | 0.000000000 | 0.000438302 | False |
| comp | 28 / 27 | 0.000000000 | 0.084532643 | True |
| punch | 9 / 9 | 0.000000000 | 0.000000000 | False |

Frozen full-validation fitting details:

```json
{
  "config": {
    "alpha": 0.7985620064527081,
    "clamp_factor": 30,
    "frequency_width": 5,
    "time_width": 3,
    "transfer": "B1-0"
  },
  "routes": {},
  "denominators": {
    "airy": 0.0023584498998768886,
    "boom": 0.2532524313442534,
    "bright": 0.009668725142631526,
    "clarity": 0.009732495043271316,
    "comp": 0.03792459151975412,
    "dark": 0.08221109796006085,
    "mic": 0.16624506852691967,
    "mud": 0.4915200201115779,
    "punch": 0.14009073671336947,
    "vocal": 0.24012273437051201,
    "warm": 0.4797339895638736,
    "xband": 0.14558531991492693
  },
  "selection_sources": [
    "1070672",
    "1083187",
    "1155340",
    "1222343",
    "1233672",
    "1246028",
    "1247660",
    "1282930",
    "1307331",
    "131448",
    "1322093",
    "1329630",
    "1332993",
    "1361099",
    "1388733",
    "1393377",
    "1406086",
    "1440382",
    "1440745",
    "1446052",
    "1458848",
    "150207",
    "1507582",
    "1508579",
    "1516185",
    "1528570",
    "1544697",
    "1558414",
    "1559122",
    "1581306",
    "160495",
    "1606051",
    "1640100",
    "1666469",
    "1689626",
    "1689841",
    "1715128",
    "1717201",
    "1745750",
    "1806770",
    "1811458",
    "1824294",
    "1832901",
    "1843852",
    "1844532",
    "1848905",
    "1857331",
    "1859950",
    "1869332",
    "1879522",
    "1891022",
    "1901991",
    "1936136",
    "1937073",
    "1987830",
    "1988772",
    "2058351",
    "2062638",
    "2067814",
    "2207238",
    "2214473",
    "26325",
    "413553",
    "632410"
  ]
}
```

Seven validation-absent labels: **small, big, mix, real, volume, stereo, clip**. They remain a separate test stratum; no validation normalizer is invented for them. Smaller observed groups remain reported even when below the 10-sample/5-source guard threshold.

## Official importance

Official importance is exactly identical to the completed-trial snapshot in WS5_COMPLETED_TRIAL_ANALYSIS.md. Both estimators use all completed trials, including infeasible ones, and the original inner-CV SSIM objective. Importance for fidelity does not establish importance for satisfying constraints.

| Parameter | fANOVA mean ± SD | PED-ANOVA mean ± SD |
|---|---:|---:|
| transfer | 0.360969 ± 0.166054 | 0.121811 ± 0.166103 |
| alpha | 0.530664 ± 0.228514 | 0.626947 ± 0.216746 |
| time_width | 0.029371 ± 0.035210 | 0.058147 ± 0.027015 |
| frequency_width | 0.048289 ± 0.067233 | 0.061081 ± 0.035146 |
| clamp_factor | 0.030708 ± 0.034838 | 0.132013 ± 0.071650 |

The fold/seed variation is confounded; 30 allocations per fold limit stability. The complete official fold estimates, raw importances, warnings, counts and feasible counts are retained in b1-official-validation/importance.json.

## Outcome and evidence

V18_COMP_GUARD_DIAGNOSIS.md finds no measurement bug using guard-independent synthetic controls, metadata/hash checks, and all 28 validation compression samples. Keep the original outer-CV guard failure; C* is exploratory. No threshold, search-space, route rule, seed, fold, KL/PQ/lag amendment or 1e-6 tolerance changed. No B1 test metric was opened before this report; no C* test score exists. No GPU work occurred.
