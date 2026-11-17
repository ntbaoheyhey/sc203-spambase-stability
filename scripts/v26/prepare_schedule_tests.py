"""Package K5 analytic fixtures; no local tensor/model/statistical execution."""
import ast,base64,difflib,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_t0 import unpack
from schedule_adapter import method_source,scheduled_source


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    model=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))['files']['model.py']
    files={n:prior['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files.update({'schedule_adapter.py':Path('scripts/v26/schedule_adapter.py').read_text(),
                  'test_schedule_adapter.py':Path('tests/v26/test_schedule_adapter.py').read_text(),
                  'pinned_model_source.txt':model,'scheduled_flow_source.txt':scheduled_source(model)})
    files['scheduled_flow.diff']=''.join(difflib.unified_diff(method_source(model).splitlines(True),
        files['scheduled_flow_source.txt'].splitlines(True),fromfile='pinned_inference_flow',tofile='scheduled_inference_flow'))
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    owner='sirvesta128';job='v26-k5-tests-r1';ref=owner+'/sc203-'+job
    spec=dict(offline_bootstrap=dict(prior['spec']['offline_bootstrap'],account=owner))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,hashlib,json,sys,time,unittest,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    assert Path('/kaggle/input').exists()
    out=Path('schedule-tests');out.mkdir();start=time.perf_counter()
    with (out/'unit-tests.log').open('w') as log:
        suite=unittest.defaultTestLoader.loadTestsFromName('test_schedule_adapter')
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    import torch
    from schedule_adapter import schedule_steps
    grids={m:dict(t=t.tolist(),dt=d.tolist(),sum_dt=float(d.sum())) for m in ['U10','T10','R10'] for t,d in [schedule_steps(10,m)]}
    report=dict(status='COMPLETE_K5_SCHEDULE_FIXTURES',all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),wall_s=time.perf_counter()-start,gpu_h=0,torch_version=torch.__version__,grids=grids,model_sha256=hashlib.sha256(b['files']['pinned_model_source.txt'].encode()).hexdigest(),patch_sha256=hashlib.sha256(b['files']['scheduled_flow_source.txt'].encode()).hexdigest())
    (out/'result.json').write_text(json.dumps(report,indent=2)+'\\n')
    assert result.wasSuccessful() and result.testsRun==8
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    wp=Path('outputs/v25/provenance/wheels_'+owner+'.json');w=json.loads(wp.read_text())
    assert w['owner']==owner and w['private_verified'] and not w['error']
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[w['ref']],kernel_sources=[])
    inputs=[Path('docs/v26/prereg/K5.md'),wp]
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='schedule-tests/result.json',collect_roots=['schedule-tests','runtime-lock.json'])
    for n,r in [('kernel-metadata.json',meta),('manifest.json',manifest)]:(folder/n).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(job=job,tests=8,submitted=False,local_numerical_execution=False)))


if __name__=='__main__':main()
