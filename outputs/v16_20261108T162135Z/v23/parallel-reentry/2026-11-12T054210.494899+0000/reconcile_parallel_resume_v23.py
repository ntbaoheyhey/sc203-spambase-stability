"""Resume metadata only; preserve original F0 collectors and unfinished code."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/parallel-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 and unfinished Pareto transport: authority=D-0/W.6/5b/5e; duplicate check=original scorer identities, gate folders, serial blend submissions and active collector; account=none/GPU=0. Metadata only; preserve all completed work, running jobs and uncommitted preparation.')
pins = {}
for name in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
             'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
             'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
             'v23/f0-paired-identity-v1/receipt.json', 'v23/f0-gate-owner-local-plan-v2/receipt.json']:
    path = base / name
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
owners = []
for arm, first in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    samples = set()
    for i in range(1, 20):
        folder = base / 'v20b' / (first if i == 1 else arm.lower() + '-f0-score-' + format(i, '02d') + '-v23')
        inputs = read(folder / 'inputs.json')
        for filename in ['spec.json', 'inputs.json', 'submission.json']:
            path = folder / filename
            assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
        ids = {r['id'] for r in inputs['rows']}
        assert not samples.intersection(ids)
        samples.update(ids)
        collection = folder / 'summary-collection.json'
        owners.append(dict(arm=arm, folder=str(folder), identity=read(folder / 'submission.json'),
                           status=read(folder / 'latest-status.json'),
                           collection=sha(collection) if collection.exists() else None))
    assert len(samples) == 448
processes = [line.replace(str(Path.home()), '<HOME>') for line in subprocess.check_output(
    ['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
    if 'watch_f0_to_gate_ready_current_v23.py' in line or 'tools/v16_watch.py' in line]
blend = []
for p in sorted((base / 'v20b').glob('blend-dev-source-*/submission.json')):
    blend.append(dict(folder=str(p.parent), identity=read(p), status=read(p.with_name('latest-status.json'))))
counts = {arm: sum(r['collection'] is not None for r in owners if r['arm'] == arm) for arm in ['FGD', 'DFT']}
record = dict(utc=utc(), documents=documents, pins=pins, owners=owners, collections=counts,
              processes=processes, retained_blend=blend, free_bytes=shutil.disk_usage('.').free,
              new_jobs=0, metric_calls=0, statistical_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — resumed original collectors and unfinished parallel planning\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R, W.1 sampler, W.2 cache, W.3 research/contracts | DONE | Original committed receipts verified. |\n'
        '| F0 CPU pair, dev rendering, 38 unique scorer submissions | DONE | Original step-77 checkpoints and submitted owners retained. |\n'
        '| F0 original score collection and independent gates | IN PROGRESS | Collected ' + str(counts) + '; active original collector preserved. |\n'
        '| Pareto serial prefix / parallel suffix preparation | IN PROGRESS | Retain all submitted owners; inherited request planner is untested preparation. No parallel score dispatch. |\n'
        '| F1 / G-F1 / V.6 switch / F2 | NOT STARTED | Independent F0 gates remain required. |\n\n'
        'No amendment or scientific request repeated. Receipt: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/D-0: original collectors preserved; collections=' + str(counts) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile original F0 and unfinished parallel frontier',
    'Preserve the active F0 collector; run each original full-support gate on Kaggle after 19 collections. Finish disjoint request ownership certification before any parallel Pareto scoring; retain the submitted serial prefix. F1/F2 stay gated.', [dest, doc])
print(json.dumps(dict(status='RECONCILED', collections=counts, receipt=str(dest / 'receipt.json'))), flush=True)
