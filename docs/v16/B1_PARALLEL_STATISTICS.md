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
measured full-cohort speedup or completion-time guarantee. Selected-test analysis
and its separate 2300-slot family are unchanged.
