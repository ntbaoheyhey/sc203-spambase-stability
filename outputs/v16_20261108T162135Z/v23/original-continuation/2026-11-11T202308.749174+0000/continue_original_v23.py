"""Metadata-only v23 reconciliation and serialized original-owner polling."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

action = sys.argv[1] if len(sys.argv) > 1 else 'reconcile'
assert action in ('reconcile', 'poll')
docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = ['fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'f0-sampler-v23', 'blend-dev-source-03-v22']
dest = base / 'v23/original-continuation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/' + action + ': authority=v23 D-0, W.1-W.6 and 5b/5e; '
         'duplicate check=committed original identities and saved terminal receipts; '
         'account=lquangnhtt CPU observations only/quota=0 GPU. Preserve original jobs, '
         'all seals and inherited code; no resubmission, scoring or audio transfer.')
paths = [dest]
rows = []
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
for name in jobs:
    folder = base / 'v20b' / name
    for filename in ['spec.json', 'submission.json']:
        path = folder / filename
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
    assert spec['account'] == 'lquangnhtt' and not spec['gpu'] and identity['kernel_id']
    prior = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    rc = None
    if action == 'poll' and prior.get('status') not in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
        assert not Path('STOP').exists()
        before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
        result = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/bounded_observation_v22.py',
                                 'poll', str(folder), '--remote'], env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
        rc = result.returncode
        paths.extend(sorted(set((folder / 'polls').iterdir()) - before))
        paths.append(folder / 'latest-status.json')
    status = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    rows.append(dict(job=name, account=spec['account'], kernel_id=identity['kernel_id'],
                     spec_sha256=sha(folder / 'spec.json'), submission_sha256=sha(folder / 'submission.json'),
                     observation=status, poll_returncode=rc,
                     collection_present=(folder / 'metadata-collection.json').exists()))
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v22/f0-sigma-original40-v1/sigma.json', 'v23/sampler-replay-preparation-v1/receipt.json',
            'v23/research-closeout/2026-11-11T192434.164601+0000/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
processes = [s.replace(str(Path.home()), '<HOME>') for s in
             subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
             if any(x in s for x in ['bounded_observation_v22.py collect-json', 'tools/v16_watch.py'])
             and ' -lc ' not in s]
record = dict(utc=utc(), action=action, documents=docs, original_jobs=rows, evidence_hashes=pins,
              observed_processes=processes, disk_free_bytes=shutil.disk_usage('.').free,
              head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
              new_submissions=0, new_metrics=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
if action == 'reconcile':
    doc = Path('docs/v23/RECONCILE_v23.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — continuation reconciled from original identities\n\n'
                     'D-0 DONE: original Phase R/sigma/preparation/research receipt bytes match HEAD. '
                     'W.3 literature and outline DONE; encoder-X implementation NOT STARTED. '
                     'W.1 original sampler and CPU pilots remain IN PROGRESS until their terminal receipts. '
                     'W.2 private dataset IN PROGRESS; F0 quality pending; F1/F2 NOT STARTED and gated. '
                     'No authorization duplicated and no job or metric repeated. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    paths.append(doc)
progress('RESULT v23/' + action + ': ' + json.dumps([(r['job'], r['observation'].get('status')) for r in rows]) +
         '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 ' + action + ' original F0 and sampler owners',
           'Collect original terminal sampler and paired CPU checkpoints once; diagnose W.1 before any GPU spend. '
           'Finish W.2 private cache and native-dev evaluation timing on Kaggle; F1/F2 remain gated.', paths)
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), jobs=rows, processes=processes)), flush=True)
