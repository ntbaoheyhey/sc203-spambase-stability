"""Reuse the frozen T6 worker on one completed approved TRAIN staging part."""
import argparse,ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('part',type=int,choices=range(4));parser.add_argument('--batch',type=int,choices=[1,2],default=1);args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    tag='' if args.batch==1 else '_b2';jobtag='' if args.batch==1 else '-b2'
    cp=Path('outputs/v26/cohorts')/('train_pool_extension'+tag+'.json');cohort=json.loads(cp.read_text())
    name=f'v26-train-c{jobtag}-p{args.part}-r1';proof,manifest,result=verified(name,'train-stage/result.json')
    ids=cohort['source_ids'][args.part*128:(args.part+1)*128]
    assert result['pool_sha256']==sha(cp) and result['dataset_revision']==cohort['dataset_revision']
    assert result['status'] in ['COMPLETE_VERIFIED_TRAIN_C','COMPLETE_AUDITED_TRAIN_C']
    assert result['n_sources']==128 and {r['source_id'] for r in result['rows']}==set(ids)
    rows={r['source_id']:r for r in result['rows']};sources=[];excluded=[]
    for sid in ids:
        row=rows[sid];assert row['official_split']=='train'
        if not row['eligible_for_cohort']:excluded.append(dict(source_id=sid,reason=row['rejection_reason']));continue
        assert (row['frames'],row['sample_rate'],row['channels'])==(1323000,44100,2)
        sources.append(dict(source_id=sid,ref=manifest['kernel_ref']+'/train-stage/'+row['C_file'],file=row['C_file'],path_suffix='train-stage/'+row['C_file'],sha256=row['C_sha256'],bytes=row['C_bytes']))
    assert len(sources)==result['n_eligible'] and sources
    original=unpack(Path('outputs/v25/jobs/t6-vocals-train198-r1/run.py'))
    env_path,_,environment=verified('t6-vocals-train198-r1','v25-vocals/environment.json')
    rule=Path('docs/v24/VOCAL_LABELS.md');assert sha(rule)==original['spec']['rule_sha256']==environment['inherited_rule_sha256']
    files={k:v for k,v in original['files'].items()}
    # Current worker adds explicit expected-checkpoint assertions, with unchanged separator/rule.
    files['vocal_worker.py']=Path('scripts/v25/vocal_worker.py').read_text()
    assert files['stems.py']==Path('src/v25/toolkit/stems.py').read_text()
    for n,s in files.items():ast.parse(s,filename=n)
    account=manifest['account'];assert account==('aajayagh' if args.batch==1 else 'lquangnhtt')
    job=f'v26-t6-extension{jobtag}-p{args.part}-r1';ref=account+'/sc203-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(original['spec'],job=job,account=account,kernel_ref=ref,code_commit=commit,split='train',sources=sources,expected_checkpoints=environment['checkpoints'],expected_settings=environment['settings'])
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\nif __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n    for n,s in b["files"].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n    from vocal_worker import main\n    main(b["spec"])\n'
    ast.parse(code);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],kernel_sources=[manifest['kernel_ref']])
    m=dict(account=account,kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in [cp,proof,env_path,rule,Path('docs/v26/prereg/TRAIN_POOL_EXTENSION.md')]],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=7200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='v25-vocals/result.json',collect_roots=['v25-vocals'],source_ids=[r['source_id'] for r in sources],excluded=excluded,pool_sha256=sha(cp),purpose='Approved C-only frozen T6 domain recruitment; no restoration metrics',allocation_after_all_four_parts=True)
    if args.batch==2:
        note=Path('docs/v26/prereg/TRAIN_POOL_EXTENSION_B2.md');m['inputs'].append(dict(ref=str(note),sha256=sha(note)))
    for n,d in [('kernel-metadata.json',meta),('manifest.json',m)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,eligible=len(sources),excluded=len(excluded),submitted=False)))

if __name__=='__main__':main()
