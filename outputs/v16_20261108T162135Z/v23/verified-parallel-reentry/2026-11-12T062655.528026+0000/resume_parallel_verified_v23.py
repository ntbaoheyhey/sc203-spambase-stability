"""Reconcile persisted original owners without scientific computation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/verified-parallel-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 verified continuation: authority=D-0/W.6/5b/5e; duplicate check=original scorer, render and reservation identities, persisted gate folders and active original controller; account=none/GPU=0. Metadata only; preserve completed work and all original owners.')
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v23/f0-paired-identity-v1/receipt.json', 'v23/f0-gate-owner-local-plan-v2/receipt.json',
            'v23/blend-reserved-render-binding-v1/receipt.json',
            'v23/blend-parallel-render-plan-v2/reservation.json',
            'v20b/blend-parallel-check-v23/collected-summary/blend-parallel-contracts/result.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
reservation = read(base / 'v23/blend-parallel-render-plan-v2/reservation.json')
rows = []
for path in sorted((base / 'v20b').glob('*/submission.json')):
    name = path.parent.name
    if '-f0-score-' not in name and not name.startswith(('blend-render-', 'blend-dev-source-', 'f0-gate-')):
        continue
    collection = path.with_name('summary-collection.json')
    rows.append(dict(folder=str(path.parent), identity=read(path), identity_sha256=sha(path),
                     status=read(path.with_name('latest-status.json')) if path.with_name('latest-status.json').exists() else None,
                     summary_sha256=sha(collection) if collection.exists() else None))
counts = {}
for arm, first in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    names = {first} | {arm.lower() + '-f0-score-' + format(i, '02d') + '-v23' for i in range(2, 20)}
    selected = [r for r in rows if Path(r['folder']).name in names]
    assert len(selected) == 19
    counts[arm] = sum(bool(r['summary_sha256']) for r in selected)
submitted_renders = [Path(r['folder']).name for r in rows if Path(r['folder']).name.startswith('blend-render-')]
processes = [line.replace(str(Path.home()), '<HOME>') for line in subprocess.check_output(
    ['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
    if 'watch_f0_to_gate_ready_current_v23.py' in line or 'tools/v16_watch.py' in line]
record = dict(utc=utc(), documents=documents, pins=pins, owners=rows, collections=counts,
              submitted_renders=submitted_renders, processes=processes,
              free_bytes=shutil.disk_usage('.').free, metric_calls=0, statistical_calls=0, new_jobs=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — verified continuation after summary\n\n'
        '| Item | State | Evidence / continuation |\n|---|---|---|\n'
        '| Phase R; W.1 sampler; W.2 cache; W.3 research/contracts | DONE | Original committed evidence retained and key hashes reverified. |\n'
        '| Matched CPU F0 training, 38 renders and scorer submissions | DONE | Original 77-step pair; retain every original scorer. |\n'
        '| F0 collection and independent gates | IN PROGRESS | Collected ' + str(counts) + '; preserve original controller. |\n'
        '| Parallel blend contracts and 58-source reservation | DONE | Original Kaggle 10/10 certificate; 17 bound render bundles. |\n'
        '| Parallel blend rendering | IN PROGRESS | Submitted ' + str(len(submitted_renders)) + '/17; only first-submit remaining owners into verified free slots. |\n'
        '| Blend request ownership, scoring and report | NOT STARTED | Freeze exact existing-seal reuse and unique request ownership on Kaggle before scoring. |\n'
        '| F1/G-F1, V.6 switch and F2 | NOT STARTED | Independent F0 quality gates still required. |\n\n'
        'No repeated amendment, sealed result or running job. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/D-0 continuation: collections=' + str(counts) + ', submitted renders=' + str(len(submitted_renders)) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile verified F0 and parallel render continuation',
           'Preserve original F0 collector; submit each unique full-support gate after its 19 collections. Poll original blend renders, collect only terminal JSON, and dispatch remaining reserved renders into verified free CPU slots. Freeze global request ownership before scoring; F1/F2 remain gated.', [dest, doc])
print(json.dumps(dict(status='RECONCILED_ORIGINAL_OWNERS', collections=counts, submitted_renders=submitted_renders)), flush=True)
