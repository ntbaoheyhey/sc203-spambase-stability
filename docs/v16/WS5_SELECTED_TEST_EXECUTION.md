# Selected validation artifact and one frozen test pass

This implementation continues the approved WS5 protocol. It does not create a
winner from an incomplete search. All 150 original slots must be resolved,
including failures, with 30 slots in each of five source folds. A positive,
feasible validation choice, its fitting-only normalizers, routes, importance
report and exact reconstructed validation audio are required before a freeze.
If the final outcome is `NO_NONTRIVIAL_SELECTION`, report it and create no method
freeze or selected-test run. The interrupted first trial remains FAIL.

`retain_selected_validation.py` reconstructs only the selected validation
artifact, checks its original pre-clamp/PCM receipts and makes zero new metric
calls or Optuna suggestions. It uses the existing concurrent storage accounting
with the unchanged 16 GiB validation allocation and 15 GiB headroom. Complete
selection, importance, runtime and retention metadata must be committed before
`b1_official_freeze.py` may create `FROZEN_SELECTION_v16.json`. That file must
then itself be committed before `b1_selected_execution.py` accepts any test work.

The freeze binds the exact validation outcome, source IDs, retained audio,
configuration, routes, normalizers, canonical runtime, original 1,400-sample
test manifest and implementation hashes. Test overlap, changed evidence, a
different fitting source set or replacing an existing freeze are refused.
Unseen or ambiguous labels route to S by the already fixed rule. No clean feature
or test score participates in routing or parameter selection.

The selected executor requires the complete fixed campaign, uses the same
common-prefix PCM16 support and canonical CPU scorer, and preserves the
Torch-first numerical loading order. Identical fixed-campaign score requests
are reused only with matching audio, reference, labels, runtime and completion
receipts. New requests receive one durable intent and result. Ambiguous metric
or render intents refuse automatic repeat. There is one fixed selected-test
output location and binding; changing a configuration cannot create a fresh
campaign through a command-line option.

On continuation, flattened scalar and embedding values are rejoined to their
actual completed metric receipts, not accepted merely because their JSON file
exists. The source/variant identity, freeze, render, reference, float archive
and PCM hashes must still agree before a sample is sealed as complete. No
official selected result exists at this checkpoint. The selected report and
full official integration remain pending; software checks are not B1 efficacy.

The inherited finalization schema checks passed 16 controls. The current
review passed 14 unittest methods: 11 invented-receipt lineage/reuse controls
and three generated-signal transfer tests containing 21 bitwise equivalence
cases. Missing freeze refuses before numerical imports, model loading or any
selected-output creation; incomplete validation refuses freeze creation.
Previous uncommitted source versions are preserved under `selected-adapter-review/before/`.
These checks did not read official audio, allocate trials, invoke metrics or
consume GPU hours. The review receipt explicitly identifies the unittest
record as post-execution ingestion, not a prospective launch record.

Evidence: `outputs/v16_20261108T162135Z/selected-adapter-review/result.json` and
`selection-finalization-controls/result.json`. Original KL/PQ/lag failures,
seven win rules, all samples and original fixed-test Holm family stay intact.

Final adapter review: selected statistics 25/25, selected rules 25/25 and lag
strata 26/26 generated-table controls passed. Four missing/incomplete-prerequisite
entry points refuse without creating selected outputs. The synthetic plot is
visually checked and clearly labelled. No official efficacy follows from these
controls. Freeze now pins the selected analysis before scoring. Validation
retention uses the reviewed realized-storage credit while preserving original
category limits and 15 GiB headroom. See selected-final-review/result.json.

Selected aggregate preparation now uses four group workers with two numerical
threads each. Its 2300-slot family and frozen validation normalizers are
unchanged; the fixed 4600-slot family stays separate. Twenty generated controls
pass in both controller and report environments, each matching its own
sequential reference bit for bit. This does not claim equivalence between the
two NumPy/SciPy versions. Freeze pins the new module before any selected test.
See B1_PARALLEL_STATISTICS.md. Neither active scorer was changed or restarted.

The prospective freeze also binds any completed final-availability continuation,
including its exact selection/importance, original journal, failure and lost-call
evidence. Commit its successful intent/result before creating a recovered freeze.
Sixteen generated lineage controls pass; no real selection or freeze was created.
See WS5_SELECTION_RECOVERY_PROVENANCE.md. Original active scorer sources remain
unchanged.
