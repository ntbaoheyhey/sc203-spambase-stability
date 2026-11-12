"""Metadata-only continuation of the inherited active Pareto dispatcher."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/active-pareto-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/inherited Pareto continuation: authority=D-0/W.6/5b; duplicate check=original frozen ownership, submission identities, seals and active dispatcher; account=none/GPU=0. Verify small committed receipts and preserve the sole active blend dispatcher. No new job, metric or audio download.')
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v23/f0-paired-identity-v1/receipt.json', 'v23/joint-freeze-closure-v1/receipt.json',
            'v23/frozen-pareto-score-binding-v1/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
jobs = read(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')['jobs']
counts = {}
for kind in ['blend', 'pq']:
    selected = [j for j in jobs if j['kind'] == kind]
    counts[kind] = dict(bound=len(selected), submitted=sum((Path(j['folder']) / 'submission.json').exists() for j in selected))
gates = []
for arm in ['dft', 'fgd']:
    folder = base / 'v20b' / (arm + '-f0-gate-v23')
    gates.append(dict(folder=str(folder), submission=read(folder / 'submission.json'),
                      saved_status=read(folder / 'latest-status.json'),
                      collected=(folder / 'summary-collection.json').exists()))
processes = [line.strip().replace(str(Path.home()), '<HOME>')
             for line in subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
             if ('dispatch_frozen_pareto_wave_v23.py' in line or 'tools/v16_watch.py' in line)
             and ' -lc ' not in line]
record = dict(utc=utc(), status='RECONCILED_ACTIVE_ORIGINAL_PARETO', documents=documents,
              pins=pins, frozen_owners=counts, original_gates=gates, preserved_processes=processes,
              free_bytes=shutil.disk_usage('.').free, metric_calls=0, statistical_calls=0,
              new_jobs=0, gpu_hours=0, audio_bytes_downloaded=0,
              pull_remedy='Implicit git pull ff-only reported multiple branches; explicit origin research-v5-panel ff-only succeeded without history change.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'commits-since-prompt.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — active original Pareto dispatcher preserved\n\n'
                 '| Item | State | Evidence / continuation |\n|---|---|---|\n'
                 '| Phase R, W.1 replay, W.2 cache, W.3 research/contracts/profile | DONE | Original committed receipts retained; key hashes verified. |\n'
                 '| Matched CPU F0 training, renders and all 38 score collections | DONE | Original 77-step pair and existing complete-support identity receipt. |\n'
                 '| Independent F0 full-support gates | IN PROGRESS | Original sirvesta128 identities retained; collect only when terminal. |\n'
                 '| Joint request freeze and unique scorer bindings | DONE | Immutable request ownership and original 14/7/5 certificates retained. |\n'
                 '| Blend/PQ scoring | IN PROGRESS | Blend submitted ' + str(counts['blend']['submitted']) + '/' + str(counts['blend']['bound']) + '; PQ submitted ' + str(counts['pq']['submitted']) + '/' + str(counts['pq']['bound']) + '. Preserve active dispatcher and never duplicate intents. |\n'
                 '| Full Pareto report, G-F1, two-seed robustness, F2 | NOT STARTED | Full-support seals and unchanged independent gates still required. |\n'
                 '| W.4-W.6 monitoring, small reports and accounting | IN PROGRESS | Kaggle-only compute; no new GPU or bulky download. |\n\n'
                 'Evidence: `' + str(dest / 'receipt.json') + '`. No amendment or sealed scientific result repeated.\n')
progress('RESULT v23/inherited Pareto continuation: original dispatcher and gates preserved; frozen owner counts=' + json.dumps(counts) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile active Pareto continuation',
           'Preserve the active blend dispatcher; inspect original F0 gate progress and collect terminal reports. Dispatch only unsubmitted frozen PQ owners into verified free CPU slots. Prepare full Pareto seal-union/report on Kaggle; F1/F2 remain independently gated.',
           [dest, report])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), counts=counts)), flush=True)
