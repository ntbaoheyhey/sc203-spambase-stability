"""Package K5 only after batch2 cohort/staging and eight Kaggle fixture passes."""
import ast,base64,difflib,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from schedule_adapter import method_source,scheduled_source


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k5_train64.json');cohort=json.loads(cp.read_text())
    assert cohort['recruitment_batch']==2 and cohort['recruitment_owner']=='lquangnhtt'
    assert subprocess.check_output(['git','show','HEAD:'+str(cp)])==cp.read_bytes()
    stage,sm,sr=verified('v26-k5-stage-pilot-r1','fresh-stage/result.json')
    assert sr['status']=='COMPLETE_FRESH_TRAIN_STAGING' and sr['phase']=='pilot'
    assert sr['n_sources']==sr['n_items']==16 and sr['cohort_sha256']==sha(cp)
    assert [r['source_id'] for r in sr['rows']]==cohort['pilot_source_ids']
    fixture,fm,fr=verified('v26-k5-tests-r1','schedule-tests/result.json')
    assert fr['status']=='COMPLETE_K5_SCHEDULE_FIXTURES' and fr['all_pass'] and fr['tests']==8
    assert sha('scripts/v26/schedule_adapter.py')==fm['source_hashes']['schedule_adapter.py']
    assert sha('tests/v26/test_schedule_adapter.py')==fm['source_hashes']['test_schedule_adapter.py']
    for pin in sm['outputs']+fm['outputs']:assert sha(pin['path'])==pin['sha256']
    runtime,rm,rr=verified('k0-stage-lquangnhtt-r1','k0-stage/result.json')
    owner='lquangnhtt'
    assert rr['status']=='COMPLETE_K0_STAGING' and sm['account']==rm['account']==owner
    prior=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files={n:prior['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']}
    files['scheduled_flow_source.txt']=scheduled_source(files['model.py'])
    files['scheduled_flow.diff']=''.join(difflib.unified_diff(method_source(files['model.py']).splitlines(True),
        files['scheduled_flow_source.txt'].splitlines(True),fromfile='pinned_inference_flow',tofile='scheduled_inference_flow'))
    assert hashlib.sha256(files['model.py'].encode()).hexdigest()==fr['model_sha256']
    assert hashlib.sha256(files['scheduled_flow_source.txt'].encode()).hexdigest()==fr['patch_sha256']
    assert hashlib.sha256(files['scheduled_flow.diff'].encode()).hexdigest()==fm['source_hashes']['scheduled_flow.diff']
    paths={'core.py':'src/v25/engine/core.py','runlog.py':'src/v25/engine/runlog.py',
        'k0_regeneration_worker.py':'scripts/v25/k0_regeneration_worker.py',
        'schedule_adapter.py':'scripts/v26/schedule_adapter.py',
        'schedule_inference_worker.py':'scripts/v26/schedule_inference_worker.py'}
    files.update({n:Path(p).read_text() for n,p in paths.items()})
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    job='v26-k5-inference-pilot-r1';ref=owner+'/sc203-'+job
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,kernel_ref=ref,account=owner,code_commit=commit,item='k5',
        source_ids=cohort['pilot_source_ids'],cohort_sha256=sha(cp),stage_sha256=sha(stage),
        runtime_sha256=sha(runtime),wheels=json.loads(prior['files']['wheels-expected.json']),
        fixture_sha256=sha(fixture),patch_sha256=fr['patch_sha256'],runtime_assets_only=True)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,os,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():\n'
        '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from k0_regeneration_worker import sha\n'
        '    roots=[p.parent for p in Path("/kaggle/input").rglob("k0-stage/result.json") if sha(p)==b["spec"]["runtime_sha256"]]\n'
        '    assert len(roots)==1\n'
        '    for pin in b["spec"]["wheels"]["files"]:assert sha(roots[0]/"wheels"/pin["filename"])==pin["sha256"]\n'
        '    os.environ["PIP_NO_INDEX"]="1";os.environ["PIP_FIND_LINKS"]=str(roots[0]/"wheels")\n'
        '    from kaggle_runtime import configure\n    configure()\n'
        '    from schedule_inference_worker import main\n    main(b["spec"])\n')
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    prereg=Path('docs/v26/prereg/K5.md')
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=False,dataset_sources=[],kernel_sources=[sm['kernel_ref'],rm['kernel_ref']])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [cp,stage,fixture,runtime,prereg]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=3600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='schedule-inference/result.json',collect_roots=['schedule-inference','runtime-lock.json'],
        source_ids=cohort['pilot_source_ids'],phase='pilot',runtime_assets_only=True)
    for name,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,submitted=False)))


if __name__=='__main__':main()
