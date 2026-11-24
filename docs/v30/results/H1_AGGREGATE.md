# H1 — bảng aggregate Kaggle đã verified

Render 2026-11-19T17:57:53.749976+00:00. Các số và quyết định dưới đây được sao chép từ result đã verified; không tính lại CI, metric, bootstrap hoặc verdict trên Mac.

[Result gốc](../../../outputs/v25/jobs/v30-h1-aggregate-r1/collected/h1-aggregate/result.json) · [Proof](../../../outputs/v30/provenance/v30-h1-aggregate-r1_verified.json) · [Prereg](../prereg/H1.md).

Result SHA256 `ff2e1b05e3b2d56f4590c60fc6a3643ac403141669bc994be0a69b731ac5b6d4`; ref `aajayagh/sc203-v30-h1-aggregate-r1`; cohort `9d3f103ecf3c5483a815f728be2b53c802c346d56dacec86cf2c4321991765fb`; n=64 TRAIN tái dùng. 10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.

## Quyết định từ worker, không diễn giải lại gate

```json
{
  "incremental": {
    "verdict": "NULL_STRUCTURAL_IDENTICAL_PLAN",
    "n_sources": 64,
    "delta": 0,
    "ci95": [
      0,
      0
    ],
    "uncertainty_basis": "Algebraic alias after exact plan verification, no simulated bootstrap"
  },
  "upstream_fix": {
    "verdict": "WIN",
    "raw": {
      "verdict": "WIN",
      "winning_endpoints": [
        "pq",
        "visqol"
      ],
      "whole_noninferiority": {
        "pq": true,
        "visqol": true,
        "mel_ssim": true,
        "kl": true,
        "fad": true
      },
      "margins": {
        "visqol": -0.02,
        "pq": -0.05,
        "mel_ssim": -0.005,
        "kl": 0.05,
        "fad": 0.02
      },
      "reason": "Tail superiority and all five whole NI"
    },
    "aligned_sensitivity": {
      "verdict": "WIN",
      "winning_endpoints": [
        "pq",
        "visqol"
      ],
      "whole_noninferiority": {
        "pq": true,
        "visqol": true,
        "mel_ssim": true,
        "kl": true,
        "fad": true
      },
      "margins": {
        "visqol": -0.02,
        "pq": -0.05,
        "mel_ssim": -0.005,
        "kl": 0.05,
        "fad": 0.02
      },
      "reason": "Tail superiority and all five whole NI"
    }
  }
}
```

## h1 / contrasts

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| raw/P5_minus_S_off/head/pq | 64 | 8.030980825424194e-05 | [-0.001927105151116848, 0.0021464370191097244] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/head/visqol | 64 | -1.643843749999513e-05 | [-0.0007481329570313175, 0.0007434169960937733] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/head/mel_ssim | 64 | -9.626702245100951e-05 | [-0.00023035134900805044, 2.2627148921409593e-05] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/head/kl | 64 | -2.9218290364951827e-07 | [-3.790366679368162e-06, 3.1859922614785315e-06] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/tail/pq | 64 | 0.2505464404821396 | [0.1837079681456089, 0.32775994669646025] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/tail/visqol | 64 | 0.19654679499999994 | [0.16286073984374996, 0.2320924681171874] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/tail/mel_ssim | 64 | 0.11807357141713884 | [0.1015204368509771, 0.13497421301074675] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/tail/kl | 64 | -0.0002239609266325715 | [-0.0003603105690444863, -0.00010383158499962523] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/whole/pq | 64 | 0.08343704044818878 | [0.061232693307101724, 0.10911247618496418] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/whole/visqol | 64 | 0.06038391494791661 | [0.0496483779674479, 0.07165553538932283] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/whole/mel_ssim | 64 | 0.03953763706590264 | [0.03403278839992508, 0.0451739605009993] | NA | [] | COMPLETE |
| raw/P5_minus_S_off/whole/kl | 64 | -7.28862828509591e-05 | [-0.00011040112550517733, -4.0213170689185065e-05] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/head/pq | 64 | -8.072704076766968e-05 | [-0.002147838659584522, 0.0019266914576292035] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/head/visqol | 64 | 1.806984374995435e-05 | [-0.0007426956640625502, 0.0007498559414061911] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/head/mel_ssim | 64 | 9.626741495034376e-05 | [-2.2625167518050722e-05, 0.00023034909071083148] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/head/kl | 64 | 2.8625390768866055e-07 | [-3.1992881986298014e-06, 3.786277807193982e-06] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/tail/pq | 64 | 0.05650705844163895 | [0.014000134356319905, 0.10834674853831529] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/tail/visqol | 64 | 0.02407284843750003 | [0.007868699824218764, 0.04234631790625] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/tail/mel_ssim | 64 | 0.007488434800918884 | [0.0038044652066582313, 0.011659695924182348] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/tail/kl | 64 | -0.00022916061971045565 | [-0.00035198108739677993, -0.00012281662945952122] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/whole/pq | 64 | 0.018666036427021027 | [0.004475208930671215, 0.03556841257959604] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/whole/visqol | 64 | 0.00950092036458336 | [0.0038269956119791355, 0.01598429556380209] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/whole/mel_ssim | 64 | 0.0027757296159341112 | [0.0015274111321709038, 0.004173197217302634] | NA | [] | COMPLETE |
| raw/S_on_minus_P5/whole/kl | 64 | -4.88303262500267e-05 | [-8.142728946722855e-05, -2.0038632851537844e-05] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/head/pq | 64 | -4.172325134277344e-07 | [-1.1548399925231934e-06, 1.043081283569336e-07] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/head/visqol | 64 | 1.631406249959222e-06 | [-1.3969140625248384e-06, 5.012042968750851e-06] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/head/mel_ssim | 64 | 3.9249933424939654e-10 | [-7.134799858755405e-09, 7.049704591182564e-09] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/head/kl | 64 | -5.928995960857719e-09 | [-1.7545653463457712e-08, 5.2787981985602515e-09] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/tail/pq | 64 | 0.30705349892377853 | [0.23024426959455013, 0.3958202522248029] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/tail/visqol | 64 | 0.22061964343749998 | [0.18536640392187503, 0.2577045099765625] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/tail/mel_ssim | 64 | 0.12556200621805774 | [0.10949727715154431, 0.1418708249885161] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/tail/kl | 64 | -0.00045312154634302715 | [-0.0006684984220100887, -0.000270357779436381] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/whole/pq | 64 | 0.10210307687520981 | [0.07653899770230055, 0.13168595656752585] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/whole/visqol | 64 | 0.06988483531249998 | [0.058583709704427105, 0.08179641928124999] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/whole/mel_ssim | 64 | 0.042313366681836745 | [0.03706040382286812, 0.04767474613807363] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off/whole/kl | 64 | -0.0001217166091009858 | [-0.0001789384542348671, -7.216805920506887e-05] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/head/pq | 64 | -0.002579130232334137 | [-0.00797900315374136, 0.0015682131052017212] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/head/visqol | 64 | -0.00014936187500003834 | [-0.0008945477500000605, 0.0006282762773437348] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/head/mel_ssim | 64 | -0.00012448959027618056 | [-0.000264884777476962, 2.4865164473901106e-06] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/head/kl | 64 | -3.8091366150183603e-07 | [-3.8947418488533005e-06, 3.1180192422652905e-06] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/tail/pq | 64 | 0.24777017533779144 | [0.17855845298618078, 0.3266515688970685] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/tail/visqol | 64 | 0.19675928359374995 | [0.16302070771874996, 0.23228718633203113] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/tail/mel_ssim | 64 | 0.11881192172211905 | [0.10207190961971191, 0.13583363074973104] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/tail/kl | 64 | -0.0002236172044831619 | [-0.0003601229817491003, -0.00010343741768110705] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/whole/pq | 64 | 0.08096510171890259 | [0.056976262293756005, 0.10750870127230883] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/whole/visqol | 64 | 0.06032512890624992 | [0.0495952074440104, 0.07153429835026036] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/whole/mel_ssim | 64 | 0.03973363842998492 | [0.034206782101470976, 0.04537491393961089] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off/whole/kl | 64 | -7.215484765765723e-05 | [-0.00011002895423644077, -3.934973427703881e-05] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/head/pq | 64 | -6.339699029922485e-05 | [-0.002921173721551895, 0.003306618705391882] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/head/visqol | 64 | 5.679843750001912e-05 | [-0.000696627015624975, 0.0007852993906250207] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/head/mel_ssim | 64 | 0.00010816311693622859 | [-1.1708480585157702e-05, 0.00024218042475954952] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/head/kl | 64 | 3.5704670153791085e-07 | [-3.13083658056712e-06, 3.86272756713879e-06] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/tail/pq | 64 | 0.05796155333518982 | [0.015114094503223896, 0.10926756151020527] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/tail/visqol | 64 | 0.024016478906250034 | [0.007855072695312538, 0.04222370870312504] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/tail/mel_ssim | 64 | 0.006992628769930187 | [0.0032937322557421056, 0.011099176872682743] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/tail/kl | 64 | -0.00022951431537876488 | [-0.00035235847641388316, -0.00012302609325161036] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/whole/pq | 64 | 0.018951676785945892 | [0.00431916993111372, 0.03647438269108531] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/whole/visqol | 64 | 0.010134690052083388 | [0.004532909697916657, 0.016480834548177135] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/whole/mel_ssim | 64 | 0.0026446034506345684 | [0.0013920515855894015, 0.004057989091380309] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5/whole/kl | 64 | -5.005599768992397e-05 | [-8.256416315362003e-05, -2.1211629120898586e-05] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/head/pq | 64 | -0.002642527222633362 | [-0.005350434221327305, -0.0004890963435173035] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/head/visqol | 64 | -9.256343750001922e-05 | [-0.00018814739453126196, -1.6873007812513053e-05] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/head/mel_ssim | 64 | -1.632647333995197e-05 | [-4.8703670577142714e-05, 1.682223952535885e-06] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/head/kl | 64 | -2.3866959963925183e-08 | [-6.518889676954131e-08, 1.1863880899909399e-08] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/tail/pq | 64 | 0.30573172867298126 | [0.2298689629882574, 0.3934085359796881] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/tail/visqol | 64 | 0.2207757625 | [0.18546879177734374, 0.2577294213125] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/tail/mel_ssim | 64 | 0.12580455049204922 | [0.10971658817242305, 0.142062088180109] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/tail/kl | 64 | -0.0004531315198619268 | [-0.0006687937857350335, -0.00027018995841672223] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/whole/pq | 64 | 0.09991677850484848 | [0.07400880176573991, 0.12915899232029915] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/whole/visqol | 64 | 0.07045981895833331 | [0.05918708225260407, 0.08226632802864575] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/whole/mel_ssim | 64 | 0.042378241880619484 | [0.037114010171891594, 0.04775870309683598] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off/whole/kl | 64 | -0.0001222108453475812 | [-0.00017924834407949674, -7.258567237613534e-05] | NA | [] | COMPLETE |

## h1 / fad

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| raw/P5_minus_S_off | 64 | -0.0013531516852857695 | [-0.00896725222550016, 0.0051013948858369945] | NA | [] | COMPLETE |
| raw/S_on_minus_P5 | 64 | -0.003864730394663285 | [-0.008253027189086734, 0.00027635112730936117] | NA | [] | COMPLETE |
| raw/S_on_minus_S_off | 64 | -0.005217882079949054 | [-0.01379232450709517, 0.0022073014025975686] | NA | [] | COMPLETE |
| aligned/P5_minus_S_off | 64 | -0.0005832980469323568 | [-0.008296434142943912, 0.005832406119232464] | NA | [] | COMPLETE |
| aligned/S_on_minus_P5 | 64 | -0.0037807861964281875 | [-0.008585501885484171, 0.0006392336761746525] | NA | [] | COMPLETE |
| aligned/S_on_minus_S_off | 64 | -0.004364084243360544 | [-0.01289997799229083, 0.0030863799819525937] | NA | [] | COMPLETE |

## h1 / runtime

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| per_arm/S_off | 64 | 11.35719882723437 | [11.212272520164838, 11.50423730223475] | NA | [] | COMPLETE |
| per_arm/S_on | 64 | 6.123454396703124 | [5.750103486813278, 6.552186293540623] | NA | [] | COMPLETE |
| per_arm/P5 | 64 | 11.906175306578135 | [11.462235537830878, 12.446064287530085] | NA | [] | COMPLETE |
| contrasts/P5_minus_S_off | 64 | 0.5489764793437661 | [0.036903669130884935, 1.1678751707445532] | NA | [] | COMPLETE |
| contrasts/S_on_minus_P5 | 64 | -5.782720909875011 | [-6.064397883450008, -5.553738551095721] | NA | [] | COMPLETE |
| contrasts/S_on_minus_S_off | 64 | -5.233744430531245 | [-5.6747617557976495, -4.731330360294521] | NA | [] | COMPLETE |

## h1 / limitations

```json
[
  "Reused TRAIN64, not fresh confirmation",
  "Pointwise intervals, not family-wise error control",
  "Common prefix excludes final2040 source samples",
  "Alias does not establish identity at other lengths",
  "No human listening; metric change is not validated perceptual improvement"
]
```

## h1 / runtime đầy đủ và phạm vi

```json
{
  "per_arm": {
    "S_off": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 11.35719882723437,
      "ci95": [
        11.212272520164838,
        11.50423730223475
      ],
      "status": "COMPLETE"
    },
    "S_on": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 6.123454396703124,
      "ci95": [
        5.750103486813278,
        6.552186293540623
      ],
      "status": "COMPLETE"
    },
    "P5": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 11.906175306578135,
      "ci95": [
        11.462235537830878,
        12.446064287530085
      ],
      "status": "COMPLETE"
    }
  },
  "contrasts": {
    "P5_minus_S_off": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": 0.5489764793437661,
      "ci95": [
        0.036903669130884935,
        1.1678751707445532
      ],
      "status": "COMPLETE"
    },
    "S_on_minus_P5": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": -5.782720909875011,
      "ci95": [
        -6.064397883450008,
        -5.553738551095721
      ],
      "status": "COMPLETE"
    },
    "S_on_minus_S_off": {
      "n": 64,
      "expected_n": 64,
      "missing_ids": [],
      "seed": 20261119,
      "bootstrap_draws": 10000,
      "indices_sha256": "95fa489e993077e38045b257d2a275d972a660b274e1e343516ea9ee77ec6986",
      "unit": "source",
      "mean": -5.233744430531245,
      "ci95": [
        -5.6747617557976495,
        -4.731330360294521
      ],
      "status": "COMPLETE"
    }
  },
  "hardware": {
    "v30-h1-infer-p0-r1": [
      "Tesla T4",
      "Tesla T4"
    ],
    "aajayagh/sc203-v26-k1plus-inference-pilot-r1": {
      "status": "NOT_RECORDED_IN_INFERENCE_RESULT",
      "runtime_claim_allowed": false
    },
    "v30-h1-infer-p1-r1": [
      "Tesla T4",
      "Tesla T4"
    ],
    "aajayagh/sc203-v26-k1plus-inference-scale-p0-r1": {
      "status": "NOT_RECORDED_IN_INFERENCE_RESULT",
      "runtime_claim_allowed": false
    },
    "v30-h1-infer-p2-r1": [
      "Tesla T4",
      "Tesla T4"
    ],
    "aajayagh/sc203-v26-k1plus-inference-scale-p1-r1": {
      "status": "NOT_RECORDED_IN_INFERENCE_RESULT",
      "runtime_claim_allowed": false
    },
    "v30-h1-infer-p3-r1": [
      "Tesla T4",
      "Tesla T4"
    ],
    "aajayagh/sc203-v26-k1plus-inference-scale-p2-r1": {
      "status": "NOT_RECORDED_IN_INFERENCE_RESULT",
      "runtime_claim_allowed": false
    }
  },
  "model_load_s_by_job": {
    "v30-h1-infer-p0-r1": [
      7.98664611800001,
      7.98390071
    ],
    "aajayagh/sc203-v26-k1plus-inference-pilot-r1": [
      7.710989050000023,
      7.709271890000025
    ],
    "v30-h1-infer-p1-r1": [
      7.762065565999933,
      7.76201783099998
    ],
    "aajayagh/sc203-v26-k1plus-inference-scale-p0-r1": [
      7.913961690000008,
      7.9131196239999895
    ],
    "v30-h1-infer-p2-r1": [
      7.6823085990000095,
      7.681019455000012
    ],
    "aajayagh/sc203-v26-k1plus-inference-scale-p1-r1": [
      7.485103035999998,
      7.483510496000008
    ],
    "v30-h1-infer-p3-r1": [
      7.989544767999973,
      7.989934962000007
    ],
    "aajayagh/sc203-v26-k1plus-inference-scale-p2-r1": [
      7.660547098999984,
      7.662571409000009
    ]
  },
  "final_unused_carry_in_pr5": true,
  "interpretation": "Implementation path including export and retained final carry, not isolated clock cost"
}
```

## missing.json từ worker

```json
[]
```

PR5 giữ credit clock fix upstream, final unused carry và thiếu hardware pin của baseline. Structural alias không là equivalence test hoặc incremental gain.
