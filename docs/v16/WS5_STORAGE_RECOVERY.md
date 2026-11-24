# Concurrent storage accounting and first-trial interruption

The first real validation attempt after the import repair passed the actual
memory/file metric control and persisted 96 candidate/baseline score records.
It stopped during trial 0 when the storage guard refused a write. One B1-C metric
has an intent but no result, so its invocation is ambiguous. Keep that intent,
count the original trial as FAIL, and allocate no replacement beyond the original
150-slot budget. All persisted scores remain usable by exact identity. There is
no completed trial or selected method at this checkpoint.

The budget held the fixed-test allocated size from startup while the independent
fixed-test controller continued writing. A fresh read-only allocation audit found
that the whole original envelope still fits. The refusal therefore arises from
charging already-written fixed outputs twice: once through reduced disk free
space and again through the stale remaining reservation. The remaining margin is
small, so unrelated disk growth can still produce a legitimate stop.

`b1_live_budget.py` refreshes only the externally written fixed-test category
before a capacity refusal. It preserves validation write reservations, every
category limit, and the 15 GiB headroom. It still refuses genuine disk shortage,
category overflow, symlinks, filesystem changes and uncertain concurrent reads.
Five regression controls passed, including concurrent growth and genuine
shortage. No audio, score, model, numerical setting, sampler, fold, parameter
bound or study identity changes.

The new launcher records and verifies its committed wrapper hashes. The original
bound source files remain byte-identical, preserving the existing study/cache
identity and the running fixed controller. The interrupted trial remains in the
append-only journal. This is an operational repair, not a scientific gate change.

Evidence: `b1-official-validation/attempts/0001/result.json`,
`validation-budget-interruption-recovery/`, and `validation-live-budget/` under
the v16 output directory. Earlier failures and the original KL/PQ/lag deviations
remain public within the private project records.
