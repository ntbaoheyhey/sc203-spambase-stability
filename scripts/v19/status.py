"""Metadata-only keepalive snapshot; never launches or changes a scientific job."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import shutil
import subprocess
from common import OUT,now,read


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--handoff',action='store_true')
    args=parser.parse_args()
    root=OUT/'v19'
    launched=read(root/'selected-dispatch.json')
    process=subprocess.run(['ps','-p',str(launched['pid']),'-o','stat=,etime=,time=,command='],capture_output=True,text=True)
    alive=process.returncode==0 and 'scripts/v19/run_selected.py' in process.stdout and not process.stdout.lstrip().startswith('Z')
    count=len(list((OUT/'local-only/b1-selected-test/samples').glob('*-complete.json')))
    elapsed=(datetime.now(timezone.utc)-datetime.fromisoformat(launched['utc'])).total_seconds()
    rate=count/max(elapsed,1)*3600
    eta=(1400-count)/rate if rate else None
    results={p.name:read(p).get('status') for p in (root/'selected-run-result.json',root/'selected-analysis-result.json') if p.exists()}
    watcher=read(OUT/'watch/daemon.json')
    wp=subprocess.run(['ps','-p',str(watcher['pid']),'-o','stat=,command='],capture_output=True,text=True)
    walive=wp.returncode==0 and 'tools/v16_watch.py' in wp.stdout and not wp.stdout.lstrip().startswith('Z')
    flags=[p.name for p in Path('docs/v16/watch').glob('WAKE_CODEX_*') if p.suffix!='.json' and p.stat().st_mtime>=datetime.fromisoformat(read(root/'authorization.json')['utc']).timestamp()]
    value=dict(utc=now(),part_a='STOPPED_NO_FOURTH_ATTEMPT',cstar_samples=count,expected=1400,
        cstar_pid=launched['pid'],cstar_alive=alive,rate_samples_per_hour=round(rate,2),
        eta_scoring_hours=None if eta is None else round(eta,3),
        rate_is_estimate=True,results=results,free_gib=round(shutil.disk_usage('.').free/2**30,2),
        watcher_pid=watcher['pid'],watcher_alive=walive,wake_flags=flags,root_stop=Path('STOP').exists())
    if args.handoff:
        progress=Path('docs/v16/V19_PROGRESS.md')
        eta_text = 'pending' if eta is None else f'{eta:.2f}h (estimate)'
        with progress.open('a') as f:
            f.write(f"| {value['utc']} | B C* monitoring | {count}/1400; {rate:.1f}/h; ETA {eta_text} | {results or 'No terminal receipt'} |\n")
        p=Path('docs/v16/HANDOFF_v19.md')
        s=p.read_text().split('\n## Latest metadata snapshot')[0]
        p.write_text(s+'\n## Latest metadata snapshot\n\n'+json.dumps(value,indent=2)+'\n')
    print(json.dumps(value),flush=True)


if __name__=='__main__':main()
