"""Resume completed finite dispatch from immutable receipts, metadata only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/dispatch-complete-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 post-dispatch reconciliation: authority=D-0/W.6/5b; duplicate check=completed finite dispatcher receipt, immutable original gates and parent seals; account=none/GPU=0. Metadata only; no resubmission, metric or dataset change.')
dispatch = base / 'v23/certified-pareto-dispatch/2026-11-12T114927.144369+0000/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(dispatch)]) == dispatch.read_bytes()
required = ['docs/v21/STATE.md', 'docs/v20/AUTHORIZATION.md', 'docs/v21/HANDOFF_v21.md',
            'docs/v20/PROGRESS.md', 'docs/v21/BLOCKED.md', 'docs/v22/RECONCILE_v22.md',
            'docs/v22/PHASE_R_FINAL.md', 'docs/v22/DIRECTION_PROPOSAL.md',
            'docs/v22/RESEARCH_v22.md', 'docs/v22/DFT_DESIGN.md', 'docs/v22/PARETO_PROTOCOL.md',
            'docs/v22/METRIC_VALIDITY_FINDINGS.md', 'docs/v21/FGD_DESIGN.md']
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v23/f0-paired-identity-v1/receipt.json', 'v23/joint-freeze-closure-v1/receipt.json',
            'v23/frozen-pareto-score-binding-v1/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
jobs = []
for folder in sorted((base / 'v20b').iterdir()):
    if not folder.is_dir() or not (folder.name.startswith(('blend-score-', 'blend-plan-')) or '-f0-gate-' in folder.name):
        continue
    if not (folder / 'submission.json').exists():
        continue
    jobs.append(dict(folder=str(folder), identity=read(folder / 'submission.json'),
                     saved_status=read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None,
                     summary=sha(folder / 'summary-collection.json') if (folder / 'summary-collection.json').exists() else None))
processes = [line.strip().replace(str(Path.home()), '<HOME>') for line in
             subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
             if any(s in line for s in ['dispatch_certified_pareto_once_v23.py', 'tools/v16_watch.py']) and ' -lc ' not in line]
assert not any('dispatch_certified_pareto_once_v23.py' in p for p in processes)
receipt = dict(utc=utc(), status='RECONCILED_FINITE_DISPATCH_COMPLETE', reentry=docs,
               ordered_documents={p: sha(p) for p in required}, pins=pins,
               dispatcher=dict(path=str(dispatch), sha256=sha(dispatch)),
               deferred=[r for r in read(dispatch)['outcomes'] if r['status'] in ('DEFER_CPU_CAPACITY', 'PARK_PRIVATE_ACCESS')],
               jobs=jobs, preserved_processes=processes, free_bytes=shutil.disk_usage('.').free,
               metric_calls=0, statistical_calls=0, new_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
(dest / 'commits-since-prompt.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1146b981..HEAD'], text=True))
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — finite dispatcher completed; original results next\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R; W.1 sampler; W.2 private cache; W.3 novelty/contracts | DONE | Original evidence preserved; no analysis or training repeated. |\n'
        '| Matched CPU F0 pair, rendering and 38 score collections | DONE | Original paired identity and sealed results retained. |\n'
        '| F0 gate reports | IN PROGRESS | Original jobs preserved; poll and collect once terminal. |\n'
        '| Finite Pareto distribution | DONE | Dispatcher finished at its receipt timestamp; no dispatcher remains active. |\n'
        '| Remaining Pareto owners and complete report | IN PROGRESS | Collect terminal reports; resolve only recorded capacity/access deferrals. |\n'
        '| Report input contracts | IN PROGRESS | Original eight-test job COMPLETE in saved observation; original certificate not yet collected. |\n'
        '| F1, robustness, ablations and F2 | NOT STARTED / GATED | Independent F0 evidence remains required. |\n'
        '| W.4-W.6 operations | IN PROGRESS | Kaggle compute only; Mac metadata/orchestration. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. This supersedes the stale statement that the finite dispatcher is active. No amendment repeated.\n')
progress('RESULT v23/D-0 finite dispatcher complete; original gates and all frozen owners retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile completed Pareto dispatch and original gates',
           'Poll original gates/Pareto; collect terminal small reports once, starting with the eight-test report-input certificate. Resolve recorded deferrals without duplicating any owner.',
           [dest, report])
print(json.dumps(dict(status=receipt['status'], receipt=str(dest / 'receipt.json'), deferred=receipt['deferred'])), flush=True)
