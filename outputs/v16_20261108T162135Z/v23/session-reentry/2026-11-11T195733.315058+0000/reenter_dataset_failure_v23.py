"""Reconcile the original W.2 failure without repeating any remote operation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/session-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/W.2 terminal reconciliation: authority=v23 D-0/W.1-W.6 and 5b; duplicate check=committed original identities, saved terminal status, preserved live sampler and Pareto collectors; account=lquangnhtt observations only/quota=0 GPU. No submit, download, scientific computation or credential access.')
rows = []
for name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'f0-sampler-v23', 'f0-dataset-v2-v23', 'blend-dev-source-03-v22'):
    folder = base / 'v20b' / name
    pins = {}
    for filename in ('spec.json', 'submission.json'):
        path = folder / filename
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
        pins[filename] = dict(path=str(path), sha256=sha(path))
    status_path = folder / 'latest-status.json'
    rows.append(dict(job=name, pins=pins, status=read(status_path),
                     status_sha256=sha(status_path),
                     collection_present=any((folder / n).exists() for n in ('metadata-collection.json', 'summary-collection.json'))))
pins = {}
for rel in ('v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v22/f0-sigma-original40-v1/sigma.json', 'v23/prepared-dataset-preparation-v2/receipt.json'):
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
processes = [line.replace(str(Path.home()), '<HOME>') for line in
             subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
             if any(s in line for s in ('bounded_observation_v22.py collect-json', 'collect_sampler_summary_v23.py', 'tools/v16_watch.py')) and ' -lc ' not in line]
record = dict(utc=utc(), documents=documents, original_jobs=rows, original_hashes=pins,
              processes=processes, disk_free_bytes=shutil.disk_usage('.').free,
              new_jobs=0, metric_calls=0, gpu_hours=0, audio_bytes_downloaded=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original W.2 terminal state reconciled\n\n'
                 '| Item | State | Evidence |\n|---|---|---|\n'
                 '| W.1 sampler | IN PROGRESS: COMPLETE kernel, original collector pending | Original identity and saved poll in receipt below. |\n'
                 '| W.2 dataset | IN PROGRESS: original worker ERROR; diagnosis required | Original worker retained; no recovery submitted. |\n'
                 '| F0 paired CPU | IN PROGRESS: both original workers RUNNING | Existing CPU pair is preserved. |\n'
                 '| W.3 literature / outline | DONE | Prior research-closeout receipt; no repeat review. |\n'
                 '| W.3 encoder-X implementation | NOT STARTED | F1 training remains gated. |\n'
                 '| F1 / F2 | NOT STARTED | No F0 quality result. |\n\n'
                 'Phase R and sigma bytes still match committed evidence. No new authorization, job, metric, analysis or asset download. '
                 'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original W.2 dataset worker needs diagnosis\n\n'
                 '- Item: f0-dataset-v2-v23 reports ERROR; failure location and dataset creation state are not yet known.\n'
                 '- Evidence: `' + str(dest / 'receipt.json') + '` and original latest-status.json.\n'
                 '- Attempts: one submitted CPU worker; zero recoveries.\n'
                 '- Next alternative: preserve the active original collectors, retrieve the small original log/failure receipt under the account lock, then repair only the diagnosed cause.\n'
                 '- User decision: none for authorized diagnosis/recovery; no integrity or gate waiver.\n')
progress('RESULT v23/W.2 original ERROR retained; CPU pair running; original collectors preserved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile original dataset failure and active collectors',
           'Collect W2 original failure log under the existing account mutex; retain original sampler/Pareto collectors and CPU pilots. Finish native-dev access and I/O; GPU retry requires W1 PASS and verified prepared dataset.',
           [dest, doc, blocked], ['Original W2 worker ERROR: diagnose before recovery'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), jobs=[(r['job'], r['status']['status']) for r in rows])))
