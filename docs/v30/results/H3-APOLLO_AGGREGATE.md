# H3-APOLLO — bảng aggregate Kaggle đã verified

Render 2026-11-19T18:34:53.805648+00:00. Các số và quyết định dưới đây được sao chép từ result đã verified; không tính lại CI, metric, bootstrap hoặc verdict trên Mac.

[Result gốc](../../../outputs/v25/jobs/v30-h3-apollo-aggregate-r1/collected/h3-aggregate/result.json) · [Proof](../../../outputs/v30/provenance/v30-h3-apollo-aggregate-r1_verified.json) · [Prereg](../prereg/H3.md).

Result SHA256 `943ac9ebddba7dfb499cfc5b52232d70994ebfc7d224c584ef0c345d482f5c32`; ref `khanhvyk/sc203-v30-h3-apollo-aggregate-r1`; cohort `37abaaafa22f98f9f4d1355170be894c7211640296c9a358c20dcecd4e9e33b0`; n=16 TRAIN tái dùng. 10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.

## Quyết định từ worker, không diễn giải lại gate

```json
{
  "verdict": "NULL_STRUCTURAL_IDENTICAL_PLAN",
  "decisions": {
    "apollo": {
      "raw": {
        "verdict": "NULL",
        "winning_endpoints": [],
        "whole_noninferiority": {
          "pq": true,
          "visqol": true,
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
          "visqol": true,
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

## h3-apollo / contrasts

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| apollo/raw/head/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/head/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/head/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/tail/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/tail/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/tail/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/tail/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/whole/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/whole/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/whole/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/raw/whole/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/head/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/head/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/head/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/tail/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/tail/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/tail/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/tail/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/whole/pq | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/whole/visqol | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/whole/mel_ssim | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned/whole/kl | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |

## h3-apollo / fad

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| apollo/raw | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/aligned | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |

## h3-apollo / runtime

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| apollo/per_arm/S_off | 16 | 4.192669470562521 | [3.9553972541328375, 4.53723751113436] | NA | [] | COMPLETE |
| apollo/per_arm/S_on | 16 | 4.192669470562521 | [3.9553972541328375, 4.53723751113436] | NA | [] | COMPLETE |
| apollo/difference | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |
| apollo/relative_change | 16 | 0.0 | [0.0, 0.0] | NA | [] | COMPLETE |

## h3-apollo / runtime_hardware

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
    "load_peak_allocated_bytes": 66382336,
    "load_peak_reserved_bytes": 75497472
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
    "load_peak_allocated_bytes": 66382336,
    "load_peak_reserved_bytes": 75497472
  }
]
```

## h3-apollo / model_load_s

```json
[
  0.6739560199999914,
  0.6604379450000124
]
```

## h3-apollo / limitations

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

## h3-apollo / runtime đầy đủ và phạm vi

```json
{
  "apollo": {
    "per_arm": {
      "S_off": {
        "n": 16,
        "expected_n": 16,
        "missing_ids": [],
        "seed": 20261119,
        "bootstrap_draws": 10000,
        "indices_sha256": "8f0131688484f26758a721a81072f12727bedb8727559746589a4dfb3141c6fd",
        "unit": "source",
        "mean": 4.192669470562521,
        "ci95": [
          3.9553972541328375,
          4.53723751113436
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
        "mean": 4.192669470562521,
        "ci95": [
          3.9553972541328375,
          4.53723751113436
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
      "mean": 0.0,
      "ci95": [
        0.0,
        0.0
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
      "mean": 0.0,
      "ci95": [
        0.0,
        0.0
      ],
      "status": "COMPLETE"
    },
    "interpretation": "Same worker/GPU source pairs, balanced order; setup reported separately",
    "speedup_confirmed": false,
    "hardware_valid": true
  }
}
```

## missing.json từ worker

```json
[]
```
