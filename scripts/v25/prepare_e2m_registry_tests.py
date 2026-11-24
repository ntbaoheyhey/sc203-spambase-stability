"""Package metadata-only E2m ledger acceptance for Kaggle; no local tests."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    paths={'registry.py':'src/v25/toolkit/registry.py','e2m_checkpoint.py':'src/v25/toolkit/e2m_checkpoint.py',
        'runlog.py':'src/v25/engine/runlog.py','test_registry.py':'tests/v25/test_registry.py',
        'test_e2m_checkpoint.py':'tests/v25/test_e2m_checkpoint.py'}
    files={n:Path(p).read_text() for n,p in paths.items()}
    for n,s in files.items():ast.parse(s,filename=n)
    origin=Path('outputs/v25/jobs/ear-pair-e2m-pilot-r1')
    m=json.loads((origin/'manifest.json').read_text());fixture={'manifest':m,'files':{}};inputs=[]
    for n in ['records.jsonl','RUN_REGISTRY.csv','transport-fixtures.json']:
        p=origin/'collected/ear-pair'/n;digest=hashlib.sha256(p.read_bytes()).hexdigest()
        assert any(r['path']==str(p) and r['sha256']==digest for r in m['outputs'])
        fixture['files'][n]=p.read_text();inputs.append(dict(ref=str(p),sha256=digest))
    files['e2m-ledger-fixture.json']=json.dumps(fixture)
    job='ear-pair-e2m-ledger-tests-r1';owner='cementtttt';ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    spec['source_hashes']={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,csv,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in bundle['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('e2m-ledger-tests');out.mkdir()
    with (out/'tests.log').open('w') as log:
        tests=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['test_registry','test_e2m_checkpoint']))
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='E2M_LEDGER_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',bundle['spec'],cfg,dict(id='E2m-ledger-acceptance',official_split='synthetic'),wall,dict(operation='E2m_ledger_tests',audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=bundle['spec']['kernel_ref']+'/e2m-ledger-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_E2M_LEDGER_TESTS' if tests.wasSuccessful() else 'ERROR_E2M_LEDGER_TESTS',all_pass=tests.wasSuccessful(),tests=tests.testsRun,wall_s=wall,gpu_h=0,audio_calls=0,model_calls=0),indent=2)+'\\n')
    assert tests.wasSuccessful()
'''.replace('__BLOB__',blob)
    ast.parse(source);assert len(source.encode())<1_000_000
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=hashlib.sha256(source.encode()).hexdigest(),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='e2m-ledger-tests/result.json',collect_roots=['e2m-ledger-tests'])
    for n,r in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/n).write_text(json.dumps(r,indent=2)+'\n')
    print(job,'PREPARED; 10 expected acceptance fixtures, not run locally')


if __name__=='__main__':main()
