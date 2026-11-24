"""Build and submit one bounded R2 shard, with immutable intent and budget gate."""
import argparse,base64,io,subprocess,zipfile
from pathlib import Path
from sonic_refine.common import read_json,read_jsonl,write_json,sha,digest,now
from sonic_panel.kaggle_accounts import authenticate
OUT=Path('outputs/v8_20261107T051659Z')
OLD=Path('outputs/v5_panel_20261106T025157Z')

def main(index,push):
    assert index in [1,2] and not Path('STOP').exists()
    folder=OUT/f'r2-s{index}'
    if (folder/'submission-intent.json').exists():raise RuntimeError('Submission intent exists; reconcile remote job, do not submit again')
    lock=read_json(OUT/'r1-lock.json')
    for f,h in lock['files'].items():assert sha(f)==h,f
    adapter=read_json(OUT/'audio-adapter-lock.json')
    for f,h in adapter['files'].items():assert sha(f)==h,f
    dataset=read_json(OUT/f'dataset-s{index}/verified.json');assert dataset['status']=='verified_private'
    rows=read_jsonl(OUT/'r2-manifest.jsonl')[(index-1)*237:index*237];assert len(rows)==237
    inputs=read_json(OUT/f'inputs/verification-s{index}.json')
    audio={k:v for k,v in inputs['files'].items() if k.split('/')[1] in {r['id'] for r in rows}}
    files=[Path(x) for x in subprocess.check_output(['git','ls-files'],text=True).splitlines() if x.startswith(('src/sonic_refine/','src/sonic_panel/','vendor/sonicmaster/'))]
    files+=list(Path('src/sonic_v8').glob('*.py'))+[Path('docs/v8/PREREG_v8.md'),Path('scripts/v8/run_worker.py')]
    spec={'phase':'R2','rows':rows,'audio_files':audio,'config':{'solver':'Euler','steps':10,'guidance':1,'seed':0,'prompt':'original','segment_seconds':30},
       'source_files':{str(p):sha(p) for p in files},'prereg_sha256':lock['prereg_sha256'],
       'original_clap_sha256':read_json(OUT/'original-clap-pin.json')['sha256'],'r1_lock_sha256':sha(OUT/'r1-lock.json'),'audio_adapter_lock_sha256':sha(OUT/'audio-adapter-lock.json')}
    spec['identity_sha256']=digest(spec)
    folder.mkdir(parents=True,exist_ok=True)
    if (folder/'spec.json').exists():assert read_json(folder/'spec.json')==spec
    else:write_json(folder/'spec.json',spec)
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,str(p))
        z.write(folder/'spec.json','spec.json')
    (folder/'bundle.zip').write_bytes(stream.getvalue())
    asset=OLD/'b1/assets-status/outputs'/OLD.name/'b1/offline-assets/manifest.json'
    source=Path('scripts/v8/kaggle_run.py').read_text()
    for a,b in {'__BUNDLE__':base64.b64encode(stream.getvalue()).decode(),'__BUNDLE_SHA__':sha(folder/'bundle.zip'),'__OUT_REL__':str(folder/'result'),'__ASSET_SHA__':sha(asset),'__INPUT_SHA__':dataset['sha256']}.items():source=source.replace(a,b)
    compile(source,'run.py','exec');(folder/'run.py').write_text(source)
    ref=f'aajayagh/sc203-v8-reproduction-20261107-s{index}'
    meta={'id':ref,'title':f'SC203 v8 reproduction 20261107 s{index}','code_file':'run.py','language':'python','kernel_type':'script','is_private':True,'enable_gpu':True,'enable_internet':False,
          'dataset_sources':['aajayagh/sc203-frozen-assets-20261104',dataset['dataset']],'kernel_sources':['aajayagh/sc203-v5-offline-assets-20261106-a1'],'competition_sources':[]}
    write_json(folder/'kernel-metadata.json',meta)
    ledger=read_json(OUT/'budget-ledger.json');spent=ledger['charged_t4_hours'];r2=sum(v['charged_t4_hours'] for k,v in ledger['attempts'].items() if k.startswith('r2-'))
    assert spent+3.5<=58 and r2+3.5<=7
    if index==2:
        verify=read_json(OUT/'r2-s1/verification.json');assert verify['status']=='verified'
        projection=read_json(OUT/'r2-after-s1-projection.json');assert projection['decision']=='within_r2_budget'
    write_json(folder/'budget-gate.json',{'utc':now(),'ledger_sha256':sha(OUT/'budget-ledger.json'),'charged_t4_hours':spent,'r2_charged_t4_hours':r2,'estimate_before_margin':2.8,'margin':1.25,'estimate_with_margin':3.5,'hard_seconds':6300,'maximum_charge_without_session':3.5,'gate':58,'phase_cap':60,'r2_cap':7,'decision':'within_cap'})
    write_json(folder/'build.json',{'utc':now(),'spec_sha256':sha(folder/'spec.json'),'script_sha256':sha(folder/'run.py'),'commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()})
    if not push:return
    api=authenticate('aajayagh');q=api.quota_view();g=q.gpu_quota
    snap={'utc':now(),'account':'aajayagh','refresh_utc':str(q.quota_refresh_time),'used_hours':g.time_used.total_seconds()/3600,'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600}
    assert snap['available_hours']>=3.5;write_json(folder/'quota-before.json',snap)
    write_json(folder/'submission-intent.json',{'utc':now(),'kernel':ref,'script_sha256':sha(folder/'run.py'),'private':True})
    response=api.kernels_push(str(folder),timeout='6300',acc='NvidiaTeslaT4')
    write_json(folder/'submission.json',{'utc':now(),'response':response.to_dict()})
    actual='/'.join(response.to_dict()['url'].split('/')[-2:]);assert actual.split('/')[0]=='aajayagh'
    remote=folder/'remote';api.kernels_pull(actual,str(remote),metadata=True);m=read_json(remote/'kernel-metadata.json')
    for k in ['is_private','enable_gpu','enable_internet','dataset_sources','kernel_sources']:
        assert sorted(m[k])==sorted(meta[k]) if isinstance(m[k],list) else m[k]==meta[k]
    assert sha(remote/m['code_file'])==sha(folder/'run.py')
    write_json(folder/'identity-verified.json',{'utc':now(),'kernel':actual,'status':'verified_private_offline','script_sha256':sha(folder/'run.py')})
    print({'kernel':actual,'status':api.kernels_status(actual).status.name},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);p.add_argument('--push',action='store_true');a=p.parse_args();main(a.index,a.push)
