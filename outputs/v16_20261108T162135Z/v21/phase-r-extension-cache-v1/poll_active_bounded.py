"""One active-owner status pass; preserve collecting owners and remote jobs."""
import datetime as dt
import json
from pathlib import Path
import subprocess

base = Path('outputs/v16_20261108T162135Z/v20b')
names = ('codec-score-', 'ablation-score-', 'baseline-score-', 'codec-metadata-', 'bootstrap-', 'ablation-metadata-', 'extension-')
jobs = []
for path in base.glob('*/submission.json'):
    folder = path.parent
    if folder.name.startswith(names):
        spec = json.loads((folder/'spec.json').read_text())
        if not spec['gpu']: jobs.append((spec['account'], folder))
for account, folder in sorted(jobs):
    if Path('STOP').exists(): break
    status_path = folder/'latest-status.json'
    value = json.loads(status_path.read_text()) if status_path.exists() else {}
    if value.get('status') in ('COMPLETE','ERROR','CANCELLED'): continue
    if value.get('utc') and (dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(value['utc'])).total_seconds() < 240: continue
    commands = subprocess.check_output(['ps','-axo','command'],text=True).splitlines()
    collecting = [line for line in commands if ' -lc ' not in line and 'collect-json' in line
                  and ('bounded_observation.py' in line or 'scripts/v20/kaggle_job.py' in line)]
    owned = [path.parent for path in base.glob('*/submission.json')
             if json.loads((path.parent/'spec.json').read_text())['account'] == account]
    if any(str(owner) in line for owner in owned for line in collecting):
        print(json.dumps(dict(account=account,name=folder.name,status='COLLECTOR_OWNS_SERIALIZED_STATUS_REFRESH')),flush=True)
        continue
    helper = '.qa/v21/scripts/bounded_observation.py'
    subprocess.run(['python3','-m','py_compile',helper],check=True)
    result = subprocess.run(['python3',helper,'poll',str(folder)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    value = json.loads(status_path.read_text()) if status_path.exists() else {}
    print(json.dumps(dict(account=account,name=folder.name,returncode=result.returncode,status=value.get('status'),utc=value.get('utc'))),flush=True)
    if result.returncode: print(result.stdout[-1000:].replace(str(Path.home()),'<HOME>'),flush=True)
