"""Reconcile one submitted shard, collect immutable artifacts and charge exactly once."""
import argparse,subprocess,sys
from pathlib import Path
from sonic_refine.common import read_json,write_json,sha,now
from sonic_panel.kaggle_accounts import authenticate
OUT=Path('outputs/v8_20261107T051659Z')


def collect(index):
    folder=OUT/f'r2-s{index}'
    identity=read_json(folder/'identity-verified.json')
    ref=identity['kernel'];api=authenticate(ref.split('/')[0])
    status=api.kernels_status(ref).status.name
    write_json(folder/'remote-status.json',{'utc':now(),'kernel':ref,'status':status})
    print({'kernel':ref,'status':status},flush=True)
    if status not in ['COMPLETE','ERROR','CANCELLED']:return
    dest=folder/'download';prefix=str(folder/'result')+'/'
    if not (dest/'transfer.json').exists():
        subprocess.run([sys.executable,'scripts/v8/fetch_output.py','--kernel',ref,'--out',str(dest),'--prefix',prefix,'--workers','8'],check=True)
    evidence=dest/prefix
    if not (evidence/'session.json').exists():raise ValueError('Missing session evidence; reserve full budget and do not submit another shard')
    session=read_json(evidence/'session.json')
    for name,item in read_json(evidence/'artifact-manifest.json')['files'].items():
        p=evidence/name
        assert p.resolve().is_relative_to(evidence.resolve())
        assert sha(p)==item['sha256'] and p.stat().st_size==item['bytes'],name
    assert sha(evidence/'spec.json')==sha(folder/'spec.json')
    q=api.quota_view();g=q.gpu_quota
    snap={'utc':now(),'owner':ref.split('/')[0],'refresh_utc':str(q.quota_refresh_time),'used_hours':g.time_used.total_seconds()/3600,'remaining_hours':(g.total_time_allowed-g.time_used).total_seconds()/3600,'reserved_hours':g.time_reserved.total_seconds()/3600}
    path=folder/'quota-after.json'
    if not path.exists():write_json(path,snap)
    else:snap=read_json(path)
    before=read_json(folder/'quota-before.json')
    delta=max(0,snap['used_hours']-before['used_hours']) if before['refresh_utc']==snap['refresh_utc'] else None
    charged=max(session['conservative_t4_hours'],delta or 0)
    ledger=read_json(OUT/'budget-ledger.json');key=f'r2-s{index}'
    entry={'kernel':ref,'account':ref.split('/')[0],'charged_t4_hours':charged,'api_delta_hours':delta,'session_sha256':sha(evidence/'session.json'),'evidence':str(evidence),'status':status}
    if key in ledger['attempts']:assert ledger['attempts'][key]==entry
    else:
        ledger['attempts'][key]=entry
        ledger['charged_t4_hours']=ledger['opening_charged_t4_hours']+sum(x['charged_t4_hours'] for x in ledger['attempts'].values())
        ledger['remaining_to_submission_limit']=58-ledger['charged_t4_hours'];ledger['utc']=now()
        write_json(OUT/'budget-ledger.json',ledger)
        write_json(folder/'ledger-after.json',ledger)
    if not (folder/'collection.json').exists():write_json(folder/'collection.json',{'utc':now(),'status':'hash_verified_pending_cpu_replay','evidence':str(evidence),'session_sha256':sha(evidence/'session.json'),'artifact_manifest_sha256':sha(evidence/'artifact-manifest.json'),'charged_t4_hours':charged})
    print({'collected':str(evidence),'phase_charged':ledger['charged_t4_hours'],'shard_charged':charged},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);a=p.parse_args();collect(a.index)
