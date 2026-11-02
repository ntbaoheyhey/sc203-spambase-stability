# Prospective v3 GPU study — prepared, NOT EXECUTED

This is the human runbook for criterion 8. **No GPU study, real-song gate or
power fit, training, or confirmatory test has been run during preparation.**
The committed protocol still has five null locks/values and confirmation is
CLOSED. CPU fixtures establish software behavior only. Do not run the legacy
`notebooks/SC203_MSR_GPU.ipynb` or resumable `msr_lab.experiment` for v3.

After the prerequisites below have been reviewed and committed, the one study
entry command, from the repository root in the prepared environment, is:

```sh
python scripts/v3/study.py confirm --out results/v3/confirm-001
```

Choose a fresh output name once. This command checks provenance, reconstructs
the validation gate and all power curves, claims the permanent receipt, runs
the locked test graphs and writes the complete-song family16 analysis. It has
no resume, reset, automatic download, checkpoint selection or pilot fallback.
With today's null locks it exits **2 before audio access or model creation**.
`--out` is an output location, never a new authorization to consume test.

## Runtime and dependencies (human preparation; not executed here)

Use a full Git checkout with protocol ancestry, on `research-v2` or a child;
a source ZIP without Git history is insufficient. Use a dedicated Linux x86-64
machine with an NVIDIA CUDA GPU, Python 3.11, torch 2.8.0/cu128 and a compatible
NVIDIA driver. GPU memory capacity and total runtime are **unmeasured**. Do not
change chunking or precision after a test failure. No training is performed.
MPS and CPU inference are deliberately rejected by this prospective path.

From the checkout root, these are setup commands for the human's runtime:

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements-v3-gpu.txt
python -m pip install --no-deps --no-build-isolation -e .
python tools/setup_sources.py
python scripts/v3/study.py runtime --out results/v3/runtime-001
```

Install the build backend `setuptools==84.0.0` (also in the requirements) before
the editable install. No notebook variables or prior Python imports are used.
The runtime command only inventories versions/device metadata; it does not
load models or cohort audio. It records Python patch version, Linux, driver,
CUDA, cuDNN, GPU model/capability and **every installed distribution version**.
Copy that exact object into the reviewed device lock. Export its `packages`
map as a fully resolved `name==version` requirements file, excluding only the
local editable `sc203-msr` project; commit it with the device evidence. On a
replacement runtime, install those exact versions (torch from cu128), then
the same source commit with `--no-deps --no-build-isolation -e .`. A different
resolved environment fails equality against the lock; do not repin at test.
The CUDA environment is not claimed to have been installed/validated here.

`requirements-v3-gpu.txt` pins the direct dependencies. The device lock pins
the full resolved environment and actual hardware before development/test.
The executor sets 4 threads, fp32, 5 s chunks, 50% overlap, deterministic
algorithms, no TF32, no cuDNN benchmark, and CUBLAS workspace `:4096:8` before
CUDA initialization. Unsupported deterministic kernels fail; there is no
automatic precision/device fallback. WPE runs on CPU with its pinned native
STFT/linear algebra and casts output to float32; neural inference is CUDA/fp32.

## Pinned source and checkpoint inputs

`tools/setup_sources.py` retrieves only these source commits:

| Source | Revision | Local directory |
|---|---|---|
| yongyizang/music-source-restoration | `ff5facb6bfb5e897e29afda985d9fcdfd33ecb3c` | `third_party/music-source-restoration` |
| ModistAndrew/xlance-msr | `7f55df1f84b127aaa27f57f9436538529ad09643` | `third_party/xlance-msr` |

The human must obtain exactly five checkpoints, after checking their source
terms and download budget. For Hugging Face, the immutable download URL is
`https://huggingface.co/REPO/resolve/REVISION/REMOTE_FILE`. All values are below;
do not use `main`, and do not download unused dereverb or other stems.

| REPO | REVISION | REMOTE_FILE | Local file |
|---|---|---|---|
| chenxie95/xlance-msr-ckpt | `c275b1fda995b98fc061ce571327f91b2ca666a2` | `denoise.pth` | `checkpoints/denoise.pth` |
| chenxie95/xlance-msr-ckpt | `c275b1fda995b98fc061ce571327f91b2ca666a2` | `vox_mss.pth` | `checkpoints/vox_mss.pth` |
| chenxie95/xlance-msr-ckpt | `c275b1fda995b98fc061ce571327f91b2ca666a2` | `bass_mss.pth` | `checkpoints/bass_mss.pth` |
| yongyizang/MSR_UFormers | `ae66d47313592d1c1e1d1ff8c977dcae5a037e6a` | `checkpoints/vocals.pth` | `checkpoints/uformer_vocals.pth` |
| yongyizang/MSR_UFormers | `ae66d47313592d1c1e1d1ff8c977dcae5a037e6a` | `checkpoints/bass.pth` | `checkpoints/uformer_bass.pth` |

Record each source SHA256/LFS object hash, revision, source snapshot and exact
locator in the device lock; compare local bytes to that source. The executor
checks all five before any test access. The copies are offline-only at runtime;
missing checkpoints cannot trigger a download. Do not commit checkpoint/audio
bytes, credentials, home-directory paths or vendor modifications.

## Data and lock preparation, in mandatory order

All JSON inputs and exact fields are in [V3_LOCK_SCHEMA.md](V3_LOCK_SCHEMA.md).
Paths are relative to the checkout and each reference is `{path, sha256}`.
Files must be committed, byte-identical to HEAD, and reference primary-source
snapshots with URLs/locators. A label, non-null placeholder or hash alone cannot
establish song identity, rights or absence of pretraining contamination.

1. Resolve the existing [BLOCKERS](BLOCKERS.md): official pilot song mapping,
   canonical aliases, complete checkpoint-specific training rosters for both
   systems, research rights and source attribution. The supported candidate is
   **MUSDB18-HQ processed references**, official 100 train/50 test. It remains
   unapproved. Human approval of license/download size is required before
   acquiring its multi-GB data. RawStems is not an automatic replacement.
2. Prepare roster, identity/license audits and manifest under `configs/v3/`,
   with source snapshots under `docs/evidence/v3/`. Keep authorized full stereo
   44.1 kHz mixture/vocals/bass WAVs under `data/v3/`. The manifest records file
   hashes, whole-song durations and deterministic crop intervals. Inventory
   and hashing by the data custodian are preparation, not test scoring; the
   executor does not open or hash test audio before its receipt. No target
   activity or test metric may be used to choose the test cohort.
3. Review and commit the cohort, metric/tool and device locks; update their
   three references in `configs/research_v3.json`. Leave `gate_lock` and
   `N_power` null. The protocol/config design and artifact pins must match the
   preregistered commit `8b32cdd282e226f8d75005e27546ea5e1922d02e`.
   The tool lock binds a passing `make test` receipt to source hashes, names
   SI-SDR/SNR/LSD, and explicitly records BSS_eval SDR and ViSQOL audio as
   **not run**. These optional tools are not silently replaced by LSD.
4. Run development on train/validation only, then commit its output metadata
   and metrics. This is a separate prerequisite, not a confirmation claim:

   ```sh
   python scripts/v3/study.py develop --out results/v3/development-001
   ```

   All ten graphs run for both models/stems at all 19 conditions and three
   degradation seeds. Test paths are skipped. No estimator is trained on test;
   learned gate estimators are small preregistered development fits, not new
   neural training. A failed development run must use a new output directory.
5. With those development files committed and the working tree clean, produce
   the gate/power candidate lock:

   ```sh
   python scripts/v3/study.py lock --development results/v3/development-001/development.json --out results/v3/selection-001
   ```

   The lock command validates complete development cells, five song folds,
   fit/holdout isolation and source/lock ancestry. It saves all candidate scores,
   fold assignments, training-song lists, serialized estimators, features,
   and held-out **validation-only** power inputs. Power uses all 16 endpoints,
   three seeds, 10,000 resamples and the registered n grid/Wilson criterion.
   `N_power=null` in output means **>500**, not 500. If N_power exceeds the
   eligible official 50 test songs, confirmation stays CLOSED; do not move
   train songs to test, enlarge n based on test, or lower thresholds.
6. Review the generated `gate-lock.json` and `power.csv`. Commit them and set
   `gate_lock` to that file's exact reference and `N_power` to its measured
   integer in the config. Record the human decision before test; do not hand
   edit the selected result. This must be a commit after development with no
   source changes. Confirmation reconstructs the gate and all power curves
   from the committed development observations and compares exact JSON hashes.

The metadata-only readiness command is
`python scripts/v3/study.py preflight --out results/v3/readiness-001`.
It always exits 2: it never grants permission or consumes test. Non-null
references remain PENDING until the entry command replays every check.
The existing `scripts/v3/preflight.py` remains available with the same policy.

## One test attempt and outputs

Use one durable authoritative `results/v3` filesystem for every checkout or
machine running this study. Preserve it across runtime shutdowns and back it
up before starting; do not start an independent copy with an empty receipt
registry. Multiple isolated disks cannot enforce a shared one-shot policy.
Output directories and the registry must support atomic exclusive mkdir and
fsync. No supervisor, notebook cell or shell loop may automatically retry.

Only after all checks, the study command creates
`results/v3/receipt-<cohort-sha256>-<locked-config-identity>/run.json` with
exclusive directory creation and fsync, **before constructing the model backend
or opening any test mixture/target**. Changing output name, relocating lock
files or changing display status cannot bypass it. The identity binds design,
N_power and all four lock content hashes. Even an empty directory left by a
crash counts as consumed. A failed test must keep both run and receipt; a human
must record any proposed deviation and what was seen, without deleting the
receipt or claiming an automatic retry is permitted.

Each fresh run writes `run.json` with source commit, command, seed, hardware,
versions, lock hashes, relative paths, start/end times and measured duration.
No runtime, GPU speed or result is inferred from a folder name.

| Stage | Files under the chosen output directory |
|---|---|
| runtime / preflight | `runtime.json` / `preflight.json`, `run.json` |
| develop | `observations.jsonl`, `scores.csv`, `missingness.csv`, `clip_deltas.csv`, `severe_harm.csv`, `development.json`, `run.json` |
| lock | `gate-lock.json`, `power.csv`, `run.json` |
| confirm | `observations.jsonl`, `scores.csv`, `missingness.csv`, `clip_deltas.csv`, `severe_harm.csv`, `analysis.json`, `song_deltas.csv`, `leave_one_song_out.csv`, `excluded_songs.csv`, `family16.csv` if eligible, `run.json` |

Observations include noise/RIR hashes, achieved SNR, target-free gate features,
node times/RTFs and selection flags. Test runs base/always/gate/oracle; oracle
uses the target only after the receipt and is a reference upper bound. CSVs
derive directly from those observations. The analysis uses complete active
songs with equal weights and the full Holm16 family, primary bootstrap203 and
diagnostic1203/2203. Generic summary column names such as `n_clips` in the
inherited summary helper refer to **input song deltas** in `family16.csv`;
`song_counts` and `song_deltas.csv` identify the independent denominator.
If complete-song n falls below max(50,N_power), analysis is BLOCKED after test
consumption, with exclusions and no family claim. It is not permission to retry.
RTFs are per uncached node including loading, not an end-to-end speed claim.

## Verification done in preparation

`make test` exercises synthetic CPU fixtures only for the new path, including
real development-bundle-to-lock wiring, metadata eligibility rejection,
portable gate predictions, WPE, all power endpoints and permanent receipt
behavior. The actual confirm command with today's config must exit 2 without
creating a receipt. A second synthetic attempt with another `--out` must fail
before backend/test access, even after an injected failure. Logs and exact
commit/results are recorded in the T016 PROGRESS entry and delivery evidence
(which also preserves the inherited T015 CPU logs). Existing
regression checks read old pilot CSVs; no new test audio is read.

Neither these checks nor a prepared runbook prove GPU compatibility or the
research hypotheses. The legacy notebook is preserved unchanged. The study
is **NOT RUN; CHƯA DONE**, and PREREGISTRATION/RUBRIC remain unchanged.

T016 delivery verification at committed source `e69e5530c4e8bb92a1afc0559f960a393dd86cf3`:
138 CPU tests, exact coverage 96.4021164021164%, lint and pilot checks
passed. The fast audit printed `SOFTWARE PASS; RESEARCH CHƯA DONE`; the actual
confirm command and readiness both exited 2 with null locks, without a receipt.
[Commands and measured durations](../results/v3/t016-committed-20261102T1544Z/run.json),
[acceptance and preservation](../results/v3/t016-delivery-20261102T1549Z/acceptance_check.json),
and [green source CI](../results/v3/t016-delivery-20261102T1549Z/ci_source_commit.json) are retained.
These checks used the committed checkout with an existing CPU dependency
environment and `PYTHONPATH=src`; the Linux/CUDA installation recipe was not run.
