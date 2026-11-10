"""One bounded status pass over original Phase R and independent baseline owners."""
import datetime as dt
import json
from pathlib import Path
import subprocess

base = Path('outputs/v16_20261108T162135Z/v20b')
prefixes = ('codec-score-run1400-4part-', 'ablation-score-1-', 'baseline-gen-', 'baseline-score-')
jobs = []
for spec_path in base.glob('*/spec.json'):
    folder = spec_path.parent
    if not folder.name.startswith(prefixes) or not (folder/'submission.json').exists():
        continue
    spec = json.loads(spec_path.read_text())
    jobs.append((spec['account'], folder, spec['gpu']))
for account, folder, gpu in sorted(jobs):
    status_path = folder/'latest-status.json'
    saved = json.loads(status_path.read_text()) if status_path.exists() else {}
    if saved.get('status') in ['COMPLETE', 'ERROR', 'CANCELLED']:
        continue
    if saved.get('utc'):
        age = (dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(saved['utc'])).total_seconds()
        if age < 300:
            continue
    if gpu:
        command = ['python3', '.qa/v21/scripts/baseline_gpu_operation.py', 'poll', str(folder)]
    else:
        command = ['python3', '.qa/v21/scripts/phase_r_operation.py', 'poll', str(folder), '--next',
                   'Continue the highest unblocked section-5e work; preserve original jobs, collect terminal owners once, and poll within nine minutes.']
    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    saved = json.loads(status_path.read_text()) if status_path.exists() else {}
    print(json.dumps(dict(folder=str(folder), account=account, returncode=run.returncode, saved_status=saved)), flush=True)
    if run.returncode:
        print('Inspect retained operation evidence; no job action or automatic retry.', flush=True)
