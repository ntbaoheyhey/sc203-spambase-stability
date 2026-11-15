"""Package the Kaggle timing plan verbatim, preserving all 62 locked configs."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified(path):
    path=Path(path);manifest=json.loads(path.parents[2].joinpath('manifest.json').read_text())
    assert manifest['status']=='COMPLETE' and any(o['path']==str(path) and o['sha256']==sha(path) for o in manifest['outputs'])
    return json.loads(path.read_text()),manifest


def main():
    plan_path=Path('outputs/v25/jobs/a-projection-r1/collected/a-projection/result.json');plan,pm=verified(plan_path)
    assert plan['status']=='COMPLETE_A_TIMING_PROJECTION' and plan['total_cap_quota_hours']<=32 and plan['n_configs']==62
    matrix=Path('outputs/v25/cohorts/a_configs_requested.json');cohort=Path('outputs/v25/cohorts/a_train64.json')
    assert sha(matrix)==plan['matrix_sha256'] and sha(cohort)==plan['cohort_sha256']
    old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    stage_jobs={'aajayagh':'a-stage-aajayagh-r4','lquangnhtt':'a-stage-r1'}
    prepared=[];commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for assignment in plan['jobs']:
        owner=assignment['account'];assert owner in stage_jobs
        sp=Path('outputs/v25/jobs')/stage_jobs[owner]/'collected/a-stage/result.json';staged,sm=verified(sp)
        assert sm['account']==owner and staged['n_items']==64 and staged['cohort_sha256']==sha(cohort)
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [plan_path,matrix,cohort,sp]]
        sources=[sm['kernel_ref']]
        if owner=='aajayagh':runtime_hash=staged['runtime_sha256']
        else:
            rp=Path('outputs/v25/jobs/k0-stage-lquangnhtt-r1/collected/k0-stage/result.json');runtime,rm=verified(rp)
            runtime_hash=sha(rp);sources.append(rm['kernel_ref']);inputs.append(dict(ref=str(rp),sha256=sha(rp)))
        phase=assignment['kind'];index=assignment['index']
        job=f'a-{phase}-p{index:02d}-{owner}-r1';ref=owner+'/sc203-v25-'+job
        folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
        files={n:old['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']}
        files.update({n:Path('src/v25/engine',n).read_text() for n in ['core.py','runlog.py']})
        worker='a_codec_worker.py' if phase=='codec_controls' else 'a_inference_worker.py'
        files[worker]=Path('scripts/v25',worker).read_text();files['k0_regeneration_worker.py']=Path('scripts/v25/k0_regeneration_worker.py').read_text()
        for n,s in files.items():
            if n.endswith('.py'):ast.parse(s,filename=n)
        spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=commit,phase=phase,configs=assignment['configs'],
            stage_sha256=sha(sp),runtime_sha256=runtime_hash,wheels=json.loads(old['files']['wheels-expected.json']),
            matrix_sha256=sha(matrix),cohort_sha256=sha(cohort),projection_sha256=sha(plan_path),projection_job_index=index)
        blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        code='''import base64,json,os,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from k0_regeneration_worker import sha
    roots=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==b['spec']['runtime_sha256']]
    assert len(roots)==1
    for pin in b['spec']['wheels']['files']:assert sha(roots[0]/'wheels'/pin['filename'])==pin['sha256']
    os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(roots[0]/'wheels')
    from kaggle_runtime import configure
    configure()
    from __WORKER__ import main
    main(b['spec'])
'''.replace('__BLOB__',blob).replace('__WORKER__',worker.removesuffix('.py'))
        ast.parse(code);(folder/'run.py').write_text(code)
        metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
            is_private=True,enable_gpu=True,enable_internet=False,dataset_sources=[],kernel_sources=sources)
        output='a-codec' if phase=='codec_controls' else 'a-inference'
        manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=inputs,
            source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
            outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
            timeout_s=assignment['timeout_s'],attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
            result_path=output+'/result.json',collect_roots=[output,'runtime-lock.json'],
            phase_a_contract=dict(path=str(plan_path),sha256=sha(plan_path),job_index=index,budget_quota_hours=32),
            phase=phase,config_ids=[c['id'] for c in assignment['configs']])
        for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
        prepared.append(dict(job=job,account=owner,phase=phase,timeout_s=assignment['timeout_s']))
    print(json.dumps(dict(packaged=prepared,total_cap_quota_hours=plan['total_cap_quota_hours'],quality_numbers_read=0)))


if __name__=='__main__':main()
