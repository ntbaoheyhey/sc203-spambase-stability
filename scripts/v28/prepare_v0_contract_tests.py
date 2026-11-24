"""Package V0 decision fixtures; no numerical execution on the Mac."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path.insert(0, 'scripts/v25')
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    owner = 'cementtttt'
    job = 'v28-v0-contract-tests-r1'
    ref = owner + '/sc203-' + job
    folder = Path('outputs/v25/jobs') / job
    assert not folder.exists(), 'Never overwrite an existing fixture package'
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    for name, path in [('v0_contract.py', 'scripts/v28/v0_contract.py'),
                       ('test_v0_contract.py', 'tests/v28/test_v0_contract.py')]:
        files[name] = Path(path).read_text()
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    spec = dict(offline_bootstrap=dict(old['spec']['offline_bootstrap'], account=owner))
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = '''import base64,json,sys,time,unittest,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__ == '__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items(): Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    out=Path('v0-contract-tests');out.mkdir();start=time.perf_counter()
    with (out/'tests.log').open('w') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_v0_contract'))
    report=dict(status='COMPLETE_V0_CONTRACT_FIXTURES',all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),wall_s=time.perf_counter()-start,gpu_h=0,audio_accessed=False,model_calls=0)
    (out/'result.json').write_text(json.dumps(report,indent=2)+'\\n')
    assert result.wasSuccessful() and result.testsRun==8
'''.replace('__BLOB__', blob)
    ast.parse(code)
    wp = Path('outputs/v25/provenance/wheels_' + owner + '.json')
    wheels = json.loads(wp.read_text())
    assert wheels['owner'] == owner and wheels['private_verified'] and not wheels['error']
    inputs = [Path('docs/v28/prereg/V0_DIAGNOSTIC.md'),
              Path('docs/v28/prereg/V0_SCORING_IMPLEMENTATION.md'), wp]
    folder.mkdir()
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python',
                    kernel_type='script', is_private=True, enable_gpu=False,
                    enable_internet=False, dataset_sources=[wheels['ref']], kernel_sources=[])
    manifest = dict(account=owner, kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs],
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
        script_sha256=sha(folder / 'run.py'), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=1800,
        attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='v0-contract-tests/result.json', collect_roots=['v0-contract-tests', 'runtime-lock.json'])
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, submitted=False, local_scientific_compute=False)))


if __name__ == '__main__': main()
