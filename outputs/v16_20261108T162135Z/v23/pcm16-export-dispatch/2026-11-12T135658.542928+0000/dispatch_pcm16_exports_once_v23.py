"""One bounded pass; first-submit certified original-seal transports only."""
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
binding = base / 'v23/f0-original-seal-export-bindings-v2-pcm16/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(binding)]) == binding.read_bytes()
dest = base / 'v23/pcm16-export-dispatch' / utc().replace(':', '')
dest.mkdir(parents=True)
terminal = {'COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED','REJECTED_NO_JOB'}
allowed = {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
targets = read(binding)['jobs']
assert len(targets) == len({j['account'] for j in targets}) == 8
progress('PRE-STEP v23/certified PCM16 export distribution: authority=W.6/5e; duplicate check=committed v2 bindings, original v1 templates unsubmitted, absent intents or preserve original submitted exporter; accounts=eight approved profiles/CPU/GPU=0. First-submit only with verified private input and current spare CPU slot; each worker reads original seals only, zero score/statistic/audio calls.')

def active(account):
    count = 0
    for row in read(jobs / 'kaggle-runs.json')['runs']:
        folder = Path(row['folder'])
        if row['account'] != account or row.get('gpu') or not (folder/'submission.json').exists() or (folder/'rejected-no-job.json').exists():
            continue
        status = read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {
            'utc': read(folder/'submission-intent.json')['utc'], 'status': 'UNOBSERVED'}
        if status['status'] not in terminal:
            assert (dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(status['utc'])).total_seconds() < 540, 'Fresh status needed'
            count += 1
    return count

def run(target):
    folder, account = Path(target['folder']), target['account']
    assert account in allowed and sha(folder/'spec.json') == target['spec_sha256']
    if (folder/'submission-intent.json').exists():
        return dict(folder=str(folder), status='PRESERVE_EXISTING_INTENT')
    try:
        if active(account) >= 5:
            return dict(folder=str(folder), status='DEFER_CPU_CAPACITY')
        for step, helper in [('verify','verify_parallel_inputs_v23.py'),('submit','submit_unique_pareto_v23.py')]:
            if step == 'submit' and active(account) >= 5:
                return dict(folder=str(folder), status='DEFER_CPU_CAPACITY')
            log = dest/(folder.name+'-'+step+'.log')
            with log.open('x') as stream:
                result = subprocess.run(['.qa/v15-remote/bin/python','.qa/v21/scripts/run_sc203_all_locks_v23.py',
                    '.qa/v21/scripts/'+helper,str(folder)],stdout=stream,stderr=subprocess.STDOUT)
            log.with_suffix('.redacted.log').write_text(log.read_text().replace(str(Path.home()),'<HOME>'))
            print(json.dumps(dict(folder=folder.name,step=step,returncode=result.returncode)),flush=True)
            if result.returncode:
                return dict(folder=str(folder),status='PARK_'+step.upper(),returncode=result.returncode)
        return dict(folder=str(folder),status=read(folder/'submission-result.json')['status'])
    except BaseException as exc:
        return dict(folder=str(folder),status='PARK_LOCAL_PREFLIGHT',error_type=type(exc).__name__,message=str(exc))

with ThreadPoolExecutor(max_workers=3) as pool:
    outcomes = list(pool.map(run, targets))
record = dict(utc=utc(),documents=docs,binding=dict(path=str(binding),sha256=sha(binding)),
              outcomes=outcomes,metric_calls=0,statistical_calls=0,gpu_hours=0,automatic_retries=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/PCM16 export distribution retained; evidence='+str(dest/'receipt.json'))
checkpoint('v23 checkpoint certified original PCM16 seal exports',
    'Poll original F0 gates, Pareto scorers and corrected transports; collect terminal selected reports. Launch deferred unique exporters only when their account has a free CPU slot.',
    [dest/'receipt.json',dest/Path(__file__).name,*dest.glob('*.redacted.log')])
print(json.dumps(dict(receipt=str(dest/'receipt.json'),outcomes=outcomes)),flush=True)
