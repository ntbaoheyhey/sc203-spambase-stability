"""Package a bounded FP16 regression against the prior frozen engine."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    parent=Path('outputs/v25/jobs/a-sweep-p02-aajayagh-r1');b=unpack(parent/'run.py')
    b['files']['legacy_core.py']=b['files']['core.py']
    b['files']['core.py']=Path('src/v25/engine/core.py').read_text()
    b['files']['a_fp16_smoke_worker.py']=Path('scripts/v25/a_fp16_smoke_worker.py').read_text()
    b['files']['test_engine.py']=Path('tests/v25/test_engine.py').read_text()
    cohort=json.loads(Path('outputs/v25/cohorts/a_train64.json').read_text())
    rows=cohort['rows'];chosen=sorted(rows,key=lambda r:hashlib.sha256(('v25i-fp16-repair:'+r['id']).encode()).hexdigest())[:4]
    job='a-fp16-smoke-aajayagh-r1';ref='aajayagh/sc203-v25-'+job
    b['spec'].update(job=job,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),item_ids=[r['id'] for r in chosen])
    for n,s in b['files'].items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    code=(parent/'run.py').read_text();tree=ast.parse(code)
    old=next(n.value.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BLOB' for t in n.targets))
    code=code.replace(old,base64.b64encode(zlib.compress(json.dumps(b).encode(),9)).decode())
    code=code.replace('    from a_inference_worker import main','    import subprocess\n    with Path("engine-tests.log").open("w") as log:\n        subprocess.run([sys.executable,"-m","unittest","test_engine","-v"],stdout=log,stderr=log,check=True)\n    from a_fp16_smoke_worker import main')
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=json.loads((parent/'kernel-metadata.json').read_text());meta.update(id=ref,title='SC203 v25 '+job)
    plan=Path('outputs/v25/jobs/a-projection-r1/collected/a-projection/result.json');budget=json.loads(plan.read_text())
    assert budget['total_cap_quota_hours']+.25<=32
    m=dict(account='aajayagh',kernel_ref=ref,code_commit=b['spec']['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [parent/'run.py',plan,Path('docs/v25/learn/A_FP16_REPAIR.md')]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in b['files'].items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=900,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='a-fp16-smoke/result.json',collect_roots=['a-fp16-smoke','engine-tests.log','runtime-lock.json'],
        phase_a_extra=dict(projection_sha256=sha(plan),purpose='FP16 initialization regression',cap_quota_hours=.25))
    for n,v in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'4 TRAIN sources; 900-second cap')


if __name__=='__main__':main()
