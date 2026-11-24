# v18 C* locked preregistration

UTC 2026-11-09T23:03:25.086941+00:00. Frozen after full validation comparison and diagnosis, before any
fixed-B1 S2 metric output was read. This registration does not authorize C* test scoring.

Hypothesis: **C* beats SonicMaster on all 7 locked win criteria, including the
compression guard on test.** Status: **EXPLORATORY**; the outer-CV procedure
failed the compression guard and the independent audit found no measurement bug.

C* config SHA256: `d796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe`.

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

Use the existing canonical Mac CPU runtime, identical common support, original
relative timing, PCM16 export and upstream metrics. Preserve all scientific
bindings and the approved KL/PQ/lag amendment. No Kaggle or GPU scoring is allowed.
The canonical-JSON environment SHA256 is `d6d4ab43d1f422fbc4a93fcd2b2cf2a70dff6be8d0927b82b6a966a8d6d255e0`. Exact
environment and source pins are registered below and will also be bound by
FROZEN_SELECTION_v18.json, including selection, fitting sources, routes and
validation denominators.

```json
{
  "environment": {
    "runtime": {
      "channels": 2,
      "package_lock_sha256": "44d95a0131cd62c4f548b41dafa243727986bddfa865ada642dbdd04ad897b75",
      "pcm_export_sha256": "a2abeb0e30f2f24b0cc7a7bd87bb0dd56bb5363b35b4ef4579035d1fc0d4bc91",
      "pcm_subtype": "PCM_16",
      "sample_rate": 44100,
      "scorer_sha256": "39454eab878d4173be8c283350cc8d33de319bc0efe929b4755d4f712a113a64",
      "stft_lock_sha256": "2e5d0a1bfa6c86d5ce210869f0df81ac9efbe176a5943aa875d9afaf25458a55",
      "support_frames": 1320960,
      "transform_sha256": "e636e0895d578413fd72e8e01b7979472e4d1d2ece33f818b9fb131abbfd6ed4"
    },
    "packages": {
      "librosa": "0.11.0",
      "numpy": "1.26.4",
      "optuna": "4.9.0",
      "scikit-image": "0.25.2",
      "scipy": "1.14.1",
      "soundfile": "0.13.1",
      "threadpoolctl": "3.8.0",
      "torch": "2.8.0",
      "torchaudio": "2.8.0"
    },
    "model": {
      "autocast": false,
      "checkpoint": {
        "path": "outputs/v12_20261107T142957Z/continuation-20261107T151020Z/local-models/audiobox.pt.partial",
        "sha256": "a4931a7a01c3e6733352e9d85371835f03bf9135f8b31e1583c23538811d4a32"
      },
      "construction": "Explicit CPU construction from verified checkpoint; unchanged released predictor methods",
      "device": "cpu",
      "model_configuration": {
        "normalize_embed": true,
        "nth_layer": 13,
        "output_dim": 1,
        "precision": "32",
        "proj_act_fn": "gelu",
        "proj_dropout": 0.0,
        "proj_ln": true,
        "proj_num_layer": 5,
        "use_weighted_layer_sum": true
      },
      "packages": {
        "librosa": "0.11.0",
        "numpy": "1.26.4",
        "soundfile": "0.13.1",
        "torch": "2.8.0",
        "torchaudio": "2.8.0"
      },
      "parameter_elements": 103859112,
      "precision": "torch.float32",
      "strict_state_dict": true,
      "target_transform": {
        "CE": {
          "mean": 5.06865,
          "std": 1.93029
        },
        "CU": {
          "mean": 5.73633,
          "std": 1.75669
        },
        "PC": {
          "mean": 3.18591,
          "std": 1.86637
        },
        "PQ": {
          "mean": 6.57505,
          "std": 1.51466
        }
      },
      "wheel": {
        "path": "outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets/wheelhouse/audiobox_aesthetics-0.0.4-py3-none-any.whl",
        "sha256": "e9e596c2a6180e3cf3aa92013bfc838ba46b109603c1fc00c6ed7e3b4054291a"
      }
    }
  },
  "implementations": [
    {
      "path": "scripts/v16/b1_val_protocol.py",
      "sha256": "15928082dde1b112ce7753df1ddf2a8113737b57925a1ff5255f0b5e1873037a"
    },
    {
      "path": "scripts/v16/b1_val_controller.py",
      "sha256": "9a2bb6a729dade031edc7363ee8831ad1e7decce8baecc4810bf28a47ec00b19"
    },
    {
      "path": "scripts/v16/b1_val_worker.py",
      "sha256": "a7ccdb9fbd80c4967b02a561d4af3115986106a180dd4422e3bc424366920a9c"
    },
    {
      "path": "scripts/v16/b1_val_provider.py",
      "sha256": "5ee2f2a6d61ef591185c618150536ec9bdd725e8881b112daf1c4ee47f3dcfcf"
    },
    {
      "path": "scripts/v16/b1_val_remote.py",
      "sha256": "c43201f86a000b17916c79771ba61799cc7bb8fc32aa996d82b32fa681f3f67e"
    },
    {
      "path": "scripts/v16/b1_val_memory.py",
      "sha256": "a2abeb0e30f2f24b0cc7a7bd87bb0dd56bb5363b35b4ef4579035d1fc0d4bc91"
    },
    {
      "path": "scripts/v16/b1_val_score_cache.py",
      "sha256": "8e6e85fe2f655113c2f345266e26d96d20e8e37b676cc98d76af379531dc9695"
    },
    {
      "path": "scripts/v16/b1_val_runner.py",
      "sha256": "4c116d371d242e038019d1571d9042beede204ee53e2d4dfb36593b66e4480f8"
    },
    {
      "path": "scripts/v16/b1_val_trial_journal.py",
      "sha256": "316b0f4e6a1341f050ca0107d73dca99cb24311265c42b81eaf5bd53fe3f7ff9"
    },
    {
      "path": "scripts/v16/b1_val_budgeted_journal.py",
      "sha256": "f85ccb01274d720c17e5dd1f80eee5a6bd89043a651b1babd81e41d7a127f289"
    },
    {
      "path": "scripts/v16/b1_val_budget.py",
      "sha256": "029381ccc16c9b9ae78fac28794b567a5510d5605cc8f3ebd525c1b9d8f14f7e"
    },
    {
      "path": "scripts/v16/b1_val_importance.py",
      "sha256": "f11edfc537861c5f6de91b2a254407ab5f06dfeb526b1bc40801201fbd56a2cd"
    },
    {
      "path": "scripts/v16/b1_selection_cv.py",
      "sha256": "7d3b425246c743545d1bc2cc961be637a544c207d252697d3659d6dc9507f1c3"
    },
    {
      "path": "scripts/v16/b1_selection_transform.py",
      "sha256": "aa47510f229762147455c5437382c7bfdf4d9c5ebfbf20615206563ffcde1df4"
    },
    {
      "path": "scripts/v16/b1_transfer.py",
      "sha256": "257fff55b261680ac55521fab7f8b94c301afdead41ca153a684b99ec50f5b1e"
    },
    {
      "path": "scripts/v16/b1_execution.py",
      "sha256": "5ada0fa9865d9639dbcc4b6d7c4be76cbc3bca9041ebe17b57c25f6bfff3d0d1"
    },
    {
      "path": "scripts/v16/b1_frozen_test.py",
      "sha256": "842edde69291e55101fc29b64c49e8011a2e0571eecd5908926b6f02788a383c"
    },
    {
      "path": "scripts/v16/lossless_float_archive.py",
      "sha256": "850d5f609ff7fe9b3fa74992b9710e9aa86194570d1be690fc1325c800d5758d"
    },
    {
      "path": "scripts/v16/pq_baseline_audit.py",
      "sha256": "da0461a070fd9187ee007bfad61783d53a4ffab37bc448e008a835ebf52bbb2e"
    },
    {
      "path": "scripts/v16/upstream_runtime.py",
      "sha256": "1c44f2866629eb976c8bcf750779d6bfc5c73252b144061229d290c91977d126"
    },
    {
      "path": "scripts/v16/target_guard.py",
      "sha256": "ced1c97a17cdb4cfb76cc3158ba7523ceddb090af02593d508e3f19a396d98ad"
    },
    {
      "path": "scripts/v16/b1_authorized_protocol.py",
      "sha256": "36570dcd5638227f482e3abfb1a2fffff56344334bb38caa076370171ea7512d"
    },
    {
      "path": "scripts/v16/b1_official_plan.py",
      "sha256": "dde36d3603f679d4aeafde031ce55571d68ff2fb0ddbe452f95e0e6998e67a64"
    },
    {
      "path": "scripts/v16/b1_val_extension.py",
      "sha256": "91bcbf156de8a32f9bdd54ca7b91f455612c7825a720f5920659b0e993b6a307"
    },
    {
      "path": "scripts/v16/common.py",
      "sha256": "24e92057bba8d9a1313d842d1f7edac493d2340aef20a39a446601bdc0daa465"
    },
    {
      "path": "scripts/v18/close_validation.py",
      "sha256": "45ca3b6f97b10510302868b2178773a64155bc4dda518b6b2ce5cffde21f5a5c"
    },
    {
      "path": "scripts/v16/b1_selected_transfer.py",
      "sha256": "252b6edc9ea72e18e31e90e11d9e7c8cb8884b5a582b22c68208afc70de4016f"
    },
    {
      "path": "scripts/v16/b1_selected_execution.py",
      "sha256": "3c07dee34680da4f8c15b36cf76855ffc01aca40e0c18aea301d670dc5cbc011"
    },
    {
      "path": "scripts/v16/b1_selected_contract.py",
      "sha256": "04de8c1edb801815dd585b118c329ec6c79e4269ce7d6cfc73e142027f8d0cfe"
    },
    {
      "path": "scripts/v16/b1_selected_rules.py",
      "sha256": "6c983201a32e5cebbf27e17fbc4185b8004ac7692bdc8e42b6dcb6bc8a8d770e"
    }
  ]
}
```

The analysis retains 23 groups (All, Single/Double/Triple, 19 degradation labels),
1000 source-cluster resamples, seed 20261108, the locked Holm family of 4600 slots,
and the approved KL/PQ/lag interpretation. All original seven criteria apply:

1. SSIM delta versus S has source-bootstrap 95% CI lower bound > 0.
2. PQ delta versus S is >= -0.10; report its CI.
3. KL <= 1.05 times S KL.
4. Beat X and blend 0.5 on at least one CI-supported fidelity metric among SSIM, MR-STFT, LSD.
5. Show every locked group and degradation type without selective reporting.
6. Mean normalized target worsening <= 0.02 and each supported attribute <= 0.05 (>=10 samples, >=5 sources); canonical clip is included under the existing unification evidence.
7. Beat residual lambda=1 on SSIM or target guard without losing on the other.

Small, big, mix, real, volume, stereo and clip are a separately reported
validation-absent stratum. They have no valid frozen validation normalizers;
report unresolved normalized guards and raw absolute errors, without inventing
denominators or importing test normalizers to pass the selected-method guard.
The original route rule applies: unseen, ambiguous and unsupported labels use S
when transfer is route. No test-dependent routing or threshold change is allowed.

The outer-CV compression guard history, every fold and all 12 observed labels
are retained in V18_FINAL_COMPARISON.md and WS5_COMPLETED_TRIAL_ANALYSIS.md.
Only 3/5 outer folds were feasible and the pooled comp guard exceeded 0.05.
Post-selection validation is optimistic, and this cohort had earlier pilot exposure.
The 150 slots remain 148 COMPLETE + 2 FAIL; final coverage is 147 evaluated plus
the three explicitly approved unavailable configurations, without imputation.

Interpretation: all seven criteria passing can be called confirmatory for C*
only if confirmatory-eligible. This C* is exploratory, so all seven passing is
**exploratory pass**. Any failed or unresolved criterion is reported as is and
does not become a win. The fixed-B1 S2 verdict is a separate confirmatory analysis.

No C* test scoring occurs until separate explicit user approval after this lock.
At most one authorized C* test pass; never repeat a request with an existing intent.

Selection commit: `253194dd15707d0972aad7c3d08a38171e65b3c9`. Prior document commits:
[
  {
    "path": "docs/v16/V18_FINAL_COMPARISON.md",
    "sha256": "29f6b0373a6cab4dd4887619a8d8f808c0ddd30836754c2baf25095be4692051",
    "commit": "253194dd15707d0972aad7c3d08a38171e65b3c9"
  },
  {
    "path": "docs/v16/V18_COMP_GUARD_DIAGNOSIS.md",
    "sha256": "7fa5f7f377b5e32c3df97fb9c0ee293709264f351d663204e9258a1a5636d41a",
    "commit": "322a765dd4f7c5048141c21bfd696f6b7e932bcb"
  },
  {
    "path": "docs/v16/V18_FINAL_AVAILABILITY_AMENDMENT.md",
    "sha256": "7f77297df606b47546043486fb874c44f1e26c8797a43c67a8b95255ca072950",
    "commit": "0ba8ef824da7e4e68e5b5b6a4ee75ecc725402d6"
  }
]
