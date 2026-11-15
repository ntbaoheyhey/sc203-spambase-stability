"""Explicit same-source concatenation proxy; never claim natural 90 s continuity."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['stage','infer'])
    parser.add_argument('--account',default='lquangnhtt',choices=['lquangnhtt','aajayagh'])
    parser.add_argument('--stage-job',default='k1-long-stage-r2')
    parser.add_argument('--attempt',type=int,default=1,choices=[1,2,3]);args=parser.parse_args()
    base=Path('outputs/v25/cohorts/k1_train12.json');k1=json.loads(base.read_text())
    cp=Path('outputs/v25/cohorts/k1_long_proxy4.json')
    if not cp.exists():
        pool=json.loads(Path('outputs/v25/cohorts/train_pool.json').read_text());sources=[];rows=[]
        for cls in ['vocal','no_vocal']:
            ids=sorted({r['source_id'] for r in k1['rows'] if r['vocal_class']==cls},
                key=lambda sid:hashlib.sha256(('20261114:K1-long:'+sid).encode()).hexdigest())[:2]
            for sid in ids:
                clean=next(r for r in k1['rows'] if r['source_id']==sid)
                clips=sorted([r for r in pool['rows'] if r['source_id']==sid],key=lambda r:int(r['id'].rsplit('deg',1)[1]))[:3]
                assert len(clips)==3
                sources.append(dict(source_id=sid,vocal_class=cls,item_ids=[r['id'] for r in clips]))
                for clip in clips:rows.append(dict(clip,vocal_class=cls,C_file=clean['C_file'],C_sha256=clean['C_sha256']))
        proxy=dict(status='LOCKED_K1_SAME_SOURCE_CONCATENATION_PROXY',dataset_revision=k1['dataset_revision'],
            clean_stage_sha256=k1['clean_stage_sha256'],parent_cohort_sha256=sha(base),sources=sources,rows=rows,
            construction='deg1 then deg2 then deg3 of each source; three distinct degraded clips of the SAME original 30-second interval',
            natural_contiguous_90s=False,limitation='The pinned dataset cannot provide three consecutive original-time intervals. This is a synthetic 90-second seam/length proxy, not natural full-song evidence.')
        cp.write_text(json.dumps(proxy,indent=2)+'\n')
    account=args.account
    assert args.phase=='infer' or account=='lquangnhtt'
    cohort=json.loads(cp.read_text());job='k1-long-'+args.phase+('-'+account if account!='lquangnhtt' else '')+'-r'+str(args.attempt);ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        cohort=cohort,cohort_sha256=sha(cp))
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=args.phase=='infer',enable_internet=args.phase=='stage',dataset_sources=[],kernel_sources=[])
    if args.phase=='stage':
        files={n:Path('scripts/v25',n).read_text() for n in ['k1_stage_worker.py','train_stage_worker.py']}
        spec.update(output_root='k1-long-stage',result_status='COMPLETE_K1_LONG_PROXY_STAGE')
        metadata['kernel_sources']=['lquangnhtt/sc203-v25-train-c-batch-r3']
        action="from k1_stage_worker import main; main(b['spec'])";output='k1-long-stage';timeout=1800
    else:
        old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
        sp=Path('outputs/v25/jobs')/args.stage_job/'collected/k1-long-stage/result.json'
        m=json.loads(sp.parents[2].joinpath('manifest.json').read_text())
        assert m['status']=='COMPLETE' and any(o['path']==str(sp) and o['sha256']==sha(sp) for o in m['outputs'])
        files={n:old['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']}
        files.update({n:Path('src/v25/engine',n).read_text() for n in ['core.py','runlog.py']})
        files.update({n:Path('scripts/v25',n).read_text() for n in ['k0_regeneration_worker.py','k1_long_worker.py']})
        files.update({n:Path('src/v25/toolkit',n).read_text() for n in ['align.py','detectors.py']})
        runtime_job='k0-stage-'+account+'-r1'
        rp=Path('outputs/v25/jobs')/runtime_job/'collected/k0-stage/result.json'
        rm=json.loads(rp.parents[2].joinpath('manifest.json').read_text())
        assert rm['status']=='COMPLETE' and rm['account']==account
        assert any(o['path']==str(rp) and o['sha256']==sha(rp) for o in rm['outputs'])
        spec.update(stage_sha256=sha(sp),runtime_sha256=sha(rp),wheels=json.loads(old['files']['wheels-expected.json']))
        metadata['kernel_sources']=[m['kernel_ref'],rm['kernel_ref']]
        if account!='lquangnhtt':
            receipt=Path('outputs/v25/provenance/k1_long_inputs_'+account+'.json');pin=json.loads(receipt.read_text())
            assert pin['private_verified'] and pin['owner']==account and not pin['error'] and pin['source_result_sha256']==sha(sp)
            spec.update(stage_sha256=pin['stage_result_sha256'],stage_result_name=pin['stage_result_name'])
            metadata['dataset_sources']=[pin['ref']];metadata['kernel_sources']=[rm['kernel_ref']]
        action="""from k0_regeneration_worker import sha
roots=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==b['spec']['runtime_sha256']]
assert len(roots)==1
for pin in b['spec']['wheels']['files']:assert sha(roots[0]/'wheels'/pin['filename'])==pin['sha256']
os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(roots[0]/'wheels')
from kaggle_runtime import configure
configure()
from k1_long_worker import main
main(b['spec'])""";output='k1-long';timeout=900
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,os,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
__ACTION__
'''.replace('__BLOB__',blob).replace('__ACTION__','\n'.join('    '+line for line in action.splitlines()))
    ast.parse(code);(folder/'run.py').write_text(code)
    inputs=[dict(ref=str(cp),sha256=sha(cp))]
    if args.phase=='infer':
        inputs.extend([dict(ref=str(sp),sha256=sha(sp)),dict(ref=str(rp),sha256=sha(rp))])
        if account!='lquangnhtt':inputs.append(dict(ref=str(receipt),sha256=sha(receipt)))
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=timeout,
        attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),result_path=output+'/result.json',collect_roots=[output,'runtime-lock.json'])
    for n,d in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=4,clips=12,natural_contiguous_90s=False)))


if __name__=='__main__':main()
