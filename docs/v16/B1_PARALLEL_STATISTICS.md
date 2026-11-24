# Parallel group statistics, unchanged estimators

The fixed-test analysis entry point now prepares independent registered groups
with at most four spawned processes, two numerical-library threads per process.
It still requires all 1400 completed fixed-test sample receipts before analysis.
The existing scoring and validation controllers were not restarted or modified.

Each worker uses the existing FAD, source-bootstrap and target-guard functions.
Seed 20261108, 1000 source resamples, all 23 reported groups, the 4600-slot Holm
family and all seven success criteria are unchanged. Groups with identical
membership share computation but remain separate rows in the report. FAD and
guard intervals remain descriptive, without invented inferential p-values.

Only the parent holds the durable group-cache writer lock. Completed groups are
verified and reused; pending deterministic statistics can be recomputed from the
same pinned tables. No audio, inference or metric invocation is repeated by this
change. Worker source hashes, canonical FAD identity and STOP are checked. The
official runtime records the process/thread settings and pins the new module.

Verification: `parallel-aggregate-controls-v2/result.json` under the directory
named by `docs/v16/OUTPUT`: 18/18 PASS. Sequential and parallel reports have the
same canonical digest, including 512-dimensional rank-deficient synthetic
embeddings. Controls cover complete/partial cache recovery, no workers for an
already completed cache, corrupted-seal rejection, absent groups and worker
bounds. All fixtures are generated; these are software checks, not B1 results.

The first control attempt is retained as FAIL after nine passing checks. Its
partial-cache fixture copied completion seals that embedded the old paths.
The revised fixture binds copied generated results to their new paths before
testing recovery/corruption. Production cache checks were not weakened. A second
invocation of the old test was refused at its exclusive launch-file creation;
it performed no numerical work and changed no old receipt.

No fixed-test analysis has run yet. Parallel scheduling does not establish a
measured full-cohort speedup or completion-time guarantee.

## Selected analysis and statistical-runtime verification

The selected-test adapter now uses the same bounded group scheduling, with its
own unchanged 2300-slot Holm family. Its frozen official-validation denominators
remain explicit inputs, including unresolved attributes absent from validation.
There is no combined-family inference claim. The committed freeze will pin the
new selected scheduling module before any selected-test scoring can begin.

Twenty generated controls passed in each of two environments. The controller
environment has NumPy 2.1.3; the existing report/statistics environment has NumPy
1.26.4. The actual fixed and validation audio scorers both use NumPy 1.26.4,
SciPy 1.14.1 and PyTorch 2.8.0, as recorded in their bound runtime receipts.
The earlier term "scorer-side" for the controller environment was inaccurate;
the model worker runs separately. In each environment, sequential and parallel reports are bit-identical,
including 512-dimensional rank-deficient fixtures. The fixed-test controls also
passed 18/18 in the report environment. Cross-environment report digests differ;
these tests establish scheduling equivalence within each environment, not
bitwise numerical equivalence between package versions. Neither running scorer
nor its packages were changed. Actual report runtime versions remain recorded.

Evidence under the directory named by `docs/v16/OUTPUT`:
`selected-parallel-controls/result.json`,
`selected-parallel-controls-statistical-runtime/result.json`, and
`parallel-aggregate-controls-v2-statistical-runtime/result.json`.
All use generated tables, make no model calls and consume no GPU hours. No
official selected configuration, selected-test result or scientific verdict
exists at this checkpoint.
