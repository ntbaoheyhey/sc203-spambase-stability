"""Resume the committed private Pareto input plan, one original source at a time."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

base = Path('outputs/v16_20261108T162135Z')
plan = base / 'v23/pareto-binding-publication-repair-v1/grant-plan.json'
docs = reenter()
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(plan)]) == plan.read_bytes()
binding = base / 'v23/frozen-pareto-score-binding-v1/receipt.json'
value = read(binding)
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(binding)]) == binding.read_bytes()
assert len(value['jobs']) == 55
dest = base / 'v23/continued-private-pareto-inputs' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 continuation: authority=D-0/V change 2/W.6/5b; duplicate check=original binding, joint freeze, submission registry and latest gate polls; account=none/GPU=0. Reconcile prepared original scorers, preserve all existing jobs and receipts.')
record = dict(utc=utc(), documents=docs, plan=dict(path=str(plan), sha256=sha(plan)),
              binding=dict(path=str(binding), sha256=sha(binding)),
              jobs=[dict(folder=j['folder'], account=j['account'], kind=j['kind'],
                         submitted=(Path(j['folder']) / 'submission-intent.json').exists())
                    for j in value['jobs']], metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — resumed frozen Pareto scorer inputs\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R, W.1/W.2/W.3 and matched 77-step CPU pair | DONE | Prior original receipts retained; no rerun. |\n'
        '| F0 full-support independent gates | IN PROGRESS | Original sirvesta128 jobs read RUNNING at 08:07Z; preserve identities. |\n'
        '| Joint request freeze and 14/7/5 software contracts | DONE | Committed closure receipt and immutable planner. |\n'
        '| Unique remaining scorer bindings | DONE | 17 blend and 38 PQ owners in frozen-pareto-score-binding-v1. |\n'
        '| Private input verification and first submission | IN PROGRESS | Resume exact grant plan; only verified, never-submitted owners within free CPU capacity. |\n'
        '| Pareto report, G-F1, two-seed robustness and F2 | NOT STARTED | Complete evidence and unchanged scientific gates required. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. No amendment or metric repeated.\n')
progress('RESULT v23/D-0 continuation reconciled; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile resumed frozen Pareto inputs',
    'Finish exact private input grants/readback; submit unique committed blend/PQ owners within free CPU slots. Poll and collect original F0 gates. F1/F2 remain gated.', [dest, report])
refs = sorted({ref for job in read(plan)['jobs'] for ref in job['source_refs']})
for index, ref in enumerate(refs):
    assert not Path('STOP').exists()
    log = Path('.qa/v21/scripts') / ('pareto-private-grant-' + utc().replace(':', '') + '.log')
    with log.open('x') as stream:
        result = subprocess.run(['python3', '.qa/v21/scripts/plan_input_access_all_locks_v23.py',
            'grant', str(plan), '--index', str(index)], stdout=stream, stderr=subprocess.STDOUT)
    print(json.dumps(dict(index=index, ref=ref, returncode=result.returncode, log=str(log))), flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)
