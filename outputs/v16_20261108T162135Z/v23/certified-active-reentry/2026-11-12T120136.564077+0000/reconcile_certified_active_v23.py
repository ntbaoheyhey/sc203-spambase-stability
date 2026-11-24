"""Reconcile existing receipts and preserve the inherited finite dispatcher."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
dest = base / 'v23/certified-active-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 certified-owner continuation: authority=D-0/W.6/5b; duplicate check=original frozen ownership, submitted descendants, immutable receipts and active finite dispatcher; account=none/GPU=0. Metadata only; preserve existing submissions, collections and seals.')
ordered = ['docs/v21/STATE.md', 'docs/v20/AUTHORIZATION.md', 'docs/v21/HANDOFF_v21.md',
           'docs/v20/PROGRESS.md', 'docs/v21/BLOCKED.md', 'docs/v22/RECONCILE_v22.md',
           'docs/v22/PHASE_R_FINAL.md', 'docs/v22/DIRECTION_PROPOSAL.md',
           'docs/v22/RESEARCH_v22.md', 'docs/v22/DFT_DESIGN.md', 'docs/v22/PARETO_PROTOCOL.md',
           'docs/v22/METRIC_VALIDITY_FINDINGS.md', 'docs/v21/FGD_DESIGN.md']
document_pins = {p: sha(p) for p in ordered}
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v23/f0-paired-identity-v1/receipt.json', 'v23/joint-freeze-closure-v1/receipt.json',
            'v23/frozen-pareto-score-binding-v1/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
owners = []
for bound in read(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')['jobs']:
    original = Path(bound['folder'])
    target = read(original / 'inputs.json')
    descendants = []
    for path in jobs.glob('blend-score-*/inputs.json'):
        candidate = read(path)
        if (candidate.get('scorer_kind'), candidate.get('render_owner')) != (target['scorer_kind'], target['render_owner']):
            continue
        folder = path.parent
        if not (folder / 'submission-intent.json').exists():
            continue
        descendants.append(dict(folder=str(folder),
            status=read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None,
            identity=read(folder / 'submission.json') if (folder / 'submission.json').exists() else None,
            collected=sha(folder / 'summary-collection.json') if (folder / 'summary-collection.json').exists() else None))
    owners.append(dict(original=str(original), kind=bound['kind'], account=bound['account'], descendants=descendants))
gates = []
for arm in ['dft', 'fgd']:
    folder = jobs / (arm + '-f0-gate-v23')
    gates.append(dict(folder=str(folder), identity=read(folder / 'submission.json'),
                      saved_status=read(folder / 'latest-status.json'),
                      collected=(folder / 'summary-collection.json').exists()))
processes = [line.strip().replace(str(Path.home()), '<HOME>')
    for line in subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
    if any(name in line for name in ['dispatch_certified_pareto_once_v23.py', 'tools/v16_watch.py'])
    and ' -lc ' not in line]
record = dict(utc=utc(), status='RECONCILED_PRESERVE_CERTIFIED_DISPATCHER', documents=documents,
    ordered_document_pins=document_pins, pins=pins, frozen_owners=owners, original_gates=gates,
    preserved_processes=processes, free_bytes=shutil.disk_usage('.').free,
    new_jobs=0, metric_calls=0, statistical_calls=0, gpu_hours=0, audio_bytes_downloaded=0,
    pull_observation='Initial git pull --ff-only succeeded; the guarded re-entry also verified origin research-v5-panel without resetting evidence.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'commits-since-prompt.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — certified dispatcher continuation reconciled\n\n'
        '| Item | State | Evidence / continuation |\n|---|---|---|\n'
        '| Phase R and v22 research/validity/baselines; W.1 replay, W.2 cache, W.3 review/contracts/profile | DONE | Original committed receipts retained; key hashes verified below. |\n'
        '| Matched CPU F0 training, rendering and 38 scorer collections | DONE | Original paired-identity receipt verified; no training or scoring repeated. |\n'
        '| Independent F0.1/F0.2 gate reports | IN PROGRESS | Original sirvesta128 jobs retained; saved timestamps and identities in receipt. |\n'
        '| Frozen Pareto ownership, exact transport and missing-only recovery contracts | DONE | Existing freeze and original certificates retained. |\n'
        '| Full blend/PQ scoring | IN PROGRESS | Sole inherited finite dispatcher retained. Every original and submitted descendant inventoried; no second dispatcher. |\n'
        '| G-F1, ablations, two-seed robustness, F2 freeze | NOT STARTED / GATED | Full support and unchanged independent stage gates required. |\n'
        '| W.4-W.6 state, monitoring and accounting | IN PROGRESS | Kaggle-only compute; Mac metadata/orchestration, zero new GPU in this step. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. Earlier item-by-item tables remain historical; current evidence supersedes stale RUNNING or preparation descriptions. No amendment or sealed analysis repeated.\n')
progress('RESULT v23/D-0 certified-owner continuation: inherited dispatcher and original gates preserved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile inherited certified Pareto dispatcher',
    'Preserve the sole finite certified Pareto dispatcher; read original F0 logs, collect terminal small reports once, and prepare only the full-support seal-union report. F1/F2 remain gated.',
    [dest, report])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), preserved_processes=processes)), flush=True)
