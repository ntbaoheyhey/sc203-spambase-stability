# H3-AUDIOSR — bảng aggregate Kaggle đã verified

Render 2026-11-19T19:02:19.015257+00:00. Các số và quyết định dưới đây được sao chép từ result đã verified; không tính lại CI, metric, bootstrap hoặc verdict trên Mac.

[Result gốc](../../../outputs/v25/jobs/v30-h3-audiosr-aggregate-r1/collected/h3-aggregate/result.json) · [Proof](../../../outputs/v30/provenance/v30-h3-audiosr-aggregate-r1_verified.json) · [Prereg](../prereg/H3.md).

Result SHA256 `6747dcca489ac0c5ccc32fed2803ca7cab984de7c5da7226309b48fd161cb292`; ref `mnhcutephoomaique/sc203-v30-h3-audiosr-aggregate-r1`; cohort `37abaaafa22f98f9f4d1355170be894c7211640296c9a358c20dcecd4e9e33b0`; n=16 TRAIN tái dùng. 10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.

## Quyết định từ worker, không diễn giải lại gate

```json
{
  "verdict": "NULL",
  "decisions": {
    "audiosr": {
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

## h3-audiosr / contrasts

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| audiosr/raw/head/pq | 16 | 5.0961971282958984e-06 | [-1.519918441772461e-06, 1.6808509826660156e-05] | NA | [] | COMPLETE |
| audiosr/raw/head/visqol | 16 | 2.302937500001101e-05 | [0.0, 5.761312500002225e-05] | NA | [] | COMPLETE |
| audiosr/raw/head/mel_ssim | 16 | 7.938997195894304e-07 | [0.0, 2.1638201556997694e-06] | NA | [] | COMPLETE |
| audiosr/raw/head/kl | 16 | -1.1202064342796803e-07 | [-2.817832864820957e-07, 0.0] | NA | [] | COMPLETE |
| audiosr/raw/tail/pq | 16 | -0.024562090635299683 | [-0.07310882806777955, 0.0041720442473888375] | NA | [] | COMPLETE |
| audiosr/raw/tail/visqol | 16 | -0.033969703124999945 | [-0.050476960796874935, -0.018129848968750004] | NA | [] | COMPLETE |
| audiosr/raw/tail/mel_ssim | 16 | -0.0029606555007079052 | [-0.004110969963473167, -0.0016949347592484488] | NA | [] | COMPLETE |
| audiosr/raw/tail/kl | 16 | 0.0002644414489623159 | [0.00013025824719079538, 0.0004042279524583136] | NA | [] | COMPLETE |
| audiosr/raw/whole/pq | 16 | -0.00814858078956604 | [-0.024249420315027238, 0.0017281599342823023] | NA | [] | COMPLETE |
| audiosr/raw/whole/visqol | 16 | -0.006634980833333193 | [-0.010071045265624847, -0.003180514192708121] | NA | [] | COMPLETE |
| audiosr/raw/whole/mel_ssim | 16 | -0.0016008537074811355 | [-0.0028187200735627117, -0.0006572088373285155] | NA | [] | COMPLETE |
| audiosr/raw/whole/kl | 16 | 5.939486436545849e-05 | [-2.2017355149728223e-06, 0.00011928774911211801] | NA | [] | COMPLETE |
| audiosr/aligned/head/pq | 16 | -2.086162567138672e-07 | [-1.519918441772461e-06, 8.940696716308594e-07] | NA | [] | COMPLETE |
| audiosr/aligned/head/visqol | 16 | 1.4676874999980383e-05 | [0.0, 4.090812499996099e-05] | NA | [] | COMPLETE |
| audiosr/aligned/head/mel_ssim | 16 | 7.922584475475447e-07 | [0.0, 2.1588963395741123e-06] | NA | [] | COMPLETE |
| audiosr/aligned/head/kl | 16 | -1.1274823918938637e-07 | [-2.832384780049324e-07, 0.0] | NA | [] | COMPLETE |
| audiosr/aligned/tail/pq | 16 | -0.025169849395751953 | [-0.07344498187303543, 0.003397502750158307] | NA | [] | COMPLETE |
| audiosr/aligned/tail/visqol | 16 | -0.03395346999999996 | [-0.050468760359374934, -0.01810644420312497] | NA | [] | COMPLETE |
| audiosr/aligned/tail/mel_ssim | 16 | -0.002947742863845866 | [-0.00410382295778706, -0.001677120132124232] | NA | [] | COMPLETE |
| audiosr/aligned/tail/kl | 16 | 0.0002644459018483758 | [0.00013027973309363006, 0.0004041823562147328] | NA | [] | COMPLETE |
| audiosr/aligned/whole/pq | 16 | -0.008490979671478271 | [-0.024403443932533263, 0.0011491000652313226] | NA | [] | COMPLETE |
| audiosr/aligned/whole/visqol | 16 | -0.006634004999999887 | [-0.010074138598958244, -0.0031862412499999286] | NA | [] | COMPLETE |
| audiosr/aligned/whole/mel_ssim | 16 | -0.0016002280984512979 | [-0.0028173238581864755, -0.0006549697731094227] | NA | [] | COMPLETE |
| audiosr/aligned/whole/kl | 16 | 5.900541873415932e-05 | [-2.262392990814985e-06, 0.0001187410905913566] | NA | [] | COMPLETE |

## h3-audiosr / fad

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| audiosr/raw | 16 | 0.0022385342306061595 | [-0.0013092815826898543, 0.007290651645225604] | NA | [] | COMPLETE |
| audiosr/aligned | 16 | -0.0002958429260064843 | [-0.005948978108749084, 0.005490131328871188] | NA | [] | COMPLETE |

## h3-audiosr / runtime

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| audiosr/per_arm/S_off | 16 | 64.88755346824999 | [61.53438185343593, 71.40071746474686] | NA | [] | COMPLETE |
| audiosr/per_arm/S_on | 16 | 44.68286594549997 | [41.33971583224995, 51.24185942980618] | NA | [] | COMPLETE |
| audiosr/difference | 16 | -20.204687522750028 | [-29.746861937940672, -10.557538510334439] | NA | [] | COMPLETE |
| audiosr/relative_change | 16 | -0.29503567979264916 | [-0.3841151500406956, -0.17127161268969074] | NA | [] | COMPLETE |

## h3-audiosr / runtime_hardware

```json
[
  {
    "gpu": "Tesla T4",
    "total_memory_bytes": 15636037632,
    "torch": "2.1.2+cu118",
    "cuda": "11.8",
    "cudnn": 8700,
    "python": "3.10.19 (main, Nov 19 2025, 22:43:44) [Clang 21.1.4 ]",
    "numpy": "1.23.5",
    "scipy": "1.11.4",
    "visible_gpu": "0",
    "cpu_threads": 2,
    "tf32": false,
    "dtype": "float32",
    "free_memory_bytes_before_load": 15526068224,
    "state_keys": [
      {
        "missing": [],
        "unexpected": []
      }
    ],
    "load_peak_allocated_bytes": 6224842752,
    "load_peak_reserved_bytes": 6308233216
  },
  {
    "gpu": "Tesla T4",
    "total_memory_bytes": 15636037632,
    "torch": "2.1.2+cu118",
    "cuda": "11.8",
    "cudnn": 8700,
    "python": "3.10.19 (main, Nov 19 2025, 22:43:44) [Clang 21.1.4 ]",
    "numpy": "1.23.5",
    "scipy": "1.11.4",
    "visible_gpu": "1",
    "cpu_threads": 2,
    "tf32": false,
    "dtype": "float32",
    "free_memory_bytes_before_load": 15526068224,
    "state_keys": [
      {
        "missing": [],
        "unexpected": []
      }
    ],
    "load_peak_allocated_bytes": 6224842752,
    "load_peak_reserved_bytes": 6308233216
  }
]
```

## h3-audiosr / model_load_s

```json
[
  32.5423904569999,
  32.50979939199999
]
```

## h3-audiosr / limitations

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

## h3-audiosr / runtime đầy đủ và phạm vi

```json
{
  "audiosr": {
    "per_arm": {
      "S_off": {
        "n": 16,
        "expected_n": 16,
        "missing_ids": [],
        "seed": 20261119,
        "bootstrap_draws": 10000,
        "indices_sha256": "8f0131688484f26758a721a81072f12727bedb8727559746589a4dfb3141c6fd",
        "unit": "source",
        "mean": 64.88755346824999,
        "ci95": [
          61.53438185343593,
          71.40071746474686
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
        "mean": 44.68286594549997,
        "ci95": [
          41.33971583224995,
          51.24185942980618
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
      "mean": -20.204687522750028,
      "ci95": [
        -29.746861937940672,
        -10.557538510334439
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
      "mean": -0.29503567979264916,
      "ci95": [
        -0.3841151500406956,
        -0.17127161268969074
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
