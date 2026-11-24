# H7 — bảng aggregate Kaggle đã verified

Render 2026-11-19T18:03:03.925067+00:00. Các số và quyết định dưới đây được sao chép từ result đã verified; không tính lại CI, metric, bootstrap hoặc verdict trên Mac.

[Result gốc](../../../outputs/v25/jobs/v30-h7-aggregate-r1/collected/h7-aggregate/result.json) · [Proof](../../../outputs/v30/provenance/v30-h7-aggregate-r1_verified.json) · [Prereg](../prereg/H7.md).

Result SHA256 `aed324327227163a1000db446831c09d4cb1e71135b582e39ca88bb60748889f`; ref `hoangan269/sc203-v30-h7-aggregate-r1`; cohort `9d3f103ecf3c5483a815f728be2b53c802c346d56dacec86cf2c4321991765fb`; n=64 TRAIN tái dùng. 10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.

## Quyết định từ worker, không diễn giải lại gate

```json
{
  "verdict": "COMPLETE_SECONDARY",
  "coverage_complete": true,
  "improvement_sign": "d(C,comparator)-d(C,candidate)",
  "primary_verdicts_changed": false
}
```

## h7 / contrasts

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| S_on_minus_S_off/whole | 64 | 0.0013997367174244674 | [0.0011683767286187912, 0.001655835328869055] | NA | [] | COMPLETE |
| S_on_minus_S_off/tail | 64 | 0.003772865837615853 | [0.003084526123724662, 0.004534082470130442] | NA | [] | COMPLETE |
| P5_minus_S_off/whole | 64 | 0.0012194268377907127 | [0.0009907063917758531, 0.0014735730157721875] | NA | [] | COMPLETE |
| P5_minus_S_off/tail | 64 | 0.0034093344756331075 | [0.002734561057384125, 0.0041443940968958325] | NA | [] | COMPLETE |
| S_on_minus_P5/whole | 64 | 0.00018030987963375464 | [0.00010256468200989076, 0.0002672755930696085] | NA | [] | COMPLETE |
| S_on_minus_P5/tail | 64 | 0.0003635313619827455 | [0.00017640798239127573, 0.0005884901493265588] | NA | [] | COMPLETE |

## h7 / per_arm

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| whole/S_off | 64 | 0.014934369225729674 | [0.014114218909325672, 0.0157882981376626] | NA | [] | COMPLETE |
| whole/S_on | 64 | 0.013534632508305205 | [0.01275842086211932, 0.01435187568121884] | NA | [] | COMPLETE |
| whole/P5 | 64 | 0.01371494238793896 | [0.012906673909435347, 0.014568013969754776] | NA | [] | COMPLETE |
| tail/S_off | 64 | 0.017177397655218155 | [0.016132061486687343, 0.01828686463542916] | NA | [] | COMPLETE |
| tail/S_on | 64 | 0.0134045318176023 | [0.012626943418087636, 0.01422543119705259] | NA | [] | COMPLETE |
| tail/P5 | 64 | 0.013768063179585045 | [0.01292924348810849, 0.014684812733761758] | NA | [] | COMPLETE |

## h7 / limitations

```json
[
  "Secondary, reused TRAIN64 after K outcomes; pointwise intervals, not FWER",
  "Published codec validation does not establish restoration or vocal validity",
  "Internal energy matching and DTW differ from the H1 raw clock",
  "Metric agreement is descriptive and cannot change primary decisions"
]
```

## missing.json từ worker

```json
[]
```

## concordance.json từ worker

```json
[
  {
    "contrast": "S_on_minus_S_off",
    "region": "whole",
    "other_metric": "pq",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0013997367174244674,
      "ci95": [
        0.0011683767286187912,
        0.001655835328869055
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.10210307687520981,
      "ci95": [
        0.07653899770230055,
        0.13168595656752585
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_S_off",
    "region": "whole",
    "other_metric": "visqol",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0013997367174244674,
      "ci95": [
        0.0011683767286187912,
        0.001655835328869055
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.06988483531249998,
      "ci95": [
        0.058583709704427105,
        0.08179641928124999
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_S_off",
    "region": "tail",
    "other_metric": "pq",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.003772865837615853,
      "ci95": [
        0.003084526123724662,
        0.004534082470130442
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.30705349892377853,
      "ci95": [
        0.23024426959455013,
        0.3958202522248029
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_S_off",
    "region": "tail",
    "other_metric": "visqol",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.003772865837615853,
      "ci95": [
        0.003084526123724662,
        0.004534082470130442
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.22061964343749998,
      "ci95": [
        0.18536640392187503,
        0.2577045099765625
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "P5_minus_S_off",
    "region": "whole",
    "other_metric": "pq",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0012194268377907127,
      "ci95": [
        0.0009907063917758531,
        0.0014735730157721875
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.08343704044818878,
      "ci95": [
        0.061232693307101724,
        0.10911247618496418
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "P5_minus_S_off",
    "region": "whole",
    "other_metric": "visqol",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0012194268377907127,
      "ci95": [
        0.0009907063917758531,
        0.0014735730157721875
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.06038391494791661,
      "ci95": [
        0.0496483779674479,
        0.07165553538932283
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "P5_minus_S_off",
    "region": "tail",
    "other_metric": "pq",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0034093344756331075,
      "ci95": [
        0.002734561057384125,
        0.0041443940968958325
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.2505464404821396,
      "ci95": [
        0.1837079681456089,
        0.32775994669646025
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "P5_minus_S_off",
    "region": "tail",
    "other_metric": "visqol",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0034093344756331075,
      "ci95": [
        0.002734561057384125,
        0.0041443940968958325
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.19654679499999994,
      "ci95": [
        0.16286073984374996,
        0.2320924681171874
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_P5",
    "region": "whole",
    "other_metric": "pq",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.00018030987963375464,
      "ci95": [
        0.00010256468200989076,
        0.0002672755930696085
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.018666036427021027,
      "ci95": [
        0.004475208930671215,
        0.03556841257959604
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_P5",
    "region": "whole",
    "other_metric": "visqol",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.00018030987963375464,
      "ci95": [
        0.00010256468200989076,
        0.0002672755930696085
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.00950092036458336,
      "ci95": [
        0.0038269956119791355,
        0.01598429556380209
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_P5",
    "region": "tail",
    "other_metric": "pq",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0003635313619827455,
      "ci95": [
        0.00017640798239127573,
        0.0005884901493265588
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.05650705844163895,
      "ci95": [
        0.014000134356319905,
        0.10834674853831529
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  },
  {
    "contrast": "S_on_minus_P5",
    "region": "tail",
    "other_metric": "visqol",
    "zimtohrli": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "unit": "source",
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "mean": 0.0003635313619827455,
      "ci95": [
        0.00017640798239127573,
        0.0005884901493265588
      ],
      "direction": "positive",
      "status": "COMPLETE"
    },
    "other": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.02407284843750003,
      "ci95": [
        0.007868699824218764,
        0.04234631790625
      ],
      "status": "COMPLETE",
      "direction": "positive"
    },
    "comparison": "CONCORDANT_SIGN",
    "comparison_mode": "H1 raw; Zimtohrli retains internal DTW and energy matching"
  }
]
```

H7 chỉ secondary, có energy matching/DTW nội bộ. Concordance không sửa verdict primary và không xác nhận perceptual quality.
