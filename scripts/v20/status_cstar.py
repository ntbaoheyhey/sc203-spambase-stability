"""Metadata-only monitoring; no launch, kill, analysis or metric calls."""
import datetime
import json
from pathlib import Path
import shutil
import subprocess

out=Path('outputs/v16_20261108T162135Z');dest=out/'v20a';local=out/'local-only/b1-selected-test'
def read(p):return json.loads(Path(p).read_text())
run=dest/'restart-01' if (dest/'restart-01/controller-launch.json').exists() else dest
launch=read(run/'controller-launch.json');watch=read(out/'watch/daemon.json')
def alive(pid,signature):
    p=subprocess.run(['ps','-p',str(pid),'-o','stat=,time=,etime=,command='],capture_output=True,text=True)
    return dict(pid=pid,alive=p.returncode==0 and signature in p.stdout and not p.stdout.lstrip().startswith('Z'),process=p.stdout.strip().split(maxsplit=3)[:3])
stamp=datetime.datetime.now(datetime.timezone.utc)
count=len(list((local/'samples').glob('*-complete.json')))
metrics=len(list((local/'scores').glob('*/*/result.json')))
elapsed=(stamp-datetime.datetime.fromisoformat(launch['utc'])).total_seconds()
value=dict(utc=stamp.isoformat(),completed_samples=count,expected_samples=1400,new_samples=count-972,
    metric_results=metrics,new_metric_results=metrics-2916,wall_seconds=round(elapsed,2),
    controller=alive(launch['pid'],'scripts/v20/resume_cstar.py'),
    watcher=alive(watch['pid'],'tools/v16_watch.py'),
    free_gib=round(shutil.disk_usage('.').free/2**30,2),root_stop=Path('STOP').exists(),
    watcher_stop=(out/'watch/STOP_WATCHER').exists())
if (run/'result.json').exists():
    result=read(run/'result.json');value['terminal_status']=result['status']
    if 'error' in result:value['error']=result['error']
    value['continuation_cpu_seconds_lower_bound']=result['continuation_cpu_seconds_lower_bound']
with (dest/'monitor.jsonl').open('a') as f:f.write(json.dumps(value)+'\n')
print(json.dumps(value),flush=True)
