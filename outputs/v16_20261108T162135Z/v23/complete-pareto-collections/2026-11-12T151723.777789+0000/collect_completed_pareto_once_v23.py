"""One finite metadata collection pass, serialized per SC203 account."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
dest = base / 'v23/complete-pareto-collections' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
allowed = {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
groups = {}
for folder in sorted(jobs.glob('blend-score-*')):
    if (folder / 'summary-collection.json').exists() or not (folder / 'submission.json').exists():
        continue
    if not (folder / 'latest-status.json').exists() or read(folder / 'latest-status.json')['status'] != 'COMPLETE':
        continue
    inputs = read(folder / 'inputs.json')
    if 'exact_transport' not in inputs:
        continue
    meta = read(folder / 'spec.json')
    assert meta['account'] in allowed and not meta['gpu']
    assert inputs['scorer_kind'] in ('blend', 'pq')
    groups.setdefault(meta['account'], []).append(folder)
progress('PRE-STEP v23/finite original Pareto collections: authority=V change2/W.6/5b; duplicate check=terminal COMPLETE, absent summary collection, immutable original identities and exact-transport owner; accounts=' + ','.join(sorted(groups)) + '/GPU=0. Serialize each account; preserve all metric seals and download selected small reports only. No automatic retry or scientific computation.')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))

def collect_group(item):
    account, folders = item
    outcomes = []
    for folder in folders:
        assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 60_000_000_000
        if (folder / 'summary-collection.json').exists():
            outcomes.append(dict(folder=str(folder), status='PRESERVED_EXISTING_COLLECTION'))
            continue
        kind = 'blend-score' if read(folder / 'inputs.json')['scorer_kind'] == 'blend' else 'supplemental-pq'
        log = dest / (folder.name + '.log')
        with log.open('x') as stream:
            result = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/run_sc203_all_locks_v23.py',
                '.qa/v21/scripts/collect_resumed_pareto_results_v2_v23.py', str(folder), '--kind', kind],
                env=env, stdout=stream, stderr=subprocess.STDOUT)
        log.with_suffix('.redacted.log').write_text(log.read_text().replace(str(Path.home()), '<HOME>'))
        summary = folder / 'summary-collection.json'
        row = dict(folder=str(folder), account=account, returncode=result.returncode,
                   status='COLLECTED' if summary.exists() else 'PARKED_NEEDS_DIAGNOSIS',
                   summary_sha256=sha(summary) if summary.exists() else None)
        outcomes.append(row)
        print(json.dumps(row), flush=True)
    return outcomes

outcomes = []
with ThreadPoolExecutor(max_workers=4) as pool:
    for result in pool.map(collect_group, sorted(groups.items())):
        outcomes.extend(result)
record = dict(utc=utc(), documents=docs, outcomes=outcomes,
              new_jobs=0, metric_calls=0, statistical_calls=0, gpu_hours=0, automatic_retries=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/finite original Pareto collections retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 checkpoint original Pareto result collections',
           'Continue full-support Pareto metadata and raw-seal audits on Kaggle; diagnose only failed collectors, resolve recorded access/capacity deferrals, and preserve both F0 gate jobs.',
           [dest / 'receipt.json', dest / Path(__file__).name, *dest.glob('*.redacted.log')])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), owners=len(outcomes))), flush=True)
