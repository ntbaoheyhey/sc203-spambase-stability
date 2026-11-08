# Complete validation execution on generated fixtures

Verified from the inherited run completed at 2026-11-08 22:39Z. This is software
integration evidence only. **No official B1 audio, real validation trial, frozen
selection or selected test score exists.** The original lag/KL/PQ gates remain
closed and the explicit amendment is still pending.

The source-CV scheduler now calls the in-memory audio scorer through a separate
worker. Selection retains Optuna 4.5.0 in the existing metrics environment; the
model environment, including its existing Optuna 4.9.0 dependency, is unchanged.
Only JSON crosses that boundary. The scoring runtime, source files, model hashes,
input hashes, PCM export and retained-waveform recipe are bound to the records.

The integration uses two previously generated stereo signals with ten explicit
identity aliases to exercise five source folds. These aliases are **not ten
independent observations**. The 150 allocations, fitted routes, intervals and
importance outputs are plumbing checks and cannot support any scientific claim.

All 17 integration checks passed. The study allocated 30 trials per seed/fold,
150 total, completed all 150, and retained zero pending trials. There were 600
new scalar/attribute/PQ evaluations on generated audio. Baseline cache reuse,
held-out evaluation, final candidate comparison, selected-artifact retention and
completed-study resume did not repeat those evaluations. fANOVA and PED-ANOVA
reported all five fixture studies; final comparison introduced no new suggestion.
Chosen float and PCM artifacts reconstructed exactly without rescoring.

Whole-study disk accounting enforces an explicit 175.41 GiB fixed-test envelope,
16 GiB validation envelope and 15 GiB headroom. The successful fixture used
113,519,520 allocated validation bytes, with 15,138 pre-write checks and 310
allocation audits. Minimum free space was 233,534,369,792 bytes. This is a
cooperative writer budget, not an OS quota; unrelated disk consumption must still
be checked. Intermediate trial WAV/float files were not retained, as specified
prospectively in `WS5_STREAMING_RETENTION.md`. No research output was deleted.

The measured fixture wall time was 359.43 seconds. Peak resident sizes were
222,134,272 bytes for the parent and 1,501,872,128 bytes for the worker. The
short generated signals, aliases and cache reuse prevent using these values as
a full-music campaign time or peak-memory estimate.

Two initial failures remain in the append-only registry. The first attempted
selection inside the model environment and refused its Optuna version after
nine successful budget/cache controls. The second correctly refused an immutable
runtime binding whose library-pool order differed. A zero-model-call diagnostic
identified Torch-first import ordering; the corrected separate worker matched
the original binding exactly. No package, numerical recipe or old cache was
rewritten to force acceptance. Exact failure sources are retained.

A receipt-label bug was found during ingestion: the successful run was registered
as `v16_worker_statistics` because an artifact loop shadowed the phase variable.
Its phase, hashes, scores and result identify the correct run unambiguously.
The original row remains unchanged; a separate mapping receipt records the
intended identity `v16_b1_split_runtime_selection_controls_v2`. The source at
launch was preserved before renaming the local loop variable. No experiment was
repeated to repair a label.

Evidence: `outputs/v16_20261108T162135Z/b1-split-runtime-selection-controls-v2/`,
`b1-budgeted-selection-controls/`, `b1-split-runtime-selection-controls/` and
`memory-binding-import-order/`; implementations `b1_study_budget.py`,
`b1_budgeted_journal.py`, `b1_budgeted_selection.py`, `b1_memory_worker.py` and
`b1_remote_memory_provider.py` under `scripts/v16/`.

Before official execution, the controller still needs explicit binding to the
permitted scientific protocol and one-to-one official manifests. The existing
synthetic aliases must never enter a real study. The 64-source validation
coverage limitation remains unchanged.
