"""Package orchestration invariants for Kaggle; do not run tests locally."""
import argparse,ast,base64,hashlib,json,re,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--label',default='tests-r1')
    parser.add_argument('--account',choices=['aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'],default='aajayagh')
    args=parser.parse_args();assert re.fullmatch('[a-z0-9-]+',args.label)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    files={'a_budget.py':Path('scripts/v25/a_budget.py').read_text(),
        'test_a_budget.py':Path('tests/v25/test_a_budget.py').read_text(),
        'runlog.py':Path('src/v25/engine/runlog.py').read_text()}
    for name,text in files.items():ast.parse(text,filename=name)
    job='a-budget-'+args.label;ref=args.account+'/sc203-v25-'+job
    spec=dict(job=job,account=args.account,kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,csv,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('a-budget-tests');out.mkdir()
    with (out/'tests.log').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_a_budget'))
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='ORCHESTRATION_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=0,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='retry-reservation-fixtures',official_split='synthetic'),wall,dict(operation='budget_guard_tests',audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as stream:rows=list(csv.DictReader(stream))
    for r in rows:r['gpu_h']='0';r['metrics_ref']=b['spec']['kernel_ref']+'/a-budget-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_A_BUDGET_TESTS' if result.wasSuccessful() else 'ERROR_A_BUDGET_TESTS',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),all_pass=result.wasSuccessful(),wall_s=wall,gpu_h=0,audio_calls=0,model_calls=0),indent=2)+'\\n')
    assert result.wasSuccessful()
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=args.account,kernel_ref=ref,code_commit=spec['code_commit'],inputs=[],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=300,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='a-budget-tests/result.json',collect_roots=['a-budget-tests'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'8 fixtures; Kaggle CPU only')


if __name__=='__main__':main()
