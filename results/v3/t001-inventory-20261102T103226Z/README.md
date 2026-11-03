# T001 CPU inventory evidence

Evaluated source commit: `35839857e159d00a468f85c547f727f1fe51252f` on the permitted child branch
`orchestrator-sc203`. The check-only child branch `research-v2-t001-verification`
in `.qa/t001-checkout` starts at that same commit. Its copy of the rubric may
change; the original workspace rubric and all 215 snapshotted artifacts did not.

- `make test`: exit 0, 28.861559 seconds, 39 tests,
  exact coverage 92.10220673635308%; lint and preserved pilot verification pass.
- `PYTHON=python sh scripts/final_check.sh --fast --out results/v3/t001-inventory-20261102T103226Z-fast`:
  exit 0, 6.239941 seconds. This includes fixture tests,
  retrospective CSV reproduction, literature audit and metadata-only readiness.
- Research remains **CHƯA DONE**: 1 PASS, 3 FAIL, 6 BLOCKED. No inference,
  training, confirmation, full audit, GPU, listening, or paper build was run.
- CI success run 41401410673 belongs to PR #1 head `ea97480`, not the evaluated
  child commit. The PR-triggered query returned no workflow runs for `3583985`.

`run.json` records actual wall-clock timestamps, durations, CPU environment and
library versions. `make_test_coverage.json` is the actual first command's report;
the sibling `-fast/coverage.json` belongs to the second command.
`preserved_files.json` records all before/after hashes. `log_export.json` records
path-prefix substitution and raw/exported hashes for newly generated logs only.
No older output was rewritten. The six legacy path-bearing files are disclosed
in `legacy_absolute_path_inventory.json` and remain assigned to existing T003.

Raw logs remain in local orchestrator verification, and the ignored check-only
checkout retains the fast check's raw output. To rerun without changing old
outputs, create another isolated child checkout at this source commit, activate
the workspace `.venv` installed from `environment.lock`, set `PYTHONPATH=src`
and the CPU variables recorded in `run.json`, then run the two commands with a
fresh `--out` directory. No pretrained model assets are needed.
