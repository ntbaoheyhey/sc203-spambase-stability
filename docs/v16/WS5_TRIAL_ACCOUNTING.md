# WS5 durable accounting and importance — synthetic verification only

Historical software checkpoint: the zero-trial and closed-gate statements below
describe its original pre-authorization state. Official validation is now
running under the approved KL/PQ/lag amendment. See `HANDOFF_v16.md` and
`WS5_IMPLEMENTATION_STATUS.md` for current execution, and
`WS5_FINAL_AVAILABILITY.md` for the prepared final-stage continuation. Real
fANOVA/PED-ANOVA still require the completed original study; the generated
controls documented here are not those results.

The scheduler, cache identity checks and inner source-CV execution are implemented. There are still **zero official-validation trials, zero B1 scores and no frozen selection**. The original Step0 and external evaluator gates remain closed. These controls verify software behavior; their invented objective values are not scientific evidence or TA2 hyperparameter findings.

## Trial allocation and recovery

`b1_trial_journal.py` allocates at most 30 slots for each of the five committed seeds, 150 in total. It durably records a reservation before asking Optuna for a configuration. Failed and interrupted slots consume their original allocation. A file lock excludes a second writer, and a single unfinished slot across all folds enforces serial execution. Sampling uses Optuna 4.5.0, seeded TPE, ten startup trials and no performance pruning.

Every transition has UTC, a linked event hash and a content-addressed snapshot containing the study and sampler state. Snapshots are private local pickle files; their hashes are checked before loading. They must never be loaded from an untrusted download. Runtime, implementation or specification changes block silent resume. Snapshot files and directory entries are flushed before publishing a journal reference. An uncertain write or Optuna update poisons that process: it must close and inspect/reopen the durable state. A torn journal is rejected; it is not silently truncated.

An interrupted trial resumes the same configuration. A durably stored result completes without calling the score provider again. A diagnosed unavailable evaluation remains FAIL and consumes its slot. Unexpected cache-integrity or runtime exceptions leave the current intent pending for inspection; the runner does not conceal them by skipping to another trial. Completed result values and constraints cannot be overwritten.

The first scheduler control passed 32/32. Its exact sources remain in `outputs/v16_20261108T162135Z/trial-journal-source-v1/`. The strengthened version passed 48/48, including failures before and after journal append, an in-memory Optuna completion failure, singleton/serial enforcement, changed-specification rejection and torn-write rejection. The budget fixture retained 50 failures among 150 allocations. No old receipt was replaced.

## Importance extraction

`b1_importance.py` runs fANOVA and PED-ANOVA separately for each study, on completed SSIM objectives, including infeasible trials. It reports complete and feasible counts, each estimator's raw and normalized importance, warning categories, and variation across the five studies. Seed and outer fold vary together; the reported variation is not a pure seed effect. Fold objectives are never pooled into one homogeneous study.

Empty, single-trial, constant-objective, constant-parameter and zero-total-importance cases are reported as undefined. In particular, an all-zero estimator output is not converted into Optuna's default uniform ranking. Exceptions remain failed estimates. Constraint outcomes are reported separately because fidelity importance is not importance for a feasible win. Learned route functions are not scalar search knobs.

The importance adapter passed 21 controls using existing synthetic studies and fabricated constant/empty cases. No new suggestions or real evaluations were made. fANOVA/PED-ANOVA on real WS5 trials remain outstanding.

## Nested-CV connection

`b1_selection_runner.py` connects the durable journal, cache validator and the previously tested source-CV arithmetic. Before each inner objective it gives the provider only the outer fitting sources. All variants of a source remain together. Each inner fit learns routes and input-error normalizers from its own fitting sources, and all four held-out partitions contribute to the pooled objective and guards.

The integrated fixture uses 40 invented sources with two invented variants each. It passed 25 controls: source isolation, retained variants, recovery after a stored result without rescoring, equal uninterrupted/resumed configurations and results, rejection of tampered caches, and completion under the 150-slot cap. One deliberately unavailable trial remained FAIL, leaving 149 completed; the runner did not replace it. Asking for more work after all five budgets were exhausted never called the provider.

This runner deliberately rejects official-val scope before writing files or invoking a provider. It has no real scoring adapter, outer-fold winner evaluation, final candidate comparison, freeze writer or selected-test launcher. Those components need verified execution provenance and the original gates or an explicit committed amendment. The current gate proposal is still pending. The existing 64-source EQ/Dynamics validation coverage limitation remains unchanged.

Evidence under `outputs/v16_20261108T162135Z/`: `b1-trial-journal-controls/`, `b1-trial-journal-controls-v2/`, `b1-importance-controls/`, `b1-score-cache-controls/`, and `b1-selection-runner-controls/`. Full synthetic snapshots and cached evaluations stay in untracked `local-only/`; portable intents, results and selected synthetic event records are retained for review.
