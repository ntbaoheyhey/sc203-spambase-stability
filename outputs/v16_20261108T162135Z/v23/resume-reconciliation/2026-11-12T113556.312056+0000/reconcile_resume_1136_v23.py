"""Reconcile the supplied handoff using original metadata only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/resume-reconciliation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/handoff reconciliation: authority=D-0/W.6/5b; duplicate check=original committed receipts, frozen requests and active identities; account=none/quota=0 GPU. Only small metadata checks and documentation; preserve all sealed science and existing jobs.')
rels = ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
        'v23/f0-paired-identity-v1/receipt.json', 'v23/joint-freeze-closure-v1/receipt.json',
        'v20b/blend-plan-resume-check-v23/collected/exact-launch-contracts/result.json',
        'v23/postmetric-pareto-bindings/blend-score-o01-post-r1-v23/receipt.json',
        'v23/postmetric-pareto-bindings/blend-score-p01-post-r1-v23/receipt.json']
pins = {}
for rel in rels:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
cert = read(base / rels[4])
assert cert['tests'] == 40 and cert['errors'] == cert['failures'] == cert['metric_calls'] == 0
jobs = {}
for name in ['dft-f0-gate-v23', 'fgd-f0-gate-v23', 'blend-plan-resume-audit-v23',
             'blend-score-o01-post-r1-v23', 'blend-score-p01-post-r1-v23']:
    folder = base / 'v20b' / name
    jobs[name] = dict(submitted=(folder / 'submission.json').exists(),
                      intended=(folder / 'submission-intent.json').exists(),
                      saved_status=read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None)
record = dict(utc=utc(), documents=docs, pins=pins, jobs=jobs,
              status='RECONCILED_ORIGINAL_MISSING_ONLY_CONTINUATION',
              metric_calls=0, statistical_calls=0, new_jobs=0, gpu_hours=0,
              free_bytes=shutil.disk_usage('.').free)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'commits-since-prompt.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — supplied continuation reconciled\n\n'
        '| Item | State | Evidence / continuation |\n|---|---|---|\n'
        '| Phase R; W.1 replay; W.2 private cache; W.3 research/contracts/profile | DONE | Existing committed receipts retained; Phase R analysis/audit hashes verified. |\n'
        '| Matched CPU F0 training, renders and 38 score collections | DONE | Original paired-identity receipt verified; no metric repeated. |\n'
        '| Independent F0 gates | IN PROGRESS | Both original jobs RUNNING in the 11:35Z read-only poll. |\n'
        '| Frozen Pareto request ownership | DONE | Original joint freeze verified. |\n'
        '| Missing-only continuation contracts | DONE | Original Kaggle certificate: 40 tests, zero failures/errors/metric calls. |\n'
        '| Two post-metric continuations | IN PROGRESS | Both prepared, not submitted at this reconciliation; exactly one preserved request per parent. |\n'
        '| Resumed report audit contracts | IN PROGRESS | Original job COMPLETE; collect its original result next. |\n'
        '| Complete Pareto report; G-F1; robustness; F2 | NOT STARTED | Complete support and unchanged independent gates remain required. |\n'
        '| W.4-W.6 operations | IN PROGRESS | Kaggle-only compute; Mac metadata/orchestration only. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. No amendment re-recorded; no scientific results recalculated.\n')
progress('RESULT v23/handoff reconciled; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile original missing-only continuation',
           'Submit the verified o01 post-metric continuation once; verify p01 inputs and submit once; collect original completed resume-audit certificate. Keep both original F0 gates running.',
           [dest, report])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))))
