"""Re-enter at the retained full-support F0/Pareto reporting boundary."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
dest = base / 'v23/report-continuation-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 report continuation: authority=D-0/5b/W.6; duplicate check=original gate identities, frozen 55-owner binding, all descendant intents and retained collections; account=none/GPU=0. Metadata reconciliation only; no scientific computation, submission or repeated amendment.')
pins = {}
for rel in ('v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v23/f0-paired-identity-v1/receipt.json', 'v23/joint-freeze-closure-v1/receipt.json',
            'v23/frozen-pareto-score-binding-v1/receipt.json',
            'v23/pareto-report-metadata-binding-v1/receipt.json'):
    p = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
    pins[str(p)] = sha(p)
binding = read(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')
owners = []
all_inputs = [(p, read(p)) for p in jobs.glob('blend-score-*/inputs.json')]
for bound in binding['jobs']:
    parent = Path(bound['folder'])
    original = read(parent / 'inputs.json')
    identities = []
    for p, inp in all_inputs:
        if (inp.get('scorer_kind'), inp.get('render_owner')) != (original['scorer_kind'], original['render_owner']):
            continue
        folder = p.parent
        if not (folder / 'submission-intent.json').exists():
            continue
        identities.append(dict(folder=str(folder),
            submitted=read(folder / 'submission.json') if (folder / 'submission.json').exists() else None,
            status=read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None,
            collection_sha256=sha(folder / 'summary-collection.json') if (folder / 'summary-collection.json').exists() else None))
    owners.append(dict(owner=str(parent), account=bound['account'], identities=identities))
selected = {}
for name in ('dft-f0-gate-v23', 'fgd-f0-gate-v23', 'blend-plan-report-metadata-v23'):
    folder = jobs / name
    selected[name] = dict(submission=read(folder / 'submission.json'),
        status=read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None,
        collected=(folder / 'summary-collection.json').exists())
record = dict(utc=utc(), status='RECONCILED_ORIGINAL_REPORT_CONTINUATION', documents=docs,
    head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(), pins=pins,
    selected=selected, owners=owners, free_bytes=shutil.disk_usage('.').free,
    metric_calls=0, statistical_calls=0, new_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'commits-since-prompt.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original reporting continuation\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R; research/validity/baselines; W.1 replay; W.2 private cache; W.3 contracts | DONE | Retain preceding verified closure receipts; no rerun. |\n'
        '| Matched CPU F0 training, rendering, 38 score collections | DONE | Original paired identity and score seals retained. |\n'
        '| Independent F0 gates | IN PROGRESS | Original submitted gates remain active; collect terminal reports only. |\n'
        '| Pareto frozen requests and report contracts | DONE | Original 55-owner freeze and passing 8/8, 11/11 report certificates retained. |\n'
        '| Full Pareto support, raw-seal audit and report | IN PROGRESS | Metadata audit submitted; preserve active owners and resolve only capacity-deferred owners. |\n'
        '| F1, ablations, two seeds, F2 freeze | NOT STARTED / GATED | Await independent unchanged F0 prerequisites. |\n'
        '| W.4–W.6 operations | IN PROGRESS | Kaggle compute only; Mac metadata/orchestration. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. Current observed identities supersede stale preparation and dispatcher descriptions. No amendment repeated.\n')
progress('RESULT v23/report continuation reconciled; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile retained F0 and Pareto report continuation',
    'Poll original F0 gates, active Pareto scorers and corrected PCM16 metadata/seal transports; collect only terminal small reports. Resolve deferred unique owners within verified CPU capacity; preserve original seals and independent F0/F1/F2 gates.',
    [dest, 'docs/v23/RECONCILE_v23.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), selected=selected)), flush=True)
