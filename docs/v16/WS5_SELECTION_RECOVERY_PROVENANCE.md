# Preserve the final-selection recovery in the future test freeze

A prospective source review found that the prepared freeze bound the selected
configuration, importance, retained audio and original validation implementation,
but did not explicitly bind the separate final-availability continuation. That
continuation has not run. No selection or freeze has been created.

The freeze now requires the continuation's intent and successful result to be
committed before a recovered selection can be frozen. It verifies that the
result points to this exact selection and importance, allocated no additional
trials and preserved the original trial counts. It also binds the original
journal, failed controller receipt, five outer evaluations, both lost-call
intents, recovery sources, diagnosis and generated control evidence. These
hashes remain checked by the selected-test freeze on subsequent operations.

If a candidate records the known lost-call refusal but the continuation history
is missing, freezing refuses. An unfinished or failed continuation, changed
history, new allocation or later completion of a preserved lost call also
refuses. Ordinary results without this recovery do not acquire invented history.
This adds provenance checks; it changes no candidate, route, metric, trial,
statistical family, scientific criterion or active scoring implementation.

Sixteen generated-metadata lineage controls passed. They cover a successful
fixture and failures involving result identity, counts, pending work, outer
evidence, scope, missing history, changed hashes and a later lost-call seal.
They are software checks, not validation results. The existing incomplete real
selection must still refuse before creating a freeze; there is no permission
to freeze a partial study.

After the actual final-availability continuation succeeds, commit its intent
and result with the complete selection, importance, runtime and retention
evidence, before invoking the freeze. Keep the original failures and the
unavailable-candidate count visible in the selection report. A
`NO_NONTRIVIAL_SELECTION` outcome still creates no freeze.

Evidence: `outputs/v16_20261108T162135Z/selection-recovery-provenance-controls/`.
Only future freeze code and this separate metadata helper changed. The two
original scoring processes remain in place.
