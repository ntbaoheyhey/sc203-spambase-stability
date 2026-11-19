# H3-RESEMBLE — bảng aggregate Kaggle đã verified

Render 2026-11-19T19:16:09.286185+00:00. Các số và quyết định dưới đây được sao chép từ result đã verified; không tính lại CI, metric, bootstrap hoặc verdict trên Mac.

[Result gốc](../../../outputs/v25/jobs/v30-h3-resemble-aggregate-r1/collected/h3-aggregate/result.json) · [Proof](../../../outputs/v30/provenance/v30-h3-resemble-aggregate-r1_verified.json) · [Prereg](../prereg/H3.md).

Result SHA256 `89d754b43d09f7decb97b80fcfa28b06bcc1e3ad852a62585bbd9b1986bb5829`; ref `gianghuongtruong/sc203-v30-h3-resemble-aggregate-r1`; cohort `37abaaafa22f98f9f4d1355170be894c7211640296c9a358c20dcecd4e9e33b0`; n=16 TRAIN tái dùng. 10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.

## Quyết định từ worker, không diễn giải lại gate

```json
{
  "verdict": "NULL",
  "decisions": {
    "resemble": {
      "raw": {
        "verdict": "NULL",
        "winning_endpoints": [],
        "whole_noninferiority": {
          "pq": true,
          "visqol": false,
          "mel_ssim": true,
          "kl": true,
          "fad": true
        },
        "margins": {
          "pq": -0.05,
          "visqol": -0.02,
          "mel_ssim": -0.005,
          "kl": 0.05,
          "fad": 0.02
        }
      },
      "aligned": {
        "verdict": "NULL",
        "winning_endpoints": [],
        "whole_noninferiority": {
          "pq": true,
          "visqol": false,
          "mel_ssim": true,
          "kl": true,
          "fad": true
        },
        "margins": {
          "pq": -0.05,
          "visqol": -0.02,
          "mel_ssim": -0.005,
          "kl": 0.05,
          "fad": 0.02
        }
      }
    }
  }
}
```

## h3-resemble / contrasts

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| resemble/raw/head/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| resemble/raw/head/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| resemble/raw/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| resemble/raw/head/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| resemble/raw/tail/pq | 16 | 0.06480714678764343 | [-0.0060674376785755145, 0.14660389199852938] | NA | [] | COMPLETE |
| resemble/raw/tail/visqol | 16 | -0.08518542187499997 | [-0.255901368421875, 0.004825628000000065] | NA | [] | COMPLETE |
| resemble/raw/tail/mel_ssim | 16 | 3.232999158450244e-05 | [-0.00503959169616231, 0.005300070667198597] | NA | [] | COMPLETE |
| resemble/raw/tail/kl | 16 | -0.0012956801510881633 | [-0.003908206788764801, 0.00017873280448839053] | NA | [] | COMPLETE |
| resemble/raw/whole/pq | 16 | 0.017973631620407104 | [-0.00607253685593605, 0.04971961155533789] | NA | [] | COMPLETE |
| resemble/raw/whole/visqol | 16 | -0.031072096874999955 | [-0.09009530478124994, -9.679745833333686e-05] | NA | [] | COMPLETE |
| resemble/raw/whole/mel_ssim | 16 | -0.0005005426168827446 | [-0.0018406472982881931, 0.0005664352312562778] | NA | [] | COMPLETE |
| resemble/raw/whole/kl | 16 | 4.300480941310525e-05 | [-9.61084573646076e-05, 0.00023900196101749312] | NA | [] | COMPLETE |
| resemble/aligned/head/pq | 16 | -0.01465502381324768 | [-0.03530173748731613, 0.00036213248968123993] | NA | [] | COMPLETE |
| resemble/aligned/head/visqol | 16 | -4.881250000060566e-06 | [-4.560950000011485e-05, 2.4433749999941412e-05] | NA | [] | COMPLETE |
| resemble/aligned/head/mel_ssim | 16 | -0.00037949196498610884 | [-0.0011409545926236455, 1.3465313615338301e-05] | NA | [] | COMPLETE |
| resemble/aligned/head/kl | 16 | 2.803828101605177e-05 | [3.0360533855855463e-07, 7.346082420554011e-05] | NA | [] | COMPLETE |
| resemble/aligned/tail/pq | 16 | 0.05337902903556824 | [-0.030098403990268707, 0.15497678294777867] | NA | [] | COMPLETE |
| resemble/aligned/tail/visqol | 16 | -0.08574583499999999 | [-0.25544715292187503, 0.0032544109062500426] | NA | [] | COMPLETE |
| resemble/aligned/tail/mel_ssim | 16 | -0.0011937576637053153 | [-0.0057936303139057115, 0.0037833569720678107] | NA | [] | COMPLETE |
| resemble/aligned/tail/kl | 16 | -0.001292546046897769 | [-0.003929655032698065, 0.0002008239855058488] | NA | [] | COMPLETE |
| resemble/aligned/whole/pq | 16 | 0.015587031841278076 | [-0.009599102288484573, 0.047877007722854595] | NA | [] | COMPLETE |
| resemble/aligned/whole/visqol | 16 | -0.03131245166666666 | [-0.09053629877604165, -0.00024430089583332633] | NA | [] | COMPLETE |
| resemble/aligned/whole/mel_ssim | 16 | -0.0011354045057328141 | [-0.0022153263439877663, -0.0002877813501498189] | NA | [] | COMPLETE |
| resemble/aligned/whole/kl | 16 | 3.9788486901670694e-05 | [-0.00010507267870707437, 0.00023752909037284551] | NA | [] | COMPLETE |

## h3-resemble / fad

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| resemble/raw | 16 | 0.00400308970085872 | [-0.009943415230925661, 0.017638098961021784] | NA | [] | COMPLETE |
| resemble/aligned | 16 | 0.002869476794285619 | [-0.012189536022621749, 0.018534802312156574] | NA | [] | COMPLETE |

## h3-resemble / runtime

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| resemble/per_arm/S_off | 16 | 57.466195017249944 | [57.05771898473122, 57.984642050904654] | NA | [] | COMPLETE |
| resemble/per_arm/S_on | 16 | 40.92674199437497 | [40.67872446357655, 41.18295129722187] | NA | [] | COMPLETE |
| resemble/difference | 16 | -16.539453022874973 | [-17.05351033043124, -16.181563997331192] | NA | [] | COMPLETE |
| resemble/relative_change | 16 | -0.2876711009370549 | [-0.2940784026190229, -0.2826779311196342] | NA | [] | COMPLETE |

## h3-resemble / runtime_hardware

```json
[
  {
    "gpu": "Tesla T4",
    "total_memory_bytes": 15636037632,
    "torch": "2.1.2+cu118",
    "cuda": "11.8",
    "cudnn": 8700,
    "python": "3.10.19 (main, Nov 19 2025, 22:43:44) [Clang 21.1.4 ]",
    "numpy": "1.26.4",
    "scipy": "1.11.4",
    "visible_gpu": "0",
    "cpu_threads": 2,
    "tf32": false,
    "dtype": "float32",
    "free_memory_bytes_before_load": 15526068224,
    "load_peak_allocated_bytes": 1598588928,
    "load_peak_reserved_bytes": 1621098496
  },
  {
    "gpu": "Tesla T4",
    "total_memory_bytes": 15636037632,
    "torch": "2.1.2+cu118",
    "cuda": "11.8",
    "cudnn": 8700,
    "python": "3.10.19 (main, Nov 19 2025, 22:43:44) [Clang 21.1.4 ]",
    "numpy": "1.26.4",
    "scipy": "1.11.4",
    "visible_gpu": "1",
    "cpu_threads": 2,
    "tf32": false,
    "dtype": "float32",
    "free_memory_bytes_before_load": 15526068224,
    "load_peak_allocated_bytes": 1598588928,
    "load_peak_reserved_bytes": 1621098496
  }
]
```

## h3-resemble / model_load_s

```json
[
  8.301767630000086,
  8.04560144900006
]
```

## h3-resemble / limitations

```json
[
  "Reused TRAIN16, not fresh confirmation",
  "Pointwise CIs; FAD16 retains finite-sample bias",
  "Configured28s/15s/2s; no full-song or ecosystem prevalence claim",
  "Predicted metrics, no human listening",
  "Native preprocessing differs by model",
  "Resemble speech-to-music domain shift; low-level settings differ from wrapper defaults"
]
```

## h3-resemble / runtime đầy đủ và phạm vi

```json
{
  "resemble": {
    "per_arm": {
      "S_off": {
        "n": 16,
        "expected_n": 16,
        "missing_ids": [],
        "seed": 20261119,
        "bootstrap_draws": 10000,
        "indices_sha256": "8f0131688484f26758a721a81072f12727bedb8727559746589a4dfb3141c6fd",
        "unit": "source",
        "mean": 57.466195017249944,
        "ci95": [
          57.05771898473122,
          57.984642050904654
        ],
        "status": "COMPLETE"
      },
      "S_on": {
        "n": 16,
        "expected_n": 16,
        "missing_ids": [],
        "seed": 20261119,
        "bootstrap_draws": 10000,
        "indices_sha256": "8f0131688484f26758a721a81072f12727bedb8727559746589a4dfb3141c6fd",
        "unit": "source",
        "mean": 40.92674199437497,
        "ci95": [
          40.67872446357655,
          41.18295129722187
        ],
        "status": "COMPLETE"
      }
    },
    "difference": {
      "n": 16,
      "expected_n": 16,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "8f0131688484f26758a721a81072f12727bedb8727559746589a4dfb3141c6fd",
      "unit": "source",
      "mean": -16.539453022874973,
      "ci95": [
        -17.05351033043124,
        -16.181563997331192
      ],
      "status": "COMPLETE"
    },
    "relative_change": {
      "n": 16,
      "expected_n": 16,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "8f0131688484f26758a721a81072f12727bedb8727559746589a4dfb3141c6fd",
      "unit": "source",
      "mean": -0.2876711009370549,
      "ci95": [
        -0.2940784026190229,
        -0.2826779311196342
      ],
      "status": "COMPLETE"
    },
    "interpretation": "Same worker/GPU source pairs, balanced order; setup reported separately",
    "speedup_confirmed": true,
    "hardware_valid": true
  }
}
```

## missing.json từ worker

```json
[]
```
