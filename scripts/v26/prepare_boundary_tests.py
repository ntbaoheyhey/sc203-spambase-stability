"""Package numerical limiter fixtures on Kaggle before K2 science."""
import ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:prior['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files['boundary_adapters.py']=Path('scripts/v26/boundary_adapters.py').read_text()
    files['test_boundary_adapters.py']=Path('tests/v26/test_boundary_adapters.py').read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    spec=dict(offline_bootstrap=dict(prior['spec']['offline_bootstrap'],account='aajayagh'))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,time,unittest,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from boundary_adapters import ffmpeg_provenance
    out=Path('boundary-tests');out.mkdir();start=time.perf_counter()
    pin=ffmpeg_provenance();(out/'ffmpeg.json').write_text(json.dumps(pin,indent=2)+'\\n')
    with (out/'unit-tests.log').open('w') as log:
        suite=unittest.defaultTestLoader.loadTestsFromName('test_boundary_adapters')
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    report=dict(status='COMPLETE_BOUNDARY_FIXTURES',all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),wall_s=time.perf_counter()-start,gpu_h=0,ffmpeg_sha256=pin['sha256'])
    (out/'result.json').write_text(json.dumps(report,indent=2)+'\\n')
    assert result.wasSuccessful() and result.testsRun==7
'''.replace('__BLOB__',blob)
    ast.parse(code);job='v26-boundary-tests-r1';ref='aajayagh/sc203-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    wp=Path('outputs/v25/provenance/wheels_aajayagh.json');w=json.loads(wp.read_text())
    assert w['owner']=='aajayagh' and w['private_verified'] and not w['error']
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[w['ref']],kernel_sources=[])
    inputs=[Path('docs/v26/prereg/K2.md'),Path('docs/v26/prereg/K3.md'),wp]
    m=dict(account='aajayagh',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=1800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='boundary-tests/result.json',collect_roots=['boundary-tests','runtime-lock.json'])
    for n,r in [('kernel-metadata.json',meta),('manifest.json',m)]:(folder/n).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(job=job,tests=7,submitted=False)))

if __name__=='__main__':main()
