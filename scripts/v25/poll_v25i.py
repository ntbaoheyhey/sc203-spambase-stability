"""One metadata-only poll of known SC203 work; collect terminal tables on request."""
import argparse,json,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate

parser=argparse.ArgumentParser();parser.add_argument('--collect',action='store_true');parser.add_argument('--methods-only',action='store_true');args=parser.parse_args()
assert not Path('STOP').exists() and not Path('../../STOP').exists()
jobs=['a-pilot-lquangnhtt-r1','t5-assets-r2','k1-long-infer-aajayagh-r1','method-m02-r1','method-m03-r1','method-m05-r1','method-blend-p0-r1','method-blend-p1-r1','a-projection-r1','method-aggregate-r1','scale-forecast-r1']
folders=[Path('outputs/v25/jobs')/j for j in jobs if (Path('outputs/v25/jobs')/j/'manifest.json').exists()]
folders+=sorted(p.parent for p in Path('outputs/v25/jobs').glob('a-*-p*-r1/manifest.json'))
folders+=sorted(p.parent for p in Path('outputs/v25/jobs').glob('method-*/manifest.json'))
folders=list(dict.fromkeys(folders))
if args.methods_only:folders=[f for f in folders if f.name.startswith(('method-','scale-forecast-'))]
for folder in folders:
    path=folder/'manifest.json';m=json.loads(path.read_text())
    if m['status'] in ['PREPARED','SUBMISSION_REJECTED']:continue
    if m['status']=='COMPLETE' and m.get('end_utc'):continue
    api=authenticate(m['account'])
    try:s=api.kernels_status(m['kernel_ref'])
    except Exception as error:
        code=getattr(getattr(error,'response',None),'status_code',None)
        m['status_audit_error']=dict(observed_utc=datetime.now(timezone.utc).isoformat(),error_type=type(error).__name__,http_status=code)
        path.write_text(json.dumps(m,indent=2)+'\n');print('POLL_STOP_PLATFORM',folder.name,type(error).__name__,code,flush=True)
        break
    m['status']=s.status.name
    m['last_checked_utc']=datetime.now(timezone.utc).isoformat();path.write_text(json.dumps(m,indent=2)+'\n')
    print(folder.name,s.status.name,flush=True)
    if args.collect and s.status.name in ['COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'] and not m.get('end_utc'):
        r=subprocess.run([sys.executable,'scripts/v25/job.py','collect',str(folder)],capture_output=True,text=True)
        print(r.stdout[-1500:],flush=True)
        if r.returncode:print(r.stderr[-2000:],flush=True);continue
        m=json.loads(path.read_text())
        if s.status.name=='COMPLETE' and any(Path(o['path']).name=='RUN_REGISTRY.csv' for o in m['outputs']):
            r=subprocess.run([sys.executable,'-m','src.v25.toolkit.registry',str(path)],capture_output=True,text=True)
            print('REGISTRY',r.stdout,r.stderr[-1000:],flush=True)
            if r.returncode:raise RuntimeError('Registry import requires inspection')
