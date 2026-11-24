"""Reload the existing dispatcher only during its observed idle interval."""
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import time

root=Path.cwd();log=root/'.qa/v28/cpu_dispatch.log'
def workers():
    rows=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True).splitlines()
    result=[]
    for line in rows:
        parts=line.strip().split(None,2)
        if len(parts)==3 and 'scripts/v25/dispatch_mentor_cpu.py --watch' in parts[2] and 'caffeinate ' not in parts[2]:
            result.append((int(parts[0]),int(parts[1]),parts[2]))
    return result

deadline=time.monotonic()+65
record=dict(reason='User-requested verified account pool expansion',remote_job_changes=0)
while True:
    current=workers();assert len(current)<=1,'Another dispatcher is already starting'
    if not current:break
    tail=log.read_text().splitlines()[-1]
    try:last=json.loads(tail)
    except json.JSONDecodeError:last={}
    age=(datetime.now(timezone.utc)-datetime.fromisoformat(last['utc'])).total_seconds() if last.get('event')=='CPU_QUEUE' else 999
    if 0<=age<20:
        manifests=[json.loads(p.read_text()) for p in (root/'outputs/v25/jobs').glob('*/manifest.json')]
        assert not any(m.get('status')=='SUBMITTING' for m in manifests),'Preserve ambiguous submission'
        pid=current[0][0]
        assert workers()==current
        record.update(previous_pid=pid,last_completed_cycle=last['utc'],idle_age_seconds=age)
        os.kill(pid,signal.SIGTERM)
        for _ in range(30):
            if not workers():break
            time.sleep(.1)
        assert not workers(),'Previous dispatcher has not exited'
        break
    if time.monotonic()>deadline:raise RuntimeError('No observed idle interval; dispatcher preserved')
    time.sleep(1)
assert not (root/'STOP').exists() and not (root.parents[1]/'STOP').exists()
with log.open('ab',buffering=0) as output:
    child=subprocess.Popen(['caffeinate','-i',str(root/'.qa/v15-remote/bin/python'),
        'scripts/v25/dispatch_mentor_cpu.py','--watch','--max-hours','48'],
        cwd=root,stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
(root/'.qa/v28/cpu_dispatch.pid').write_text(str(child.pid)+'\n')
time.sleep(2)
assert len(workers())==1,'Expected exactly one restarted dispatcher'
record.update(utc=datetime.now(timezone.utc).isoformat(),new_pid=workers()[0][0],active_dispatchers=1)
path=root/'outputs/account-onboarding/20261119/dispatcher_reload.json'
path.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record),flush=True)
