"""Package isolated importance fixtures after the Kaggle runtime is verified."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_ear_pair import verified,sha


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--runtime-job',default='a-importance-runtime-r3')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof,pm,runtime=verified(args.runtime_job,'importance-runtime/result.json')
    assert runtime['status']=='COMPLETE_IMPORTANCE_RUNTIME' and not runtime['evaluator_changed']
    files={name:Path(path).read_text() for name,path in {
        'a_importance_stats.py':'scripts/v25/a_importance_stats.py',
        'test_a_importance.py':'tests/v25/test_a_importance.py','runlog.py':'src/v25/engine/runlog.py'}.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    job='a-importance-tests-r1';owner=pm['account'];ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              runtime=runtime,runtime_sha256=sha(proof),
              source_hashes={name:hashlib.sha256(source.encode()).hexdigest() for name,source in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=r'''import base64,csv,hashlib,json,os,subprocess,sys,tarfile,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in b['files'].items():Path(name).write_text(source)
    pin=b['spec']['runtime']
    def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if not os.environ.get('SC203_IMPORTANCE_RUNTIME_READY'):
        hits=[p for p in Path('/kaggle/input').rglob('importance-wheels.bin') if sha(p)==pin['archive_sha256']]
        assert len(hits)==1 and hits[0].stat().st_size==pin['archive_bytes']
        wheels=Path('importance-wheels');wheels.mkdir()
        with tarfile.open(hits[0]) as tar:
            assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
            tar.extractall(wheels,filter='data')
        paths=[]
        for row in pin['wheels']:
            path=wheels/row['filename'];assert sha(path)==row['sha256'];paths.append(str(path))
        target=Path('importance-runtime-local').resolve()
        subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps','--target',str(target),*paths],check=True)
        os.environ['PYTHONPATH']=str(target)
        os.environ['SC203_IMPORTANCE_RUNTIME_READY']='1'
        os.execv(sys.executable,[sys.executable,*sys.argv])
    import numpy,scipy,sklearn,optuna,joblib,threadpoolctl
    observed=dict(numpy=numpy.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,
                  optuna=optuna.__version__,joblib=joblib.__version__,threadpoolctl=threadpoolctl.__version__)
    assert all(value==pin['versions'][key] for key,value in observed.items())
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('importance-tests');out.mkdir()
    with threadpoolctl.threadpool_limits(limits=2),(out/'tests.log').open('w') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_a_importance'))
    cfg=SimpleNamespace(mode='A_IMPORTANCE_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    wall=time.monotonic()-start
    append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='A-importance-fixtures',official_split='synthetic'),wall,
               dict(operation='A_importance_acceptance',audio_calls=0,versions=observed))
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=b['spec']['kernel_ref']+'/importance-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    payload=dict(status='COMPLETE_A_IMPORTANCE_TESTS' if result.wasSuccessful() else 'ERROR_A_IMPORTANCE_TESTS',
                 all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                 wall_s=wall,gpu_h=0,versions=observed,source_hashes=b['spec']['source_hashes'],audio_calls=0)
    (out/'result.json').write_text(json.dumps(payload,indent=2)+'\n')
    assert result.wasSuccessful()
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[pm['kernel_ref']])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=str(proof),sha256=sha(proof))],
                  source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
                  gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=1,
                  created_utc=datetime.now(timezone.utc).isoformat(),result_path='importance-tests/result.json',
                  collect_roots=['importance-tests'])
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(job,'PREPARED, seven known-answer fixtures; no local scientific calls')


if __name__=='__main__':main()
