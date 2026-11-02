# V3 lock contract (inputs, not fabricated locks)

Use with [V3_GPU_RUNBOOK.md](V3_GPU_RUNBOOK.md). No examples below are real
cohort records or permission to run. The current config remains null. Build
inputs from primary-source evidence reviewed by a human; never promote fixture
metadata, old clip labels or a manually entered PASS into study evidence.
The validator supports only the preregistered MUSDB18-HQ processed-reference
candidate. Other cohorts require a prospective amendment and compatible code.

All objects are UTF-8 JSON. The four `*_lock` fields in
`configs/research_v3.json` must be references with **exactly** keys `path` and
`sha256`; `N_power` must be the generated integer. Paths are relative to the
checkout, with no traversal or symlink escape. References require files
committed unchanged at HEAD. Hashes mean SHA256 of file bytes, except
`design_sha256`, which is SHA256 of sorted compact JSON for the config after
removing `cohort_lock`, `gate_lock`, `metric_tool_lock`, `device_lock`, `N_power`
and `status` (`msr_lab.study_locks.fingerprint(design(config))`).

An **evidence record** is `{source_url, locator, snapshot}`: an HTTPS primary
source URL, exact section/row locator, and a `{path, sha256}` reference to its
permitted committed text/metadata snapshot. Extra fields below extend it.
Do not commit confidential correspondence or copyrighted audio as snapshots.
Human source review remains necessary: hashes establish integrity, not truth.

Every cohort/tool/device lock contains these common fields:

| Field | Required value |
|---|---|
| `protocol_commit` | `8b32cdd282e226f8d75005e27546ea5e1922d02e` |
| `design_sha256` | Fingerprint defined above; design must match that protocol |
| `reviewer` | Human reviewer identity |
| `reviewed_utc` | Actual UTC review date/time |
| `rationale` | What the reviewer checked, remaining scope/limitations |
| `evidence` | Nonempty list of evidence records supporting the decision |

Commit these locks after protocol; keep all tracked files and executable/config
inputs clean. The runner rejects hidden installed source from another checkout.

## Cohort lock

Additional fields: `dataset="MUSDB18-HQ"`,
`target_semantics="processed_reference"`, references `roster`,
`identity_audit`, `licenses`, `manifest`, and `excluded_songs` (map of official
song IDs to pre-metric eligibility reasons). No test exclusion can retain the
minimum 50 official test songs; test exclusions therefore stop this design.
Development exclusions must still satisfy split/stem clip/song minima.

`roster` is the full official 150-row JSON array. Each row has:

| Field | Meaning |
|---|---|
| `song_id` | Exact official song ID; unique, not a generated clip label |
| `canonical_song_id` | Reviewed cross-dataset identity; all 150 distinct |
| `official_subset` | `train` (100) or `test` (50) |
| `duration_samples` | Source-verified whole-song frame count at 44.1 kHz |
| `identity_source` | Evidence record for identity and metadata |

Sort the official train IDs by SHA256 of `203:` plus song_id (UTF-8), then
song_id as tie break; first 80 are train, last 20 validation. Official test is
unchanged. Do not choose a split based on metrics or target activity.

`identity_audit` contains two maps:

- `pilot_test`: exactly `nb_Vocals_054`, `nb_Vocals_101`, `nb_Vocals_095`,
  `nb_Vocals_013`, `str_Vocals_012`, `str_Vocals_000`, `str_Vocals_006`,
  `str_Vocals_005`. Each value is an evidence record plus a verified
  `canonical_song_id`. None may match test. Missing mapping stays BLOCKED.
- `pretraining`: exactly `xlance` and `uformer`. Each value is an evidence
  record plus `complete=true`, `checkpoint_revision` from artifact pins, and
  `canonical_song_ids`, the complete source-supported training-song list,
  including canonical aliases. An incomplete/unknown list cannot be marked
  complete. Neither checkpoint's training songs may overlap test.

`licenses` maps **every roster song ID** to an evidence record plus
`research_use_permitted=true`, `terms` (exact applicable terms/restrictions)
and `attribution` (required credit). Research use does not authorize publishing
audio or erase constituent-track terms. Update DATA.md with the human decision.

`manifest` is a JSON array, one row per eligible song × stem × clip, with:

| Field | Required meaning |
|---|---|
| `song_id`, `canonical_song_id` | Must match reviewed roster |
| `source_subset`, `split` | Official subset and computed train/validation/test |
| `stem` | `vocals` or `bass` |
| `clip_id` | Official song_id followed by `:0`, `:1` or `:2` |
| `target_semantics` | `processed_reference` |
| `sample_rate`, `channels` | 44100, 2 |
| `samples` | 441000 (10 s) |
| `start_sample` | `int((duration_samples - 441000) * fraction)` with fractions .1/.5/.9 for index0/1/2 |
| `mixture`, `target` | Relative paths to whole-song mixture and stem WAVs |
| `mixture_sha256`, `target_sha256` | 64 lowercase hex digits for those full files |

All three planned intervals must exist without overlap. The same full song
file may appear for different crops and mixture across stems; hashes shared
across different songs are rejected. Test audio hashes/format/activity are
checked only after the receipt. No upsampling, arbitrary target alignment,
normalization or silent crop replacement is implemented. Inactive cells are
logged; an incomplete/inactive song is excluded from its endpoint, and the
complete-song n gate is checked again after observation.

## Metric/tool lock

Additional fields:

- `primary="si_sdr_db_joint_stereo_zero_mean"`.
- `implemented_secondary=["snr_db", "lsd_db"]` in that order.
- `not_run` has exactly `bss_eval_sdr` and `visqol_audio`, each with a nonempty
  reason for not validating/running the optional tool. This is explicit protocol
  reporting, not a substitute perceptual metric or a relaxation of a rubric.
- `files`: map from relative source/environment filenames to SHA256. Include
  `src/msr_lab/metrics.py`, `src/msr_lab/study_audio.py`,
  `requirements-v3-gpu.txt` at minimum; record all `study*.py`, `models.py`,
  `degradation.py`, `gate.py`, `statistics_v3.py`, `research.py`, `common.py`,
  `provenance.py`, `configs/artifact_pins.json` and `pyproject.toml` too.
- `fixture_validation={"status":"passed", "receipt":REF}`. REF points to a
  real CPU check receipt with `command="make test"`, `exit_code=0`, exact
  `coverage_percent` from `.qa/coverage.json`, `commit` and a `files` map
  identical to the tool lock's. Keep the command log with the receipt and cite
  it in common evidence. The check commit must be an ancestor, and the files
  must be unchanged since it. Include WPE/metric fixtures, not music scores.

## Device lock

`runtime` is the **whole** `runtime.json` object emitted on the intended
machine by the runtime stage. All keys must match a new runtime snapshot:
`python`, `platform`, `driver`, `packages`, `cuda`, `cudnn`, `gpu`,
`capability`. Commit the fully resolved requirements export and its hash as
review evidence as described in the runbook. Extra installations or different
Python patch, driver, device model, package or CUDA versions stop execution.

`settings` is exactly:

```json
{"device":"cuda","precision":"fp32","threads":4,
 "deterministic_algorithms":true,"tf32":false,"cudnn_benchmark":false,
 "cublas_workspace_config":":4096:8"}
```

`checkpoints` has exactly `denoise`, `vox_mss`, `bass_mss`, `uformer_vocals`,
`uformer_bass`. Each value is an evidence record plus `path`, `sha256`,
`revision` as specified in the runbook. The checkpoint path is exactly
`checkpoints/NAME.pth`. The snapshot must support the remote immutable revision
and source checksum. Vendor Git commits must match pins and be clean, including
untracked source files. Checkpoint bytes are hashed before test access; the
adapter cannot download missing files. Review checkpoint/source licenses too.

## Generated development and gate/power records

Do not hand-author these records. `develop` writes `development.json` with
`run` and `observations` references, final successful `run.json`, JSONL and CSV
observations. `lock` requires all these files committed unchanged. It verifies
development's source commit is an ancestor, its committed config matches,
its device/cohort/tool references match, and its executor code is unchanged.
Each observation has song/clip/stem/split/model/condition/seed, five features
in the configured order, scores for all ten graphs, degradation provenance,
timings and missingness. Duplicate/missing/unregistered/test rows are rejected.

`lock` writes `gate-lock.json` with `design_sha256`, `development` reference
and `selection`. Selection contains `gates` keyed `model/stem`, `power_curves`
for all 16 endpoints × three seeds, `validation_endpoints`, `power_exclusions`,
`N_power` and `power_status`. Every gate saves candidates, folds, training-song
IDs, feature schema, complete-song exclusions and fitted winner parameters.
Portable JSON stores scaler/regression parameters or tree arrays; no untrusted
pickle is loaded. Source rows identify each fold/feature by array order.

Use the generated file's reference for `gate_lock`. Commit it and the generated
integer N_power in a separate prospective config commit after human review.
Changing the output JSON or config to invent power/fit results fails exact
reconstruction. A null generated N_power, insufficient fold count, missing
source, an unsupported cohort or too few eligible test songs keeps test closed.
