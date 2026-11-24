"""Package six analysis fixtures; no tests or statistics execute on the Mac."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    old = unpack(Path('outputs/v25/jobs/method-aggregate-r2/run.py'))
    files = {n: old['files'][n] for n in ['pinned_fad.py', 'method_v25i_stats.py', 'runlog.py']}
    files['a_chunk_stats.py'] = Path('scripts/v25/a_chunk_stats.py').read_text()
    files['test_a_chunk_stats.py'] = Path('tests/v25/test_a_chunk_stats.py').read_text()
    for name, source in files.items():
        ast.parse(source, filename=name)
    job = 'a-stats-tests-r1'; account = 'aajayagh'; ref = account + '/sc203-v25-' + job
    spec = dict(job=job, account=account, kernel_ref=ref,
                code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = r'''import base64,csv,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists(), 'Kaggle-only tests'
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    from threadpoolctl import threadpool_limits
    start=time.monotonic();out=Path('a-stats-tests');out.mkdir()
    with threadpool_limits(limits=2), (out/'tests.log').open('w') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_a_chunk_stats'))
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='ANALYSIS_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261118,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='A-statistics-fixtures',official_split='synthetic'),wall,dict(operation='A_statistics_tests',audio_calls=0,model_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for r in rows:r['gpu_h']='0';r['metrics_ref']=b['spec']['kernel_ref']+'/a-stats-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_A_STATS_TESTS' if result.wasSuccessful() else 'ERROR_A_STATS_TESTS',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),all_pass=result.wasSuccessful(),wall_s=wall,gpu_h=0,audio_calls=0,model_calls=0),indent=2)+'\n')
    assert result.wasSuccessful()
'''.replace('__BLOB__', blob)
    ast.parse(code)
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    meta = dict(id=ref, title='SC203 v25 ' + job, code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=False,
        dataset_sources=[], kernel_sources=[])
    manifest = dict(account=account, kernel_ref=ref, code_commit=spec['code_commit'],
        inputs=[], source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[], start_utc=None,
        end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
        timeout_s=300, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='a-stats-tests/result.json', collect_roots=['a-stats-tests'])
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', meta)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(job, 'six fixtures; CPU cap 300s')


if __name__ == '__main__':
    main()
