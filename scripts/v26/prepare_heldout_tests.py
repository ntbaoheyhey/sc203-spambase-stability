"""Prepare eight routing fixtures; execute exclusively on Kaggle."""
import ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files.update({'heldout_plan.py':Path('scripts/v26/heldout_plan.py').read_text(),
                  'test_heldout_plan.py':Path('tests/v26/test_heldout_plan.py').read_text()})
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    owner='sirvesta128';job='v26-heldout-scale-tests-r1';ref=owner+'/sc203-'+job
    spec=dict(offline_bootstrap=dict(old['spec']['offline_bootstrap'],account=owner))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,sys,time,unittest,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    assert Path("/kaggle/input").exists()\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
        '    out=Path("heldout-tests");out.mkdir();start=time.perf_counter()\n'
        '    with (out/"tests.log").open("w") as log:\n'
        '        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName("test_heldout_plan"))\n'
        '    report=dict(status="COMPLETE_HELDOUT_SCALE_PLAN_FIXTURES",all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),wall_s=time.perf_counter()-start,gpu_h=0)\n'
        '    (out/"result.json").write_text(json.dumps(report,indent=2)+"\\n")\n'
        '    assert result.wasSuccessful() and result.testsRun==8\n')
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    wp=Path('outputs/v25/provenance/wheels_'+owner+'.json');w=json.loads(wp.read_text())
    assert w['owner']==owner and w['private_verified'] and not w['error']
    inputs=[Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md'),wp]
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=False,dataset_sources=[w['ref']],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',
        failure_cause=None,timeout_s=1800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='heldout-tests/result.json',collect_roots=['heldout-tests','runtime-lock.json'])
    for n,obj in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(obj,indent=2)+'\n')
    print(json.dumps(dict(job=job,tests=8,submitted=False)))


if __name__=='__main__':main()
