"""Run known-answer E1–E8 acceptance on private Kaggle CPU, no local tests."""
import ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack

job='t5-features-pilot-r1';ref='sirvesta128/sc203-v25-'+job
folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
old=unpack(Path('outputs/v25/jobs/toolkit-synthetic-r1/run.py'))
files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
for n,p in {'artifact_features.py':'src/v25/toolkit/artifact_features.py','injections.py':'src/v25/toolkit/injections.py','test_artifact_features.py':'tests/v25/test_artifact_features.py'}.items():files[n]=Path(p).read_text()
for n,s in files.items():
 if n.endswith('.py'):ast.parse(s,filename=n)
spec=dict(bootstrap=dict(old['spec']['bootstrap'],account='sirvesta128'))
blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
code='''import base64,json,sys,zlib,time,subprocess
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main
    main(b['spec']['bootstrap'])
    out=Path('t5-features');out.mkdir();started=time.perf_counter()
    with (out/'unit-tests.log').open('w') as log:
        run=subprocess.run([sys.executable,'-m','unittest','test_artifact_features','-v'],stdout=log,stderr=log)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_T5_FEATURE_TESTS' if run.returncode==0 else 'FAILED_T5_FEATURE_TESTS',wall_s=time.perf_counter()-started,gpu_h=0,returncode=run.returncode)))
    assert run.returncode==0
'''.replace('__BLOB__',blob)
ast.parse(code);(folder/'run.py').write_text(code)
meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=['sirvesta128/sc203-v21-offline-wheels-20261110'],kernel_sources=[])
m=dict(account='sirvesta128',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs=[],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='t5-features/result.json',collect_roots=['t5-features','runtime-lock.json'])
for n,d in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(dict(job=job,known_answer_tests=5)))
