"""Package owner-local stages and the fixed 4 x 29 EXACT runtime pilot."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack

ACCOUNTS=['aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710']


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['stage','pilot']);parser.add_argument('account',choices=ACCOUNTS)
    parser.add_argument('--attempt',type=int,default=1,choices=[1,2,3,4])
    parser.add_argument('--stage-job');parser.add_argument('--runtime-job');parser.add_argument('--reuse-runtime-job')
    args=parser.parse_args();account=args.account
    cohort=Path('outputs/v25/cohorts/a_train64.json');matrix=Path('outputs/v25/cohorts/a_configs_requested.json')
    parent=Path('outputs/v25/jobs/a-stage-r1/collected/a-stage/result.json');staged=json.loads(parent.read_text())
    manifest=json.loads(parent.parents[2].joinpath('manifest.json').read_text())
    assert manifest['status']=='COMPLETE' and any(x['path']==str(parent) and x['sha256']==sha(parent) for x in manifest['outputs'])
    assert staged['n_items']==64 and staged['cohort_sha256']==sha(cohort)
    old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    job=f'a-{args.phase}-{account}-r{args.attempt}';ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        phase=args.phase,cohort_sha256=sha(cohort),matrix_sha256=sha(matrix))
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=args.phase=='pilot',enable_internet=args.phase=='stage',dataset_sources=[],kernel_sources=[])
    files={'k0_regeneration_worker.py':Path('scripts/v25/k0_regeneration_worker.py').read_text()}
    inputs=[dict(ref=str(parent),sha256=sha(parent)),dict(ref=str(matrix),sha256=sha(matrix))]
    if args.phase=='stage':
        identity=Path('outputs/v25/jobs/a-pcm-identity-r2/collected/a-identity/result.json')
        im=json.loads(identity.parents[2].joinpath('manifest.json').read_text())
        assert im['status']=='COMPLETE' and any(x['path']==str(identity) and x['sha256']==sha(identity) for x in im['outputs'])
        canonical=json.loads(identity.read_text())
        assert canonical['stage_sha256']==sha(parent) and canonical['cohort_sha256']==sha(cohort)
        assert canonical['n_items']==64 and all(r['pcm_identical'] for r in canonical['roundtrip_fixtures'])
        inputs.append(dict(ref=str(identity),sha256=sha(identity)))
        spec.update(runtime=dict(assets=old['spec']['assets'],wheels=json.loads(old['files']['wheels-expected.json'])),
            rows=canonical['rows'],revision=json.loads(cohort.read_text())['dataset_revision'],parent_stage_sha256=sha(parent),
            identity_result_sha256=sha(identity))
        files.update({n:Path('scripts/v25',n).read_text() for n in ['a_stage_worker.py','train_stage_worker.py']})
        files['test_transport_resume.py']=Path('tests/v25/test_transport_resume.py').read_text()
        metadata['dataset_sources']=['lquangnhtt/sc203-frozen-assets-20261106']
        wheel_receipt=Path('outputs/v25/provenance')/('wheels_'+account+'.json')
        wheel_pin=json.loads(wheel_receipt.read_text())
        assert wheel_pin['owner']==account and wheel_pin['ref'].startswith(account+'/') and wheel_pin['private_verified'] and not wheel_pin['error']
        metadata['dataset_sources'].append(wheel_pin['ref']);spec['offline_wheel_archive']=wheel_pin
        inputs.append(dict(ref=str(wheel_receipt),sha256=sha(wheel_receipt)))
        checkpoint_receipt=Path('outputs/v25/provenance')/('a_checkpoint_'+account+'.json')
        if checkpoint_receipt.exists():
            pin=json.loads(checkpoint_receipt.read_text())
            assert pin['owner']==account and pin['private_verified'] and not pin['error']
            checkpoint_file=next(f for f in pin['files'] if f['filename']=='checkpoint.json')
            spec['checkpoint']=dict(sha256=checkpoint_file['sha256'],source_ref=account+'/sc203-v25-a-stage-'+account+'-r3',
                source_checkpoint_sha256=pin['source_checkpoint_sha256'],n_items=pin['n_items'])
            metadata['dataset_sources'].append(pin['ref']);inputs.append(dict(ref=str(checkpoint_receipt),sha256=sha(checkpoint_receipt)))
        if args.attempt>1:
            prior=Path('outputs/v25/jobs')/f'a-stage-{account}-r{args.attempt-1}'
            pm=json.loads((prior/'manifest.json').read_text())
            assert pm['status'] in ['ERROR','CANCELLED','SUBMISSION_REJECTED']
        if args.reuse_runtime_job:
            runtime=Path('outputs/v25/jobs')/args.reuse_runtime_job/'collected/k0-stage/result.json'
            rm=json.loads(runtime.parents[2].joinpath('manifest.json').read_text())
            assert rm['status']=='COMPLETE' and rm['account']==account
            assert any(x['path']==str(runtime) and x['sha256']==sha(runtime) for x in rm['outputs'])
            assert json.loads(runtime.read_text())['status']=='COMPLETE_K0_STAGING'
            metadata['kernel_sources']=[rm['kernel_ref']]
            spec['reuse_runtime_sha256']=sha(runtime)
        action="""import subprocess
with Path('transport-tests.log').open('w') as log:
    subprocess.run([sys.executable,'test_transport_resume.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
from a_stage_worker import main
main(b['spec'])"""
        output='a-stage';roots=['a-stage','k0-stage'];timeout=3600
    else:
        stage_folder=Path('outputs/v25/jobs')/(args.stage_job or f'a-stage-{account}-r2')
        sp=stage_folder/'collected/a-stage/result.json';sm=json.loads((stage_folder/'manifest.json').read_text())
        assert sm['status']=='COMPLETE' and any(x['path']==str(sp) and x['sha256']==sha(sp) for x in sm['outputs'])
        stage=json.loads(sp.read_text());m=json.loads(matrix.read_text())
        # Selection is locked metadata only: two vocal and two no-vocal sources.
        rank=lambda r:hashlib.sha256(('20261115:A-pilot:'+r['source_id']).encode()).hexdigest()
        items=[r['id'] for cls in ['vocal','no_vocal'] for r in sorted([r for r in staged['rows'] if r['vocal_class']==cls],key=rank)[:2]]
        combinations=sorted({(c['params']['steps'],c['params']['solver'],c['params']['guidance']) for c in m['configs']})
        configs=[]
        for steps,solver,guidance in combinations:
            params=dict(m['reference'],steps=steps,solver=solver,guidance=guidance,precision='fp32')
            configs.append(dict(id=f'pilot-s{steps}-{solver}-g{guidance}',family='runtime_pilot',params=params,item_ids=items))
        assert len(configs)==29 and len(items)==4
        runtime_sha256=stage.get('runtime_sha256')
        runtime_ref=None
        if args.runtime_job:
            rp=Path('outputs/v25/jobs')/args.runtime_job/'collected/k0-stage/result.json'
            rm=json.loads(rp.parents[2].joinpath('manifest.json').read_text())
            assert rm['status']=='COMPLETE' and any(x['path']==str(rp) and x['sha256']==sha(rp) for x in rm['outputs'])
            runtime_sha256=sha(rp);runtime_ref=rm['kernel_ref']
        assert runtime_sha256
        spec.update(configs=configs,stage_sha256=sha(sp),runtime_sha256=runtime_sha256,wheels=json.loads(old['files']['wheels-expected.json']))
        inputs.append(dict(ref=str(sp),sha256=sha(sp)))
        files.update({n:old['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']})
        files.update({n:Path('src/v25/engine',n).read_text() for n in ['core.py','runlog.py']})
        files['a_inference_worker.py']=Path('scripts/v25/a_inference_worker.py').read_text()
        metadata['kernel_sources']=[sm['kernel_ref']]
        if runtime_ref:metadata['kernel_sources'].append(runtime_ref)
        assert all(ref.startswith(account+'/') for ref in metadata['kernel_sources'])
        action="""from k0_regeneration_worker import sha
roots=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==b['spec']['runtime_sha256']]
assert len(roots)==1
for pin in b['spec']['wheels']['files']:assert sha(roots[0]/'wheels'/pin['filename'])==pin['sha256']
os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(roots[0]/'wheels')
from kaggle_runtime import configure
configure()
from a_inference_worker import main
main(b['spec'])"""
        output='a-inference';roots=['a-inference','runtime-lock.json'];timeout=3600
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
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
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=inputs,
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=timeout,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),result_path=output+'/result.json',collect_roots=roots)
    if args.phase=='stage':
        manifest['collect_paths']=['a-stage/result.json','a-stage/per_item.jsonl','a-stage/network-events.jsonl','k0-stage/result.json','transport-tests.log']
        manifest['collect_roots'].append('transport-tests.log')
        if args.attempt>1:manifest['retry_of']=pm['kernel_ref']
        if args.attempt==4:manifest.update(retry_class='one_fixed_platform_retry_v25g',on_failure='drop_owner_from_Phase_A',identity_gates_unchanged=True)
    for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:(folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,phase=args.phase,n_sources=64,configs=len(spec.get('configs',[])))))


if __name__=='__main__':main()
