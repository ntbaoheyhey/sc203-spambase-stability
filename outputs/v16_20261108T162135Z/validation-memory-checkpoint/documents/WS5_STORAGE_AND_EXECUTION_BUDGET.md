# Validation storage and execution budget

Verified 2026-11-08 22:11Z from metadata only. No official audio was read or scored, no trial was allocated and no rule was changed. The measured free space is a snapshot, not a reservation.

Available: **218.01 GiB**. The conservative fixed-test allocation is **175.41 GiB**, plus **15 GiB** headroom. A validation configuration retaining both variants for all 64 sources adds at most **3.18 GiB**. No compression savings are assumed.

| Trials per seed | Total | Fixed test + validation + headroom, GiB | Additional free capacity needed, GiB | Fits current disk | Adaptive TPE suggestions per seed after 10 startup trials |
|---:|---:|---:|---:|---|---:|
| 1 | 5 | 206.31 | 0.00 | yes | 0 |
| 5 | 25 | 269.94 | 51.94 | no | 0 |
| 10 | 50 | 349.48 | 131.47 | no | 0 |
| 11 | 55 | 365.39 | 147.38 | no | 1 |
| 15 | 75 | 429.02 | 211.01 | no | 5 |
| 20 | 100 | 508.55 | 290.54 | no | 10 |
| 30 | 150 | 667.63 | 449.62 | no | 20 |

After reserving the full fixed test and headroom, at most 8 arbitrary two-variant configurations fit under this bound. Equal allocation to five seeds supports only 1 per seed. Such an allocation provides no useful within-study importance estimate and is not silently substituted for the planned study.

The preregistration requires keeping local float outputs, and WS5 explicitly says to keep float output and out-of-range counts before the common clamp/PCM16 export. In-memory scoring with only output hashes would change that retention commitment. It is therefore not presented as a storage solution under the existing protocol. No waveform, older research result, environment or unrelated project file was removed. No separate external data volume was observed.

The executable fixed-test path still fits the conservative bound. Actual retained sizes may be smaller, but those savings cannot be guaranteed from the generated fixture or assumed in a launch plan. If the original scientific gates are resolved or explicitly amended, run only within a declared capacity envelope and recheck before each write. A larger retained validation campaign needs extra capacity or a separately documented prospective retention/execution design before any real trial. This resource finding does not authorize fewer source folds, unbalanced seeds, data removal, reduced precision or test-driven choices.

Evidence: `outputs/v16_20261108T162135Z/selection-storage-budget/{intent,result}.json`, `streaming-capacity-audit/result.json`, `PREREG_v16_B1.md` and `WS5_PROSPECTIVE_SELECTION.md`.

## Prospective operational redesign, 22:19Z

The arithmetic above remains the verified cost of retaining every trial waveform.
No such official trial has run. `WS5_STREAMING_RETENTION.md` now specifies a
different prospective WS5 execution design: intermediate audio is evaluated in
memory, with all numerical hashes, recipes and scores retained; the chosen
validation artifact is reconstructed, bit-verified and fully retained before
freeze. No existing output is deleted. This removes the 477.22 GiB intermediate
audio requirement without changing trial/fold counts, precision or metrics.
The full-float fixed-test retention is unchanged.

The combined provisional envelope is 175.41 GiB fixed test + 16 GiB validation
records/selected artifacts + 15 GiB headroom = 206.41 GiB. The whole-study
controller must enforce that envelope and recheck free capacity; it is not an
OS reservation. The generated-signal implementation has passed 25/25 controls,
including exact score/PCM agreement with the prior file-backed path and selected
float reconstruction. See `WS5_MEMORY_EXECUTION.md`. The original scientific
gates remain closed, so this is implementation evidence only.
