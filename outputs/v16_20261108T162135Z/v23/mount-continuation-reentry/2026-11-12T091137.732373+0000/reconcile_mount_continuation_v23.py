"""Resume the inherited mount diagnosis using metadata only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/mount-continuation-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/mount continuation reconciliation: authority=D-0/W.6/5b; duplicate check=original immutable receipts, submission identities and active process inventory; account=none/GPU=0. Verify small committed evidence, preserve all jobs and sealed requests; no scientific execution or download.')
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v23/f0-paired-identity-v1/receipt.json', 'v23/joint-freeze-closure-v1/receipt.json',
            'v23/frozen-pareto-score-binding-v1/receipt.json', 'v23/pareto-mount-diagnosis-v1/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    pins[str(path)] = sha(path)
jobs = read(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')['jobs']
owners = []
for row in jobs:
    folder = Path(row['folder'])
    owners.append(dict(folder=str(folder), kind=row['kind'], submitted=(folder/'submission.json').exists(),
                       status=read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else None,
                       collected=(folder/'summary-collection.json').exists()))
gates = []
for arm in ['dft', 'fgd']:
    folder = base / 'v20b' / (arm + '-f0-gate-v23')
    gates.append(dict(folder=str(folder), submission=read(folder/'submission.json'),
                      status=read(folder/'latest-status.json'), collected=(folder/'summary-collection.json').exists()))
processes = [line.strip().replace(str(Path.home()), '<HOME>')
             for line in subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
             if ('dispatch_frozen_pareto_wave_v23.py' in line or 'tools/v16_watch.py' in line)
             and ' -lc ' not in line]
record = dict(utc=utc(), status='RECONCILED_INHERITED_MOUNT_DIAGNOSIS', documents=documents, pins=pins,
              owners=owners, gates=gates, processes=processes, free_bytes=shutil.disk_usage('.').free,
              new_jobs=0, metric_calls=0, statistical_calls=0, gpu_hours=0, audio_bytes_downloaded=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
(dest/'commits-since-prompt.txt').write_text(subprocess.check_output(['git','log','--oneline','1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest/Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## '+record['utc']+' — inherited mount diagnosis reconciled\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R; W.1 replay; W.2 prepared dataset; W.3 research, contracts and profile | DONE | Original committed receipt hashes verified. |\n'
        '| Matched CPU F0 training, renders and 38 score collections | DONE | Original paired-identity receipt retained; no rescore. |\n'
        '| Independent F0 gates | IN PROGRESS | Preserve original identities; collect terminal reports only. |\n'
        '| Joint request freeze and unique scorer binding | DONE | Frozen ownership/hash receipt verified. |\n'
        '| Pareto scoring and mount recovery | IN PROGRESS | Collect original mount probe before any recovery. Hold unused global-search templates. |\n'
        '| G-F1, two-seed robustness, F2 | NOT STARTED | Independent stage gates remain binding. |\n'
        '| W.4-W.6 operations | IN PROGRESS | Kaggle-only compute, status-only watcher; small JSON/log collection only. |\n\n'
        'Evidence: `'+str(dest/'receipt.json')+'`. Current process inventory supersedes older statements about an active dispatcher. '
        'No amendment, sealed metric or running job repeated.\n')
progress('RESULT v23/mount continuation reconciliation saved; evidence='+str(dest/'receipt.json'))
checkpoint('v23 reconcile inherited mount diagnosis',
    'Collect original mount probe and terminal gate/Pareto reports; bind one distinct recovery only after path/hash certification. Hold unused global-search templates. F1/F2 remain gated.',
    [dest, report])
print(json.dumps(dict(status=record['status'], receipt=str(dest/'receipt.json'))), flush=True)
