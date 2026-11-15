"""Package a small Kaggle CPU job for ear schema/calibration known answers."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path


def main():
    job='machine-calibration-tests-r1';account='lquangnhtt';ref=account+'/sc203-v25-'+job
    paths={'machine_ears.py':'src/v25/toolkit/machine_ears.py',
        'ear_validation.py':'src/v25/toolkit/ear_validation.py',
        'test_machine_ears.py':'tests/v25/test_machine_ears.py',
        'test_ear_validation.py':'tests/v25/test_ear_validation.py',
        'runlog.py':'src/v25/engine/runlog.py'}
    files={name:Path(path).read_text() for name,path in paths.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib,time,hashlib
from dataclasses import dataclass
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    started=time.perf_counter();b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    import unittest,numpy
    out=Path('machine-calibration');out.mkdir()
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ['test_machine_ears','test_ear_validation']])
    with (out/'tests.log').open('w') as f:result=unittest.TextTestRunner(stream=f,verbosity=2).run(suite)
    @dataclass
    class Config:
        mode:str='DIAGNOSTIC_CPU';persistent:bool=False;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=False;steps:int=0;solver:str='none';guidance:float=1.;seed:int=20261115
        vae_mode:str='none';prompt_mode:str='none';input_gain:str='none';clamp:bool=False;stitch:str='none'
    from runlog import append_run
    elapsed=time.perf_counter()-started
    append_run(out/'RUN_REGISTRY.csv',b['spec'],Config(),dict(id='schema_and_calibration_fixtures',source_id='synthetic_fixture',official_split='train_fixture'),elapsed,
        dict(operation='known_answer_machine_calibration_tests',n_tests=result.testsRun,model_calls=0,audio_calls=0,scoring_gpu_h=0))
    import csv
    with (out/'RUN_REGISTRY.csv').open() as f:r=csv.DictReader(f);fields=r.fieldnames;rows=list(r)
    for r in rows:r['gpu_h']='0'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    summary=dict(status='COMPLETE_MACHINE_CALIBRATION_FIXTURES' if result.wasSuccessful() else 'FAILED_MACHINE_CALIBRATION_FIXTURES',
        n_tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),wall_s=elapsed,gpu_h=0,
        python=sys.version,numpy=numpy.__version__,model_calls=0,audio_calls=0,adopted_ears=[],training_steps=0,
        registry_sha256=hashlib.sha256((out/'RUN_REGISTRY.csv').read_bytes()).hexdigest())
    (out/'result.json').write_text(json.dumps(summary,indent=2)+'\\n');print(json.dumps(summary),flush=True)
    assert result.wasSuccessful()
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],inputs=[],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=300,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='machine-calibration/result.json',collect_roots=['machine-calibration'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_tests=8,model_calls=0,local_tests_run=0)))


if __name__=='__main__':main()
